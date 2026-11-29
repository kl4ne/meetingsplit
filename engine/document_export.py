"""Local, loss-conscious transcript document exports; no AI or remote resources."""
from __future__ import annotations

import math
from pathlib import Path
import tempfile
import uuid
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

from .control import Cancellation
from .transcript_editor import load_editor_snapshot, load_revision_snapshot

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML='http://www.w3.org/XML/1998/namespace'
ET.register_namespace('w',W)
NAMES={'docx':'TRANSCRIPCION.docx','pdf':'TRANSCRIPCION.pdf'}


def _xml_text(text):
    if not isinstance(text,str) or any(not (ord(c) in (9,10,13) or
            0x20<=ord(c)<=0xd7ff or 0xe000<=ord(c)<=0xfffd or
            0x10000<=ord(c)<=0x10ffff) for c in text):
        raise ValueError('Unsupported document text character')
    return text


def timestamp(seconds):
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 0<=seconds<=86400:
        raise ValueError('Invalid transcript timestamp')
    us=round(seconds*1000000)
    h,us=divmod(us,3600000000)
    m,us=divmod(us,60000000)
    s,us=divmod(us,1000000)
    return f'{h:02}:{m:02}:{s:02}.{us:06}'


def document_lines(snapshot,language,include_timestamps):
    if language not in ('es','en') or type(include_timestamps) is not bool:
        raise ValueError('Invalid document options')
    reviewed=bool(snapshot.get('revision'))
    title='Transcripción de reunión' if language=='es' else 'Meeting transcript'
    source=('Revisión manual' if reviewed else 'Transcripción original') if language=='es' else ('Manual revision' if reviewed else 'Original transcript')
    meta=source+(' · MeetingSplit')
    blocks=[]
    for row in snapshot['segments']:
        text=_xml_text(row['text'])
        prefix=f'[{timestamp(row["start"])} - {timestamp(row["end"])}] ' if include_timestamps else ''
        blocks.append(prefix+text)
    return title,meta,blocks


def _w(tag):
    return '{'+W+'}'+tag


def _element(parent,tag,**attrs):
    return ET.SubElement(parent,_w(tag),{_w(k):str(v) for k,v in attrs.items()})


def _paragraph(body,text,*,kind='body'):
    paragraph=_element(body,'p')
    props=_element(paragraph,'pPr')
    if kind=='title':
        _element(props,'keepNext')
    _element(props,'spacing',after={'title':160,'meta':220,'body':120}[kind],line=276,lineRule='auto')
    run=_element(paragraph,'r')
    style=_element(run,'rPr')
    _element(style,'rFonts',ascii='Calibri',hAnsi='Calibri')
    if kind=='title':_element(style,'b')
    _element(style,'color',val={'title':'203951','meta':'4D6072','body':'202020'}[kind])
    _element(style,'sz',val={'title':36,'meta':20,'body':22}[kind])
    # XML text nodes preserve literal whitespace; line/tab markup is explicit.
    import re
    for token in re.split(r'(\r\n|\r|\n|\t)',_xml_text(text)):
        if token=='\t':_element(run,'tab')
        elif token in ('\r\n','\r','\n'):_element(run,'br')
        elif token:
            node=_element(run,'t')
            node.set('{'+XML+'}space','preserve')
            node.text=token


def write_docx(path,title,meta,blocks,task):
    """Minimal standard OOXML package, no external relationships or macros."""
    doc=ET.Element(_w('document'))
    body=_element(doc,'body')
    _paragraph(body,title,kind='title')
    _paragraph(body,meta,kind='meta')
    for line in blocks:
        task.check()
        _paragraph(body,line)
    sect=_element(body,'sectPr')
    _element(sect,'pgSz',w=12240,h=15840)
    _element(sect,'pgMar',top=1080,right=1080,bottom=1080,left=1080,header=540,footer=540,gutter=0)
    content_types=b'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'''
    rels=b'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    with ZipFile(path,'x',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',content_types)
        z.writestr('_rels/.rels',rels)
        z.writestr('word/document.xml',ET.tostring(doc,encoding='utf-8',xml_declaration=True))
    task.check()


def write_pdf(path,title,meta,blocks,task):
    """Render paginated Unicode text using a dedicated local Qt PDF paint device."""
    from PySide6.QtCore import QMarginsF, QPointF
    from PySide6.QtGui import (QGuiApplication,QPdfWriter,QPageSize,QPageLayout,
                               QPainter,QTextLayout,QTextOption,QFont,QColor,QPagedPaintDevice,
                               QFontDatabase,QFontInfo,QRawFont)
    if QGuiApplication.instance() is None:
        raise RuntimeError('PDF export needs the desktop Qt application')
    # Windows offscreen without a font database produces only glyph outlines.
    # Refuse that environment rather than publish a non-searchable document.
    families={family.casefold() for family in QFontDatabase.families()}
    if 'arial' not in families:
        raise RuntimeError('PDF export requires the installed Arial font in a native Qt session')
    for bold in (False,True):
        font=QFont('Arial',11)
        font.setBold(bold)
        raw=QRawFont.fromFont(font)
        if QFontInfo(font).family().casefold()!='arial' or not raw.isValid() or not all(raw.supportsCharacter(c) for c in 'Aáñéü
    writer.setCreator('MeetingSplit')
    writer.setTitle(title)
    writer.setPdfVersion(QPagedPaintDevice.PdfVersion.PdfVersion_1_4)
    writer.setResolution(72)
    if not writer.setPageSize(QPageSize(QPageSize.PageSizeId.Letter)):
        raise RuntimeError('Cannot configure PDF paper')
    if not writer.setPageMargins(QMarginsF(19.05,19.05,19.05,19.05),QPageLayout.Unit.Millimeter):
        raise RuntimeError('Cannot configure PDF margins')
    painter=QPainter()
    if not painter.begin(writer):
        raise RuntimeError('Cannot start PDF painter')
    try:
        width,height=painter.viewport().width()-8,painter.viewport().height()-8
        if width<=0 or height<=0:
            raise RuntimeError('Invalid PDF drawing area')
        y=4.
        for text,kind in [(title,'title'),(meta,'meta')]+[(line,'body') for line in blocks]:
            task.check()
            font=QFont('Arial')
            font.setPointSizeF({'title':18.,'meta':10.,'body':11.}[kind])
            font.setBold(kind=='title')
            painter.setFont(font)
            painter.setPen(QColor({'title':'#203951','meta':'#4D6072','body':'#202020'}[kind]))
            # Each QTextLayout line is positioned independently so a paragraph
            # longer than a page can continue without clipping.
            import re
            for line_text in re.split(r'\r\n|\r|\n',text):
                layout=QTextLayout(line_text,font,writer)
                options=QTextOption()
                options.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
                layout.setTextOption(options)
                layout.beginLayout()
                lines=[]
                while True:
                    line=layout.createLine()
                    if not line.isValid():break
                    line.setLineWidth(width)
                    line.setPosition(QPointF(0,0))
                    lines.append(line)
                layout.endLayout()
                if not lines:
                    y+=font.pointSizeF()*1.3
                for line in lines:
                    task.check()
                    line_height=max(line.height(),font.pointSizeF()*1.25)
                    if y+line_height>height:
                        if not writer.newPage():
                            raise RuntimeError('Cannot create next PDF page')
                        y=4.
                    line.draw(painter,QPointF(4,y))
                    y+=line_height
            y+={'title':8.,'meta':12.,'body':6.}[kind]
        task.check()
    finally:
        painter.end()
    del painter
    del writer
    task.check()
    with Path(path).open('rb') as stream:
        if not stream.read(5)==b'%PDF-':
            raise RuntimeError('PDF creation failed')
        stream.seek(max(0,Path(path).stat().st_size-2048))
        if b'%%EOF' not in stream.read():
            raise RuntimeError('PDF output incomplete')


def export_documents(folder,base,formats,language='es',include_timestamps=True,*,
                     revision=None,expected_transcript_hash,expected_revision_hash=None,
                     progress=lambda *_:None,cancel=None):
    """Publish one independent export directory; originals/revisions/ZIP immutable."""
    from desktop.storage import validate_local_folder
    from .job import _job_lock,_project_folder,_write_json,_sha256
    task=cancel or Cancellation()
    if (not isinstance(formats,list) or not formats or any(type(f) is not str or f not in NAMES for f in formats)
            or len(set(formats))!=len(formats)):
        raise ValueError('Invalid document formats')
    base=validate_local_folder(Path(base))
    folder=_project_folder(folder,base)
    with _job_lock(folder):
        progress('Verificando transcripción para exportación',10)
        original=load_editor_snapshot(folder,task)
        if original['source_transcript_sha256']!=expected_transcript_hash:
            raise ValueError('Original transcript changed; reopen export')
        if revision is None:
            if expected_revision_hash is not None:
                raise ValueError('Unexpected revision digest')
            snapshot=original
        else:
            snapshot=load_revision_snapshot(folder,revision,original=original,cancel=task)
            if snapshot['revision_receipt_sha256']!=expected_revision_hash:
                raise ValueError('Manual revision changed; reopen export')
        title,meta,blocks=document_lines(snapshot,language,include_timestamps)
        with tempfile.TemporaryDirectory(prefix='.document-',dir=folder) as root:
            staged=Path(root)/'ready'
            staged.mkdir()
            hashes={}
            for fmt in formats:
                task.check()
                progress('Exportando '+fmt.upper(),40)
                path=staged/NAMES[fmt]
                (write_docx if fmt=='docx' else write_pdf)(path,title,meta,blocks,task)
                hashes[path.name]=_sha256(path,task)
            current=load_editor_snapshot(folder,task)
            if current!=original:
                raise ValueError('Original transcript changed during export')
            if revision is not None and load_revision_snapshot(folder,revision,original=current,cancel=task)!=snapshot:
                raise ValueError('Revision changed during export')
            _write_json(staged/'EXPORTACION_DOCUMENTOS.json',{
                'schema':1,'source_transcript_sha256':expected_transcript_hash,
                'revision':revision,'revision_receipt_sha256':expected_revision_hash,
                'segment_count':len(blocks),'language':language,'include_timestamps':include_timestamps,
                'output_sha256':hashes,'original_job_unchanged':True,'ai_generated':False})
            task.check()
            target=folder/('DOCUMENTOS-'+uuid.uuid4().hex)
            if target.exists() or target.is_symlink():
                raise FileExistsError(str(target))
            staged.rename(target)
    progress('Documentos exportados',100)
    return target
):
            raise RuntimeError('PDF export requires a usable Unicode Arial font')
    writer=QPdfWriter(str(path))
    writer.setCreator('MeetingSplit')
    writer.setTitle(title)
    writer.setPdfVersion(QPagedPaintDevice.PdfVersion.PdfVersion_1_4)
    writer.setResolution(72)
    if not writer.setPageSize(QPageSize(QPageSize.PageSizeId.Letter)):
        raise RuntimeError('Cannot configure PDF paper')
    if not writer.setPageMargins(QMarginsF(19.05,19.05,19.05,19.05),QPageLayout.Unit.Millimeter):
        raise RuntimeError('Cannot configure PDF margins')
    painter=QPainter()
    if not painter.begin(writer):
        raise RuntimeError('Cannot start PDF painter')
    try:
        width,height=painter.viewport().width()-8,painter.viewport().height()-8
        if width<=0 or height<=0:
            raise RuntimeError('Invalid PDF drawing area')
        y=4.
        for text,kind in [(title,'title'),(meta,'meta')]+[(line,'body') for line in blocks]:
            task.check()
            font=QFont('Arial')
            font.setPointSizeF({'title':18.,'meta':10.,'body':11.}[kind])
            font.setBold(kind=='title')
            painter.setFont(font)
            painter.setPen(QColor({'title':'#203951','meta':'#4D6072','body':'#202020'}[kind]))
            # Each QTextLayout line is positioned independently so a paragraph
            # longer than a page can continue without clipping.
            import re
            for line_text in re.split(r'\r\n|\r|\n',text):
                layout=QTextLayout(line_text,font,writer)
                options=QTextOption()
                options.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
                layout.setTextOption(options)
                layout.beginLayout()
                lines=[]
                while True:
                    line=layout.createLine()
                    if not line.isValid():break
                    line.setLineWidth(width)
                    line.setPosition(QPointF(0,0))
                    lines.append(line)
                layout.endLayout()
                if not lines:
                    y+=font.pointSizeF()*1.3
                for line in lines:
                    task.check()
                    line_height=max(line.height(),font.pointSizeF()*1.25)
                    if y+line_height>height:
                        if not writer.newPage():
                            raise RuntimeError('Cannot create next PDF page')
                        y=4.
                    line.draw(painter,QPointF(4,y))
                    y+=line_height
            y+={'title':8.,'meta':12.,'body':6.}[kind]
        task.check()
    finally:
        painter.end()
    del painter
    del writer
    task.check()
    with Path(path).open('rb') as stream:
        if not stream.read(5)==b'%PDF-':
            raise RuntimeError('PDF creation failed')
        stream.seek(max(0,Path(path).stat().st_size-2048))
        if b'%%EOF' not in stream.read():
            raise RuntimeError('PDF output incomplete')


def export_documents(folder,base,formats,language='es',include_timestamps=True,*,
                     revision=None,expected_transcript_hash,expected_revision_hash=None,
                     progress=lambda *_:None,cancel=None):
    """Publish one independent export directory; originals/revisions/ZIP immutable."""
    from desktop.storage import validate_local_folder
    from .job import _job_lock,_project_folder,_write_json,_sha256
    task=cancel or Cancellation()
    if (not isinstance(formats,list) or not formats or any(type(f) is not str or f not in NAMES for f in formats)
            or len(set(formats))!=len(formats)):
        raise ValueError('Invalid document formats')
    base=validate_local_folder(Path(base))
    folder=_project_folder(folder,base)
    with _job_lock(folder):
        progress('Verificando transcripción para exportación',10)
        original=load_editor_snapshot(folder,task)
        if original['source_transcript_sha256']!=expected_transcript_hash:
            raise ValueError('Original transcript changed; reopen export')
        if revision is None:
            if expected_revision_hash is not None:
                raise ValueError('Unexpected revision digest')
            snapshot=original
        else:
            snapshot=load_revision_snapshot(folder,revision,original=original,cancel=task)
            if snapshot['revision_receipt_sha256']!=expected_revision_hash:
                raise ValueError('Manual revision changed; reopen export')
        title,meta,blocks=document_lines(snapshot,language,include_timestamps)
        with tempfile.TemporaryDirectory(prefix='.document-',dir=folder) as root:
            staged=Path(root)/'ready'
            staged.mkdir()
            hashes={}
            for fmt in formats:
                task.check()
                progress('Exportando '+fmt.upper(),40)
                path=staged/NAMES[fmt]
                (write_docx if fmt=='docx' else write_pdf)(path,title,meta,blocks,task)
                hashes[path.name]=_sha256(path,task)
            current=load_editor_snapshot(folder,task)
            if current!=original:
                raise ValueError('Original transcript changed during export')
            if revision is not None and load_revision_snapshot(folder,revision,original=current,cancel=task)!=snapshot:
                raise ValueError('Revision changed during export')
            _write_json(staged/'EXPORTACION_DOCUMENTOS.json',{
                'schema':1,'source_transcript_sha256':expected_transcript_hash,
                'revision':revision,'revision_receipt_sha256':expected_revision_hash,
                'segment_count':len(blocks),'language':language,'include_timestamps':include_timestamps,
                'output_sha256':hashes,'original_job_unchanged':True,'ai_generated':False})
            task.check()
            target=folder/('DOCUMENTOS-'+uuid.uuid4().hex)
            if target.exists() or target.is_symlink():
                raise FileExistsError(str(target))
            staged.rename(target)
    progress('Documentos exportados',100)
    return target
