"""Archive privacy and recovery integrity; no real model or user audio."""
import json
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from engine import job
from engine.control import Cancellation, JobCancelled
from engine.output import pack_result


@pytest.fixture
def split_config(tmp_path, monkeypatch):
    source = tmp_path/'recording.wav'
    source.write_bytes(b'original synthetic recording')
    monkeypatch.setattr(job, 'validate_local_folder', lambda path: Path(path).resolve(strict=True))
    monkeypatch.setattr(job, 'probe', lambda path: 600)
    monkeypatch.setattr(job, 'detect_silences', lambda *a, **k: [])
    monkeypatch.setattr(job.shutil, 'disk_usage', lambda path: SimpleNamespace(free=10*1024**3))
    calls = []
    def export(src, dest, clip, fmt, cancel):
        calls.append(clip.number)
        dest.write_bytes(f'clip {clip.number}'.encode())
        return {'file': dest.name, 'bytes': dest.stat().st_size}
    monkeypatch.setattr(job, 'export_clip', export)
    return {'file': str(source), 'output': str(tmp_path), 'action': 'split',
            'minutes': 5, 'format': 'wav', 'zip_output': True}, calls


def test_resume_archive_excludes_unrelated_files(split_config, tmp_path):
    config, calls = split_config
    task = Cancellation()
    def interrupt(message, percent):
        if 'Exportando audio 2' in message:
            task.cancel()
            task.check()
    with pytest.raises(JobCancelled):
        job.run_job(config, interrupt, task)
    folder = next(tmp_path.glob('MeetingSplit-*'))
    previous = (folder/'parte_01.wav').read_bytes()
    extras = {'personal.txt': b'not meeting output',
              'parte_99.wav': b'unrecorded audio',
              'transcripcion_parte_01.json': b'unrelated transcript',
              'RESUMEN_Y_MINUTA_LOCAL.md': b'stale unrelated report'}
    for name, data in extras.items():
        (folder/name).write_bytes(data)
    config['resume_folder'] = str(folder)
    assert job.run_job(config, lambda *a: None) == folder
    manifest = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    with ZipFile(folder/'RESULTADOS_COMPLETOS.zip') as archive:
        names = {name for name in archive.namelist() if not name.endswith('/')}
        expected = {'RESULTADOS_COMPLETOS/Audio/'+item['file'] for item in manifest['exports']}
        expected.update(('RESULTADOS_COMPLETOS/Datos_JSON/manifest.json',
                         'RESULTADOS_COMPLETOS/Instrucciones/INSTRUCCIONES_CHATGPT_GEMINI.txt'))
        assert names == expected
        assert archive.testzip() is None
    assert calls.count(1) == 1
    assert (folder/'parte_01.wav').read_bytes() == previous
    assert all((folder/name).read_bytes() == data for name,data in extras.items())


def test_retry_rejects_corrupted_recorded_audio_before_generation(tmp_path, monkeypatch):
    folder = tmp_path/'MeetingSplit-synthetic'
    folder.mkdir()
    audio = folder/'parte_01.mp3'
    audio.write_bytes(b'original')
    rows = [{'start': 0, 'end': 1, 'text': 'Hola'}]
    checkpoint = folder/'transcripcion_parte_01.json'
    job._write_json(checkpoint, {'segments': rows})
    manifest = {'status':'complete','summary_status':'failed','clips':[{'number':1}],
                'checkpoints':{'1': job._sha256(checkpoint, Cancellation())},
                'exports':[{'file':audio.name,'sha256':job._sha256(audio,Cancellation())}],
                'resume_signature':{'settings':{'action':'both','local_summary':True,'zip_output':True}}}
    job._write_json(folder/'manifest.json', manifest)
    old_manifest = (folder/'manifest.json').read_bytes()
    audio.write_bytes(b'damaged')
    monkeypatch.setattr(job,'validate_local_folder',lambda path:Path(path).resolve(strict=True))
    monkeypatch.setattr(job,'_generate_minutes',lambda *a:pytest.fail('must not generate before integrity verification'))
    with pytest.raises(ValueError, match='Checkpoint integrity failed'):
        job.retry_minutes(folder,tmp_path,lambda *a:None)
    assert audio.read_bytes() == b'damaged'
    assert (folder/'manifest.json').read_bytes() == old_manifest
    assert not (folder/'RESULTADOS_COMPLETOS.zip').exists()


@pytest.mark.parametrize('name', ['../parte_01.mp3','parte_01.exe','other.txt'])
def test_invalid_recorded_export_names_rejected(name):
    with pytest.raises(ValueError,match='recorded audio filename'):
        job._recorded_exports({'exports':[{'file':name}]})


def test_duplicate_recorded_exports_rejected():
    with pytest.raises(ValueError,match='duplicate'):
        job._recorded_exports({'exports':[{'file':'parte_01.mp3'}]*2})


def test_failed_minutes_excludes_stale_report(tmp_path):
    for name in ('MINUTA_NO_GENERADA.txt','MINUTA_EVIDENCIAS.json','RESUMEN_Y_MINUTA_LOCAL.md',
                 'TRANSCRIPCION_COMPLETA.txt','TRANSCRIPCION_SIN_MARCAS.txt'):
        (tmp_path/name).write_text(name,encoding='utf-8')
    manifest={'summary_status':'failed','resume_signature':{'settings':{
        'action':'transcribe','local_summary':True}}}
    names=job._job_archive_names(tmp_path,manifest)
    assert names == {'manifest.json','MINUTA_NO_GENERADA.txt','TRANSCRIPCION_COMPLETA.txt',
                     'TRANSCRIPCION_SIN_MARCAS.txt'}


def test_selected_missing_member_keeps_previous_zip(tmp_path):
    target=tmp_path/'RESULTADOS_COMPLETOS.zip'
    (tmp_path/'a.txt').write_bytes(b'a')
    pack_result(tmp_path,target,included_names={'a.txt'})
    old=target.read_bytes()
    with pytest.raises(ValueError,match='missing selected'):
        pack_result(tmp_path,target,included_names={'missing.txt'})
    assert target.read_bytes()==old


def test_selected_member_symlink_rejected(tmp_path):
    source=tmp_path/'original.txt'
    source.write_bytes(b'not selected')
    link=tmp_path/'selected.txt'
    try:
        link.symlink_to(source)
    except (OSError,NotImplementedError) as exc:
        pytest.skip(f'Symlink unavailable: {exc}')
    with pytest.raises(ValueError,match='Unsafe'):
        pack_result(tmp_path,tmp_path/'RESULTADOS_COMPLETOS.zip',included_names={link.name})
    assert source.read_bytes()==b'not selected'


def test_interrupted_archive_publication_can_resume_without_audio(split_config, tmp_path, monkeypatch):
    config, calls = split_config
    original_pack = job.pack_result
    def power_loss(folder, target, **kwargs):
        target.write_bytes(b'previous stale ZIP')
        raise KeyboardInterrupt('simulated abrupt interruption')
    monkeypatch.setattr(job, 'pack_result', power_loss)
    with pytest.raises(KeyboardInterrupt):
        job.run_job(config, lambda *a:None)
    folder = next(tmp_path.glob('MeetingSplit-*'))
    manifest_path = folder/'manifest.json'
    pending = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert pending['status'] != 'complete'
    assert pending['archive_pending']['files']
    assert (folder/'RESULTADOS_COMPLETOS.zip').read_bytes() == b'previous stale ZIP'
    before = list(calls)
    monkeypatch.setattr(job, 'pack_result', original_pack)
    monkeypatch.setattr(job, 'probe', lambda *a:pytest.fail('must not inspect audio again'))
    config['resume_folder'] = str(folder)
    assert job.run_job(config, lambda *a:None) == folder
    assert calls == before
    final = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert final['status'] == 'complete' and 'archive_pending' not in final
    with ZipFile(folder/'RESULTADOS_COMPLETOS.zip') as archive:
        assert archive.testzip() is None
        assert archive.read('RESULTADOS_COMPLETOS/Datos_JSON/manifest.json') == manifest_path.read_bytes()


def test_pending_archive_rejects_modified_output(split_config, tmp_path, monkeypatch):
    config, calls = split_config
    def stop(folder, target, **kwargs):
        raise KeyboardInterrupt
    monkeypatch.setattr(job, 'pack_result', stop)
    with pytest.raises(KeyboardInterrupt):
        job.run_job(config, lambda *a:None)
    folder = next(tmp_path.glob('MeetingSplit-*'))
    (folder/'parte_01.wav').write_bytes(b'changed after crash')
    config['resume_folder'] = str(folder)
    monkeypatch.setattr(job, 'pack_result', lambda *a,**k:pytest.fail('must not publish corrupt output'))
    before = list(calls)
    with pytest.raises(ValueError, match='Checkpoint integrity failed'):
        job.run_job(config, lambda *a:None)
    assert calls == before
    assert (folder/'parte_01.wav').read_bytes() == b'changed after crash'
    assert not (folder/'RESULTADOS_COMPLETOS.zip').exists()


def test_pending_archive_does_not_trigger_minutes_retry():
    assert not job._minutes_pending({'status':'started','transcript_ready':True,
                                     'summary_status':'needs_review','archive_pending':{'files':{}}})
