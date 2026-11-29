"""Regressions for safe ZIP staging, no inference or network."""
import os
from zipfile import ZipFile

import pytest

from engine.control import Cancellation, JobCancelled
from engine.output import pack_result


@pytest.mark.parametrize('link_kind', ['hardlink', 'symlink'])
def test_preexisting_legacy_partial_does_not_modify_linked_file(tmp_path, link_kind):
    folder = tmp_path / 'job'
    folder.mkdir()
    original = tmp_path / 'outside.txt'
    original.write_bytes(b'preserve original')
    target = folder / 'RESULTADOS_COMPLETOS.zip'
    legacy = target.with_suffix('.zip.partial')
    try:
        if link_kind == 'hardlink':
            os.link(original, legacy)
        else:
            legacy.symlink_to(original)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f'Link unsupported: {exc}')
    (folder / 'TRANSCRIPCION_SIN_MARCAS.txt').write_text('Texto 123', encoding='utf-8')
    pack_result(folder, target)
    assert original.read_bytes() == b'preserve original'
    assert legacy.read_bytes() == b'preserve original'
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        assert archive.read('RESULTADOS_COMPLETOS/Transcripciones/TRANSCRIPCION_SIN_MARCAS.txt') == b'Texto 123'
        assert not any(name.endswith('.partial') for name in archive.namelist())
    assert not list(folder.glob('.zip-*.partial'))


def test_cancel_reexport_preserves_existing_zip_and_cleans_own_partial(tmp_path):
    target = tmp_path / 'RESULTADOS_COMPLETOS.zip'
    source = tmp_path / 'parte_01.wav'
    source.write_bytes(b'old')
    pack_result(tmp_path, target)
    previous = target.read_bytes()
    source.write_bytes(b'x' * (2 * 1024 * 1024))
    class Stop(Cancellation):
        def __init__(self):
            super().__init__()
            self.calls = 0

        def check(self):
            self.calls += 1
            if self.calls >= 5:
                self.cancel()
            super().check()
    with pytest.raises(JobCancelled):
        pack_result(tmp_path, target, Stop())
    assert target.read_bytes() == previous
    assert not list(tmp_path.glob('.zip-*.partial'))


def test_failed_replacement_keeps_old_zip_and_cleans_own_partial(tmp_path, monkeypatch):
    target = tmp_path / 'RESULTADOS_COMPLETOS.zip'
    (tmp_path / 'parte_01.wav').write_bytes(b'old')
    pack_result(tmp_path, target)
    previous = target.read_bytes()
    from pathlib import Path
    def fail_replace(self, dest):
        raise PermissionError('simulated locked result')
    monkeypatch.setattr(Path, 'replace', fail_replace)
    with pytest.raises(PermissionError, match='locked result'):
        pack_result(tmp_path, target)
    assert target.read_bytes() == previous
    assert not list(tmp_path.glob('.zip-*.partial'))
