"""Readable timecoded exports and deterministic local bundle packaging."""
from __future__ import annotations
import os
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
from .control import Cancellation


def clock_srt(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    h, remainder = divmod(milliseconds, 3600000)
    m, remainder = divmod(remainder, 60000)
    s, ms = divmod(remainder, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def format_srt(rows: list[dict]) -> str:
    pieces = []
    for i, row in enumerate(rows, 1):
        if not row.get('text','').strip():
            continue
        start = max(0.0, float(row['start']))
        end = max(start + .1, float(row['end']))
        pieces.append(f'{i}\n{clock_srt(start)} --> {clock_srt(end)}\n{row["text"].strip()}\n')
    return '\n'.join(pieces) + ('\n' if pieces else '')


def _archive_path(path: Path) -> str:
    name = path.name
    extension = path.suffix.casefold()
    if extension == '.json':
        folder = 'Datos_JSON'
    elif name in ('RESUMEN_Y_MINUTA_LOCAL.md', 'MINUTA_NO_GENERADA.txt'):
        folder = 'Minutas'
    elif name == 'AUDIO_MEJORADO.wav':
        folder = 'Audio'
    elif name.startswith('parte_') and extension in ('.mp3', '.m4a', '.wav'):
        folder = 'Audio'
    elif name.casefold().startswith('transcripci') and extension in ('.txt', '.srt'):
        folder = 'Transcripciones'
    elif name.startswith('INSTRUCCIONES_'):
        folder = 'Instrucciones'
    else:
        folder = 'Otros'
    return f'{folder}/{name}'


def pack_result(folder: Path, target: Path, cancel: Cancellation|None=None, *, included_names: set[str]|None=None, manifest_text: str|None=None) -> dict:
    """ZIP is stored (audio is already compressed), assembled with atomic replacement."""
    if manifest_text is not None and (included_names is None or 'manifest.json' not in included_names):
        raise ValueError('Manifest snapshot requires explicit manifest selection')
    if included_names is not None:
        for name in included_names:
            path = folder / name
            if (Path(name).name != name or name.startswith('.') or name.endswith('.partial')
                    or name == target.name or not path.is_file() or path.is_symlink()):
                raise ValueError('Unsafe or missing selected ZIP member: '+name)
    # Create a unique file exclusively and write through its open descriptor.
    # Never truncate a pre-existing predictable temporary path or its links.
    fd, name = tempfile.mkstemp(prefix='.zip-', suffix='.partial', dir=target.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, 'w+b') as staging, ZipFile(staging, 'w', ZIP_STORED, allowZip64=True) as zipped:
            root = 'RESULTADOS_COMPLETOS/'
            zipped.mkdir(root)
            directories = set()
            written = set()
            for path in sorted(folder.iterdir()):
                if cancel: cancel.check()
                if included_names is not None and path.name not in included_names:
                    continue
                if path.is_file() and not path.is_symlink() and not path.name.startswith('.') and path.name != target.name and not path.name.endswith('.partial'):
                    member = _archive_path(path)
                    directory = member.split('/', 1)[0] + '/'
                    if directory not in directories:
                        zipped.mkdir(root + directory)
                        directories.add(directory)
                    if manifest_text is not None and path.name == 'manifest.json':
                        # The on-disk manifest remains pending until ZIP publication.
                        # Preserve the same UTF-8 and newline representation as _write_json.
                        zipped.writestr(root + member, manifest_text.replace('\n', os.linesep).encode('utf-8'))
                    else:
                        with path.open('rb') as source, zipped.open(root + member,'w',force_zip64=True) as sink:
                            while chunk := source.read(1024*1024):
                                if cancel: cancel.check()
                                sink.write(chunk)
                    written.add(path.name)
            if included_names is not None and written != included_names:
                raise ValueError('Selected ZIP members changed during packaging')
        if cancel: cancel.check()
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
    return {'name': target.name, 'bytes': target.stat().st_size}
