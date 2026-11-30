"""Windows synthetic historical preservation tests; no transcription or AI."""
import json
import os
from pathlib import Path
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG only")


@pytest.fixture
def history(tmp_path, monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage, "validate_local_folder", lambda p: Path(p))
    base=tmp_path/"legacy"
    folder=base/"MeetingSplit-private"
    folder.mkdir(parents=True)
    files={"manifest.json":b'{"status":"complete","source_name":"PRIVATE-RECORDING"}',
           "TRANSCRIPCION_COMPLETA.txt":b"PRIVATE-TRANSCRIPT",
           "parte_01.mp3":b"synthetic audio",
           "REVISION_TRANSCRIPCION-test/PRIVATE-REVISION.txt":b"corrected text",
           "empty.txt":b""}
    for name,data in files.items():
        path=folder/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    return base,folder,files,tmp_path/"archive"


def test_historical_archive_preserves_exact_bytes_and_opaque_names(history):
    from engine.legacy_meeting_archive import archive_completed_meeting,verify_archive,INVENTORY
    from engine.portable_recovery import unseal
    from engine.portable_stream_recovery import _portable_material,PORTABLE_MAGIC
    from engine.encrypted_stream import _iter_decrypt_stream
    base,folder,files,archive=history
    key=os.urandom(32)
    result=archive_completed_meeting(base,folder.name,archive,key,explicit=True,quiescent=True)
    identity=result["archive_id"]
    assert result==verify_archive(archive,identity,key)
    assert result["files"]==len(files)
    assert {name:(folder/name).read_bytes() for name in files}==files
    payload=unseal((archive/INVENTORY).read_bytes(),identity,key)
    entries=json.loads(payload["history.json"])["entries"]
    _,resolve=_portable_material(key)
    restored={}
    for entry in entries:
        with (archive/entry["slot"]).open("rb") as handle:
            restored[entry["path"]]=b"".join(_iter_decrypt_stream(handle,identity,entry["slot"],
                max_total_bytes=entry["bytes"],magic=PORTABLE_MAGIC,resolve_key=resolve))
    assert restored==files
    for path in archive.iterdir():
        raw=path.read_bytes()
        assert b"PRIVATE-RECORDING" not in raw
        assert b"PRIVATE-TRANSCRIPT" not in raw
        assert b"PRIVATE-REVISION" not in raw
    with pytest.raises(FileExistsError):
        archive_completed_meeting(base,folder.name,archive,key,explicit=True,quiescent=True)


def test_history_archive_refuses_wrong_key_and_tampering(history):
    from engine.legacy_meeting_archive import archive_completed_meeting,verify_archive
    base,folder,files,archive=history
    key=os.urandom(32)
    identity=archive_completed_meeting(base,folder.name,archive,key,
        explicit=True,quiescent=True)["archive_id"]
    with pytest.raises(ValueError):
        verify_archive(archive,identity,os.urandom(32))
    path=archive/"member-0000.enc"
    raw=path.read_bytes()
    path.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
    with pytest.raises(ValueError):
        verify_archive(archive,identity,key)
    assert {name:(folder/name).read_bytes() for name in files}==files


def test_history_archive_rejects_unapproved_incomplete_and_cancelled(history):
    from engine.legacy_meeting_archive import archive_completed_meeting
    base,folder,files,archive=history
    key=os.urandom(32)
    with pytest.raises(ValueError,match="authorization"):
        archive_completed_meeting(base,folder.name,archive,key)
    with pytest.raises(RuntimeError,match="cancelled"):
        archive_completed_meeting(base,folder.name,archive,key,explicit=True,
            quiescent=True,cancelled=lambda:True)
    with pytest.raises(ValueError,match="outside"):
        archive_completed_meeting(base,folder.name,base/"copy",key,explicit=True,quiescent=True)
    (folder/"manifest.json").write_bytes(b'{"status":"failed"}')
    with pytest.raises(ValueError,match="completed"):
        archive_completed_meeting(base,folder.name,archive,key,explicit=True,quiescent=True)
    assert not archive.exists()
