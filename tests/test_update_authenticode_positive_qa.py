"""Real Authenticode acceptance on a disposable Windows CI runner.

The workflow signs a copy of pip's launcher with an ephemeral QA-only
certificate. No MeetingSplit installer, production key or executable launch.
"""
import hashlib
import os
from pathlib import Path
import re
import struct

import pytest

from engine import update_authenticode as auth
from test_update_verifier import signed


def _alter_section(payload):
    """Change one byte in a PE section covered by Authenticode."""
    data = bytearray(payload)
    assert data[:2] == b'MZ'
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    assert data[pe:pe+4] == b'PE\0\0'
    count = struct.unpack_from('<H', data, pe+6)[0]
    optional_size = struct.unpack_from('<H', data, pe+20)[0]
    sections = pe+24+optional_size
    for i in range(count):
        off = sections+40*i
        name = bytes(data[off:off+8]).rstrip(b'\0')
        size, raw = struct.unpack_from('<II', data, off+16)
        if name == b'.text' and size and 0 < raw < len(data):
            data[raw] ^= 1
            return bytes(data)
    raise AssertionError('QA launcher has no writable .text fixture byte')


@pytest.mark.skipif(os.name != 'nt', reason='Windows Authenticode required')
def test_real_signed_pe_acceptance(signed, tmp_path):
    assert os.environ.get('GITHUB_ACTIONS') == 'true', 'Disposable CI only'
    source = Path(os.environ['MS_QA_SIGNED_PE'])
    pin = os.environ['MS_QA_CERT_SHA256']
    assert re.fullmatch(r'[0-9a-f]{64}', pin)
    manifest, _, verify = signed
    path = tmp_path / manifest['filename']

    def authorize(payload):
        path.write_bytes(payload)
        return verify(dict(manifest, bytes=len(payload),
                           sha256=hashlib.sha256(payload).hexdigest()))

    original = source.read_bytes()
    update = authorize(original)
    assert auth._inspect(path) == {
        'status': 'Valid', 'signature_type': 'Authenticode',
        'certificate_sha256': pin,
    }
    assert auth.verify_authenticode(path, update, trusted_certificate_hashes=[pin])
    assert path.read_bytes() == original

    wrong_pin = ('0' if pin[0] != '0' else '1') + pin[1:]
    with pytest.raises(ValueError, match='not trusted'):
        auth.verify_authenticode(path, update, trusted_certificate_hashes=[wrong_pin])

    modified = _alter_section(original)
    path.write_bytes(modified)
    with pytest.raises(ValueError, match='digest mismatch'):
        auth.verify_authenticode(path, update, trusted_certificate_hashes=[pin])

    # Even if an independently signed test manifest authorizes changed bytes,
    # the original embedded Windows signature must still fail.
    changed_update = authorize(modified)
    assert auth._inspect(path)['status'] != 'Valid'
    with pytest.raises(ValueError, match='not trusted'):
        auth.verify_authenticode(path, changed_update, trusted_certificate_hashes=[pin])
