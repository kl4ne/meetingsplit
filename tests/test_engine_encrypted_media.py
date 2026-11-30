"""Synthetic real FFmpeg path, internal engine modules only."""
import hashlib
import os
from pathlib import Path
import struct
import wave

import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


@pytest.fixture
def fixture(tmp_path,monkeypatch):
    from desktop import storage
    from engine.encrypted_meeting import EncryptedMeeting
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():
        pytest.skip("Pinned FFmpeg not prepared")
    source=tmp_path/"synthetic.wav"
    pcm=struct.pack("<160h",*range(160))*500
    with wave.open(str(source),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(pcm)
    raw=source.read_bytes()
    def meeting(digest=None):
        return EncryptedMeeting.create_internal(tmp_path,source_name="synthetic",
            source_sha256=digest or hashlib.sha256(raw).hexdigest(),source_bytes=len(raw),
            settings_sha256="b"*64,duration_seconds=5,part_count=1)
    return tmp_path,source,raw,pcm,ffmpeg,meeting


def test_import_and_reopen(fixture):
    from engine.encrypted_media import import_internal,open_internal
    from engine.encrypted_objects import NAMESPACE
    root,source,raw,pcm,ffmpeg,create=fixture
    m=create()
    reader=import_internal(root,m.identity,source,ffmpeg,fragment_frames=16000)
    assert reader.samples==80000
    assert reader.read_samples(15000,35000)==pcm[30000:70000]
    assert open_internal(root,m.identity).read_samples(0,80000)==pcm
    assert source.read_bytes()==raw
    folder=root/(NAMESPACE+m.identity)
    for path in folder.rglob("*"):
        if path.is_file():
            assert path.read_bytes()==b"0" or path.read_bytes().startswith(b"MSVLT002")
    with pytest.raises(FileExistsError):
        import_internal(root,m.identity,source,ffmpeg)


def test_wrong_source_no_publication(fixture):
    from engine.encrypted_media import import_internal
    from engine.encrypted_objects import NAMESPACE
    root,source,raw,pcm,ffmpeg,create=fixture
    m=create("0"*64)
    with pytest.raises(ValueError,match="identity"):
        import_internal(root,m.identity,source,ffmpeg)
    folder=root/(NAMESPACE+m.identity)
    assert not (folder/"media").exists()
    assert not list(folder.glob(".media-cipher-*"))
    assert source.read_bytes()==raw


def test_corrupt_index_rejected(fixture):
    from engine.encrypted_media import import_internal,open_internal
    from engine.encrypted_objects import NAMESPACE
    root,source,raw,pcm,ffmpeg,create=fixture
    m=create()
    import_internal(root,m.identity,source,ffmpeg)
    index=root/(NAMESPACE+m.identity)/"media"/"index.vault"
    data=bytearray(index.read_bytes());data[-1]^=1;index.write_bytes(data)
    with pytest.raises(ValueError):
        open_internal(root,m.identity)


def test_cancelled_no_publication(fixture):
    from engine.encrypted_media import import_internal
    from engine.encrypted_objects import NAMESPACE
    root,source,raw,pcm,ffmpeg,create=fixture
    m=create()
    with pytest.raises(RuntimeError,match="cancelled"):
        import_internal(root,m.identity,source,ffmpeg,cancelled=lambda:True)
    assert not (root/(NAMESPACE+m.identity)/"media").exists()
