"""Independent text and layout acceptance for the isolated PDF candidate."""
from pathlib import Path
import pytest
from engine.control import Cancellation,JobCancelled
from engine.pdf_reportlab import write_pdf,_wrap

def read_both(path):
    import pypdf
    import pypdfium2 as pdfium
    reader=pypdf.PdfReader(path)
    text=' '.join(' '.join(page.extract_text().split()) for page in reader.pages)
    document=pdfium.PdfDocument(str(path))
    try:
        pieces=[]
        for page in document:
            tp=page.get_textpage()
            try:pieces.append(tp.get_text_range())
            finally:tp.close()
            page.close()
    finally:document.close()
    return len(reader.pages),text,' '.join(' '.join(p.split()) for p in pieces)

def test_original_pdf_failing_phrase_and_unicode(tmp_path):
    path=tmp_path/'meeting.pdf'
    rows=['Buenos días: acción, año, $150 & <test>.','English words and  two spaces.']
    write_pdf(path,'Transcripción de reunión','Transcripción original · MeetingSplit',rows,Cancellation())
    pages,*texts=read_both(path)
    assert pages==1
    for text in texts:
        assert 'Transcripción de reunión' in text
        for row in rows:
            assert ' '.join(row.split()) in text
    import pypdf
    page=pypdf.PdfReader(path).pages[0]
    assert '/Font' in page['/Resources']

def test_pdf_350_segments_multiple_pages(tmp_path):
    blocks=[f'Segmento {i:04d} — Texto de prueba con acentos y números.' for i in range(350)]
    path=tmp_path/'pages.pdf'
    write_pdf(path,'Transcripción','Original',blocks,Cancellation())
    pages,*texts=read_both(path)
    assert pages>1
    for text in texts:
        assert all(line in text for line in blocks)
        assert [text.index(line) for line in blocks]==sorted(text.index(line) for line in blocks)

def test_long_word_and_spaces_are_not_lost(tmp_path):
    token='abcdefghij'*100
    path=tmp_path/'long.pdf'
    write_pdf(path,'Report','Original',[token],Cancellation())
    for text in read_both(path)[1:]:
        assert token in ''.join(text.split())
    source='A  B C  D E'
    assert ''.join(_wrap(source,5,len))==source

def test_missing_glyph_fails_without_pdf(tmp_path):
    path=tmp_path/'unsupported.pdf'
    with pytest.raises(ValueError,match='Unsupported PDF character'):
        write_pdf(path,'Report','Original',['Unsupported \U0001f600'],Cancellation())
    assert not path.exists()

def test_cancelled_and_no_overwrite(tmp_path):
    path=tmp_path/'safe.pdf'
    task=Cancellation()
    task.cancel()
    with pytest.raises(JobCancelled):
        write_pdf(path,'Report','Original',['Example'],task)
    assert not path.exists()
    path.write_bytes(b'unchanged')
    with pytest.raises(FileExistsError):
        write_pdf(path,'Report','Original',['Example'],Cancellation())
    assert path.read_bytes()==b'unchanged'
