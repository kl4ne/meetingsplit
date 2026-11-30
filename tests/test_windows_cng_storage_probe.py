import os
import secrets

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


def test_aes256_gcm_round_trip_and_aad_authentication():
    from qa.windows_cng_storage_probe import aes_gcm_decrypt, aes_gcm_encrypt
    key, nonce = secrets.token_bytes(32), secrets.token_bytes(12)
    aad = b"MeetingSplit|project-1|audio.wav|chunk-0"
    plaintext = secrets.token_bytes(1024 * 1024 + 17)
    ciphertext, tag = aes_gcm_encrypt(key, nonce, aad, plaintext)
    assert len(ciphertext) == len(plaintext)
    assert len(tag) == 16
    assert aes_gcm_decrypt(key, nonce, aad, ciphertext, tag) == plaintext
    with pytest.raises(OSError):
        aes_gcm_decrypt(key, nonce, aad + b"x", ciphertext, tag)


def test_aes256_gcm_rejects_modified_ciphertext_and_tag():
    from qa.windows_cng_storage_probe import aes_gcm_decrypt, aes_gcm_encrypt
    key, nonce = secrets.token_bytes(32), secrets.token_bytes(12)
    ciphertext, tag = aes_gcm_encrypt(key, nonce, b"metadata", b"audio-derived data")
    damaged = bytearray(ciphertext)
    damaged[0] ^= 1
    with pytest.raises(OSError):
        aes_gcm_decrypt(key, nonce, b"metadata", bytes(damaged), tag)
    bad_tag = bytearray(tag)
    bad_tag[-1] ^= 1
    with pytest.raises(OSError):
        aes_gcm_decrypt(key, nonce, b"metadata", ciphertext, bytes(bad_tag))


def test_dpapi_current_user_key_wrap_and_wrong_entropy_rejection():
    from qa.windows_cng_storage_probe import dpapi_protect, dpapi_unprotect
    key = secrets.token_bytes(32)
    entropy = b"MeetingSplit|project-1|key-wrap-v1"
    wrapped = dpapi_protect(key, entropy)
    assert wrapped != key
    assert dpapi_unprotect(wrapped, entropy) == key
    with pytest.raises(OSError):
        dpapi_unprotect(wrapped, entropy + b"wrong")


def test_aes_rejects_wrong_key_or_nonce_sizes():
    from qa.windows_cng_storage_probe import aes_gcm_encrypt
    with pytest.raises(ValueError):
        aes_gcm_encrypt(b"x" * 31, b"n" * 12, b"", b"test")
    with pytest.raises(ValueError):
        aes_gcm_encrypt(b"x" * 32, b"n" * 11, b"", b"test")
