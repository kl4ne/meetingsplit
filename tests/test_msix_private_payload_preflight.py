import pytest

from qa.msix_private_payload_preflight import compare_payload
from qa.native_inventory import inventory_package


def fixture(root):
    (root/'MeetingSplit.exe').write_bytes(b'synthetic only')
    (root/'_internal').mkdir()
    (root/'_internal'/'sample.dll').write_bytes(b'fixture')
    return inventory_package(root)


def test_unchanged_payload(tmp_path):
    receipt=fixture(tmp_path)
    assert compare_payload(tmp_path,receipt)==2


@pytest.mark.parametrize('change',['tamper','extra','missing','rename'])
def test_changes_rejected(tmp_path,change):
    receipt=fixture(tmp_path)
    target=tmp_path/'_internal'/'sample.dll'
    if change=='tamper':
        target.write_bytes(b'changed')
    elif change=='extra':
        (tmp_path/'extra.txt').touch()
    elif change=='missing':
        target.unlink()
    else:
        target.rename(tmp_path/'_internal'/'another.dll')
    with pytest.raises(ValueError):
        compare_payload(tmp_path,receipt)


def test_link_rejected(tmp_path):
    receipt=fixture(tmp_path)
    try:
        (tmp_path/'linked.dll').symlink_to(tmp_path/'MeetingSplit.exe')
    except OSError:
        pytest.skip('Runner cannot create symlink')
    with pytest.raises(ValueError):
        compare_payload(tmp_path,receipt)
