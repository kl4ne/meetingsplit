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


def test_word_parse_with_independent_reader(project):
    docx=pytest.importorskip('docx')
    folder,rows=project
    out=export(folder,['docx'],include_timestamps=False)
    assert [p.text for p in docx.Document(out/de.NAMES['docx']).paragraphs][2:]==[r['text'] for r in rows]


def test_combined_pdf_word_preserves_verified_source(project):
    from test_pdf_reportlab_candidate import read_both
    folder,rows=project
    before={p.name:sha(p) for p in folder.iterdir() if p.is_file()}
    out=export(folder,['docx','pdf'])
    assert (out/de.NAMES['docx']).is_file()
    assert (out/de.NAMES['pdf']).is_file()
    receipt=json.loads((out/'EXPORTACION_DOCUMENTOS.json').read_text(encoding='utf-8'))
    assert receipt['output_sha256']=={name:sha(out/name) for name in de.NAMES.values()}
    assert before=={name:sha(folder/name) for name in before}
    for text in read_both(out/de.NAMES['pdf'])[1:]:
        assert '00:00:00.123456' in text
        for row in rows:
            assert ' '.join(row['text'].split()) in text


def test_unsupported_pdf_does_not_publish_partial_documents(project):
    folder,_=project
    original=editor.load_editor_snapshot(folder)
    rev=editor.save_manual_revision(folder,folder.parent,[{'index':0,'text':'Unsupported \U0001f600'}],
        original['source_transcript_sha256'],lambda *_:None)
    snapshot=editor.load_revision_snapshot(folder,rev.name)
    with pytest.raises(ValueError,match='Unsupported PDF character'):
        export(folder,['docx','pdf'],revision=rev.name,expected_revision_hash=snapshot['revision_receipt_sha256'])
    assert not list(folder.glob('DOCUMENTOS-*'))
    assert not list(folder.glob('.document-*'))
    result=export(folder,['docx'],revision=rev.name,expected_revision_hash=snapshot['revision_receipt_sha256'])
    assert (result/de.NAMES['docx']).is_file()



def test_word_multipage_source_retains_all_segments(tmp_path):
    docx=pytest.importorskip('docx')
    blocks=[f'Segmento {i:04d} — English words and  números.' for i in range(350)]
    path=tmp_path/'many.docx'
    de.write_docx(path,'Transcripción','Original',blocks,Cancellation())
    assert [p.text for p in docx.Document(path).paragraphs][2:]==blocks


def test_pdf_revision_export_on_native_worker(project):
    import os
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QThread
    from PySide6.QtTest import QTest
    from desktop.main import JobWorker
    from test_pdf_reportlab_candidate import read_both
    app=QApplication.instance() or QApplication([])
    folder,rows=project
    original=editor.load_editor_snapshot(folder)
    rev=editor.save_manual_revision(folder,folder.parent,[{'index':0,'text':'Corrección confirmada.'}],
        original['source_transcript_sha256'],lambda *_:None)
    snapshot=editor.load_revision_snapshot(folder,rev.name)
    thread=QThread()
    worker=JobWorker({'document_export':{'folder':str(folder),'base':str(folder.parent),
        'formats':['pdf'],'language':'es','include_timestamps':True,
        'revision':rev.name,'expected_transcript_hash':original['source_transcript_sha256'],
        'expected_revision_hash':snapshot['revision_receipt_sha256']}},Cancellation())
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    thread.start()
    try:
        for _ in range(600):
            if not thread.isRunning():break
            QTest.qWait(50)
        assert not thread.isRunning()
        outputs=list(folder.glob('DOCUMENTOS-*'))
        assert len(outputs)==1
        for text in read_both(outputs[0]/de.NAMES['pdf'])[1:]:
            assert 'Corrección confirmada.' in text
            assert '00:00:00.123456' in text
            assert ' '.join(rows[0]['text'].split()) not in text
    finally:
        thread.quit()
        assert thread.wait(5000)
        worker.deleteLater()
        app.processEvents()
