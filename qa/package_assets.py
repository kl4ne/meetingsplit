"""Conservative frozen-package gates for new PDF assets and native media.

Evidence only. Passing does not certify redistribution rights or security.
"""
from pathlib import Path
import re
from qa.native_inventory import hash_file

VERA={
    'Vera.ttf':'c4c45690b345435b2cba52ecabe275f05e49b389b39fe68ad03afbb551288d3d',
    'VeraBd.ttf':'cc037385e4d55bfde89b13e03091ee93bf40c0c52ddd391ff031ab276f13b8e9',
    'bitstream-vera-license.txt':'3361d054759a2fc686a2c058be82deaf9c2e6fe549be9004d7935a6c1736315d',
}
MEDIA=re.compile(r'^(?:avcodec|avformat|avutil|avfilter|avdevice|swscale|swresample|postproc)[-_]?\d.*\.dll$',re.I)

def blockers(root):
    root=Path(root)
    problems=[]
    fonts=root/'_internal'/'reportlab'/'fonts'
    for name,expected in VERA.items():
        path=fonts/name
        if not path.is_file() or path.is_symlink() or hash_file(path)!=expected:
            problems.append('Missing or changed PDF font/notice: '+name)
    media={}
    for path in root.rglob('*'):
        if not path.is_file():continue
        name=path.name.casefold()
        # Exclude the unused DarkGarden font itself, not its copyright notices.
        if name.startswith('darkgarden') and path.suffix.casefold() in ('.ttf','.otf','.pfb','.pfa','.afm'):
            problems.append('Unused DarkGarden font entered package: '+str(path.relative_to(root)))
        if MEDIA.fullmatch(name):
            media.setdefault(name,[]).append((path,hash_file(path)))
    for name,entries in sorted(media.items()):
        if len({digest for _,digest in entries})>1:
            problems.append('Different native media binaries share basename: '+name)
    return problems
