import pytest
from desktop import protected_hardware_qa as qa


def test_gpu_acceptance_requires_actual_device_and_only_missing_window():
    qa._events([qa.GPU,qa.FIRST],first=True)
    qa._events([qa.GPU,qa.SECOND],first=False)
    for events in ([qa.CPU,qa.SECOND],[qa.SECOND],[qa.GPU,qa.FIRST,qa.SECOND]):
        with pytest.raises(RuntimeError):
            qa._events(events,first=False)


def test_protected_gpu_qa_rejects_source_mode_and_nonisolated_root(tmp_path,monkeypatch):
    monkeypatch.setattr(qa,"validate_local_folder",lambda path:path)
    monkeypatch.setattr(qa.sys,"frozen",False,raising=False)
    with pytest.raises(ValueError,match="Frozen"):
        qa._root(tmp_path)
    monkeypatch.setattr(qa.sys,"frozen",True,raising=False)
    with pytest.raises(ValueError,match="Dedicated"):
        qa._root(tmp_path)
    root=tmp_path/"MeetingSplit-Protected-QA-test"
    root.mkdir()
    for name in ("Modelos","Componentes"):
        (root/name).mkdir()
    assert qa._root(root)==root
    (root/"existing-recording.wav").write_bytes(b"private")
    with pytest.raises(ValueError,match="only prepared"):
        qa._root(root)
