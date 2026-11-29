"""Diagnostic only: compare Qt PDF text drawing with independent PDF readers.

All content is synthetic; do not use customer files or alter acceptance tests.
"""
import collections
import json
from pathlib import Path
import tempfile

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPointF
from PySide6.QtGui import QFont,QFontInfo,QFontDatabase,QRawFont,QPainter,QPdfWriter,QTextDocument
from pypdf import PdfReader
import pypdfium2 as pdfium

from engine.control import Cancellation
from engine.document_export import write_pdf


def inspect(path):
    reader=PdfReader(path)
    page=reader.pages[0]
    resources=page.get('/Resources',{})
    fonts=resources.get('/Font',{})
    if hasattr(fonts,'get_object'):
        fonts=fonts.get_object()
    counts=collections.Counter()
    if page.get_contents() is not None:
        for _,op in page.get_contents().operations:
            counts[op.decode('ascii','replace')]+=1
    doc=pdfium.PdfDocument(str(path))
    try:
        p=doc[0]
        tp=p.get_textpage()
        try:
            extracted=tp.get_text_range()
        finally:
            tp.close()
        bmp=p.render(scale=1)
        try:
            image=bmp.to_pil().convert('RGB')
            dark=sum(1 for r,g,b in image.getdata() if min(r,g,b)<220)
        finally:
            bmp.close()
        p.close()
    finally:
        doc.close()
    return {'file':path.name,'bytes':path.stat().st_size,'pages':len(reader.pages),
            'font_resources':list(fonts.keys()),'operators':dict(counts),
            'pypdf_text':page.extract_text(),'pdfium_text':extracted,'dark_pixels':dark}


def main():
    app=QApplication.instance() or QApplication([])
    font=QFont('Arial',11)
    info=QFontInfo(font)
    raw=QRawFont.fromFont(font)
    print('FONT '+json.dumps({'platform':app.platformName(),'requested':'Arial',
        'actual':info.family(),'exact_match':info.exactMatch(),'raw_valid':raw.isValid(),
        'supports_latin':raw.supportsCharacter('A') if raw.isValid() else False,
        'supports_accent':raw.supportsCharacter('ñ') if raw.isValid() else False,
        'font_families':QFontDatabase.families()[:30]},ensure_ascii=True),flush=True)
    with tempfile.TemporaryDirectory(prefix='pdf-diagnostic-') as tmp:
        root=Path(tmp)
        phrase='English words and  two spaces.'
        for kerning in (True,False):
            direct=root/f'direct-kerning-{kerning}.pdf'
            writer=QPdfWriter(str(direct))
            writer.setResolution(72)
            painter=QPainter(writer)
            if not painter.isActive():
                raise RuntimeError('Direct painter did not start')
            font.setKerning(kerning)
            painter.setFont(font)
            painter.drawText(QPointF(30,60),phrase)
            painter.end()
            del painter,writer
            print('PDF_DIAGNOSTIC '+json.dumps(inspect(direct),ensure_ascii=True),flush=True)
        document=root/'document.pdf'
        writer=QPdfWriter(str(document))
        writer.setResolution(72)
        text=QTextDocument()
        text.setDefaultFont(QFont('Arial',11))
        text.setPlainText('Buenos días: acción, año, $150.\n'+phrase)
        text.print_(writer)
        del text,writer
        candidate=root/'candidate.pdf'
        write_pdf(candidate,'Transcripción','Original',['Buenos días: acción, año, $150.',phrase],Cancellation())
        for path in (document,candidate):
            print('PDF_DIAGNOSTIC '+json.dumps(inspect(path),ensure_ascii=True),flush=True)



if __name__=='__main__':
    main()
