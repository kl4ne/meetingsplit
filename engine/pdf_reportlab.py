"""Isolated ReportLab PDF candidate, no Qt renderer, no network, plain text.

Not a production dependency until the independent text and license gates pass.
"""
from pathlib import Path
import re
import threading

_LOCK=threading.Lock()


def _wrap(text,width,measure):
    """Wrap on actual spaces where possible, split overlong words without omission."""
    for line in re.split(r'\r\n|\r|\n',text):
        line=line.expandtabs(4)
        if not line:
            yield ''
            continue
        while line:
            if measure(line)<=width:
                yield line
                break
            lo,hi=1,len(line)
            while lo<hi:
                mid=(lo+hi+1)//2
                if measure(line[:mid])<=width:lo=mid
                else:hi=mid-1
            if measure(line[:lo])>width:
                raise ValueError('Character exceeds available PDF line width')
            boundary=line.rfind(' ',0,lo+1)
            split=boundary+1 if boundary>0 and boundary<lo else lo
            yield line[:split]
            line=line[split:]


def write_pdf(path,title,meta,blocks,task):
    """Render searchable text using embedded ReportLab Vera fonts.

    Reject unavailable glyphs instead of silently replacing words. Intended
    first scope is supported Latin text; no complex-script shaping claim.
    """
    import reportlab
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    import unicodedata

    path=Path(path)
    if path.exists() or path.is_symlink():
        raise FileExistsError(str(path))
    task.check()
    fonts=Path(reportlab.__file__).resolve().parent/'fonts'
    with _LOCK:
        regular=TTFont('MeetingSplitVera',str(fonts/'Vera.ttf'))
        bold=TTFont('MeetingSplitVeraBold',str(fonts/'VeraBd.ttf'))
        pdfmetrics.registerFont(regular)
        pdfmetrics.registerFont(bold)
        sections=[(title,'MeetingSplitVeraBold',18,12),(meta,'MeetingSplitVera',10,14)]
        sections.extend((line,'MeetingSplitVera',11,6) for line in blocks)
        for text,font,size,gap in sections:
            task.check()
            cmap=pdfmetrics.getFont(font).face.charToGlyph
            for char in text:
                if char in '\r\n\t':continue
                if (not cmap.get(ord(char)) or unicodedata.bidirectional(char) in ('R','AL','AN')
                        or unicodedata.category(char).startswith('M')):
                    raise ValueError(f'Unsupported PDF character U+{ord(char):04X}; use Word export')
        width,height=letter
        margin=54
        out=canvas.Canvas(str(path),pagesize=letter,pageCompression=1,invariant=1)
        out.setCreator('MeetingSplit')
        out.setTitle(title)
        y=height-margin
        for text,font,size,gap in sections:
            task.check()
            measure=lambda line:pdfmetrics.stringWidth(line,font,size)
            for line in _wrap(text,width-2*margin,measure):
                task.check()
                if y-size<margin:
                    out.showPage()
                    y=height-margin
                out.setFont(font,size)
                out.setFillColorRGB(.13,.22,.32) if font.endswith('Bold') else out.setFillColorRGB(.12,.12,.12)
                out.drawString(margin,y-size,line)
                y-=size*1.4
            y-=gap
        task.check()
        out.save()
        task.check()
    with path.open('rb') as stream:
        if stream.read(5)!=b'%PDF-':
            raise RuntimeError('PDF writer failed')
        stream.seek(max(0,path.stat().st_size-2048))
        if b'%%EOF' not in stream.read():
            raise RuntimeError('Incomplete PDF')
