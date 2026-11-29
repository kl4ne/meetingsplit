"""Document export acceptance: exact source, Unicode, pagination, immutable job."""
from pathlib import Path
import hashlib
import json
import os
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import pytest

from engine import job,document_export as de,transcript_editor as editor
from engine.control import Cancellation,JobCancelled
import desktop.storage as storage


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def project(tmp_path,monkeypatch):
    validate=lambda p:Path(p).resolve(strict=True)
    monkeypatch.setattr(job,'validate_local_folder',validate)
    monkeypatch.setattr(storage,'validate_local_folder',validate)
    folder=tmp_path/'MeetingSplit-documents';folder.mkdir()
    rows=[{'start':.123456,'end':1.123456,'text':'Buenos días: acción, año, $150 & <test>.','part':1},
          {'start':2.,'end':3.,'text':'English words and  two spaces.','part':1}]
    part=folder/'transcripcion_parte_01.json'
    job._write_json(part,{'segments':rows})
    job._write_json(folder/editor.AGGREGATE,{'segments':rows})
    job._write_json(folder/'manifest.json',{'status':'complete','transcript_ready':True,
        'resume_signature':{'settings':{'action':'transcribe'}},
        'transcription_segments':len(rows),'clips':[{'number':1}],'checkpoints':{'1':sha(part)}})
    (folder/'RESULTADOS_COMPLETOS.zip').write_bytes(b'original package')
    return folder,rows


def export(folder,formats,**kw):
    return de.export_documents(folder,folder.parent,formats,
        expected_transcript_hash=sha(folder/editor.AGGREGATE),**kw)


def paragraphs(path):
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={'[Content_Types].xml','_rels/.rels','word/document.xml'}
        root=ET.fromstring(z.read('word/document.xml'))
        return [''.join(p.itertext()) for p in root.findall('.//{'+de.W+'}p')]


def test_docx_preserves_text_and_microsecond_timestamps(project):
    folder,rows=project
    before={p.name:sha(p) for p in folder.iterdir() if p.is_file()}
    out=export(folder,['docx'])
    values=paragraphs(out/de.NAMES['docx'])
    assert values[0]=='Transcripción de reunión'
    assert values[2]=='[00:00:00.123456 - 00:00:01.123456] '+rows[0]['text']
    assert values[3].endswith(rows[1]['text'])
    receipt=json.loads((out/'EXPORTACION_DOCUMENTOS.json').read_text(encoding='utf-8'))
    assert receipt['output_sha256']=={de.NAMES['docx']:sha(out/de.NAMES['docx'])}
    assert not receipt['ai_generated']
    assert before=={name:sha(folder/name) for name in before}
    assert not list(folder.glob('.document-*'))


def test_revision_export_and_plain_text(project):
    folder,rows=project
    original=editor.load_editor_snapshot(folder)
    rev=editor.save_manual_revision(folder,folder.parent,[{'index':0,'text':'Corrección explícita.'}],
        original['source_transcript_sha256'],lambda *_:None)
    snapshot=editor.load_revision_snapshot(folder,rev.name)
    before={p.name:sha(p) for p in rev.iterdir()}
    out=export(folder,['docx'],language='en',include_timestamps=False,revision=rev.name,
               expected_revision_hash=snapshot['revision_receipt_sha256'])
    assert paragraphs(out/de.NAMES['docx'])==['Meeting transcript','Manual revision · MeetingSplit',
            'Corrección explícita.',rows[1]['text']]
    assert before=={name:sha(rev/name) for name in before}


@pytest.mark.parametrize('formats',[[],['html'],['docx','docx'],[None],['../file']])
def test_invalid_format(project,formats):
    folder,_=project
    with pytest.raises(ValueError):
        export(folder,formats)
    assert not list(folder.glob('DOCUMENTOS-*'))


def test_cancelled_export_preserves_original(project):
    folder,_=project
    task=Cancellation()
    def progress(message,pct):
        if pct==40:task.cancel()
    with pytest.raises(JobCancelled):
        export(folder,['docx'],progress=progress,cancel=task)
    assert not list(folder.glob('DOCUMENTOS-*'))
    assert not list(folder.glob('.document-*'))


def test_tampered_checkpoint_rejected(project):
    folder,_=project
    (folder/'transcripcion_parte_01.json').write_text('{}',encoding='utf-8')
    with pytest.raises(ValueError,match='checkpoint integrity'):
        export(folder,['docx'])


def test_pdf_and_word_parse_with_independent_readers(project):
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    app=QApplication.instance() or QApplication([])
    docx=pytest.importorskip('docx')
    pdf=pytest.importorskip('pypdf')
    folder,rows=project
    out=export(folder,['docx','pdf'],include_timestamps=False)
    assert [p.text for p in docx.Document(out/de.NAMES['docx']).paragraphs][2:]==[r['text'] for r in rows]
    reader=pdf.PdfReader(out/de.NAMES['pdf'])
    assert len(reader.pages)>=1
    extracted=' '.join(' '.join(p.extract_text().split()) for p in reader.pages)
    for row in rows:
        assert ' '.join(row['text'].split()) in extracted
    assert 'Transcripción de reunión' in extracted
    assert not list(folder.glob('.document-*'))
    app.processEvents()


def test_pdf_multipage_content(tmp_path):
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    app=QApplication.instance() or QApplication([])
    pdf=pytest.importorskip('pypdf')
    blocks=[f'Segmento {i:04d} — Texto de prueba con acentos y números.' for i in range(350)]
    path=tmp_path/'pages.pdf'
    de.write_pdf(path,'Transcripción','Original',blocks,Cancellation())
    reader=pdf.PdfReader(path)
    assert len(reader.pages)>1
    text=' '.join(' '.join(p.extract_text().split()) for p in reader.pages)
    assert all(line in text for line in blocks)
    app.processEvents()


def test_pdf_refuses_missing_font_database(tmp_path,monkeypatch):
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFontDatabase
    app=QApplication.instance() or QApplication([])
    monkeypatch.setattr(QFontDatabase,'families',staticmethod(lambda:[]))
    path=tmp_path/'invalid.pdf'
    with pytest.raises(RuntimeError,match='installed Arial font'):
        de.write_pdf(path,'Transcripción','Original',['Texto de prueba.'],Cancellation())
    assert not path.exists()
    app.processEvents()


def test_pdf_from_actual_export_worker_thread(project):
    """The production Qt worker renders without relying on the GUI thread."""
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QThread
    from desktop.main import JobWorker
    pdf=pytest.importorskip('pypdf')
    app=QApplication.instance() or QApplication([])
    folder,rows=project
    thread=QThread()
    worker=JobWorker({'document_export':{'folder':str(folder),'base':str(folder.parent),
        'formats':['pdf'],'language':'es','include_timestamps':True,
        'expected_transcript_hash':sha(folder/editor.AGGREGATE)}},Cancellation())
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    thread.start()
    try:
        from PySide6.QtTest import QTest
        for _ in range(600):
            if not thread.isRunning():
                break
            QTest.qWait(50)
        assert not thread.isRunning(),'Document worker did not finish'
        outputs=list(folder.glob('DOCUMENTOS-*'))
        assert len(outputs)==1,'Document worker did not publish output'
        reader=pdf.PdfReader(outputs[0]/de.NAMES['pdf'])
        text=' '.join(' '.join(p.extract_text().split()) for p in reader.pages)
        assert '00:00:00.123456' in text
        assert ' '.join(rows[0]['text'].split()) in text
    finally:
        thread.quit()
        assert thread.wait(5000)
        worker.deleteLater()
        app.processEvents()
