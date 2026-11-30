"""QA-only Windows CNG AES-256-GCM and DPAPI feasibility probe.

Not production storage. Does not create/decrypt files or integrate with MeetingSplit.
The caller supplies key/nonce/AAD explicitly so tests can verify tamper rejection.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import os

if os.name != "nt":
    raise OSError("Windows CNG/DPAPI probe is Windows-only")

_UCHAR = ctypes.c_ubyte
_ULONG = ctypes.c_ulong
_ULONGLONG = ctypes.c_ulonglong
_HANDLE = ctypes.c_void_p
_STATUS = ctypes.c_long
_BCRYPT_CHAINING_MODE = "ChainingMode"
_BCRYPT_CHAIN_MODE_GCM = "ChainingModeGCM"
_BCRYPT_AES_ALGORITHM = "AES"
_BCRYPT_AUTHENTICATED_CIPHER_MODE_INFO_VERSION = 1
_CRYPTPROTECT_UI_FORBIDDEN = 0x1


class _AuthInfo(ctypes.Structure):
    _fields_ = [
        ("cbSize", _ULONG),
        ("dwInfoVersion", _ULONG),
        ("pbNonce", ctypes.POINTER(_UCHAR)),
        ("cbNonce", _ULONG),
        ("pbAuthData", ctypes.POINTER(_UCHAR)),
        ("cbAuthData", _ULONG),
        ("pbTag", ctypes.POINTER(_UCHAR)),
        ("cbTag", _ULONG),
        ("pbMacContext", ctypes.POINTER(_UCHAR)),
        ("cbMacContext", _ULONG),
        ("cbAAD", _ULONG),
        ("cbData", _ULONGLONG),
        ("dwFlags", _ULONG),
    ]


class _DataBlob(ctypes.Structure):
    _fields_ = [("cbData", _ULONG), ("pbData", ctypes.POINTER(_UCHAR))]


_bcrypt = ctypes.WinDLL("bcrypt.dll", use_last_error=True)
_crypt32 = ctypes.WinDLL("crypt32.dll", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32.dll", use_last_error=True)

_bcrypt.BCryptOpenAlgorithmProvider.argtypes = [
    ctypes.POINTER(_HANDLE), wintypes.LPCWSTR, wintypes.LPCWSTR, _ULONG
]
_bcrypt.BCryptOpenAlgorithmProvider.restype = _STATUS
_bcrypt.BCryptSetProperty.argtypes = [
    _HANDLE, wintypes.LPCWSTR, ctypes.POINTER(_UCHAR), _ULONG, _ULONG
]
_bcrypt.BCryptSetProperty.restype = _STATUS
_bcrypt.BCryptGenerateSymmetricKey.argtypes = [
    _HANDLE, ctypes.POINTER(_HANDLE), ctypes.POINTER(_UCHAR), _ULONG,
    ctypes.POINTER(_UCHAR), _ULONG, _ULONG
]
_bcrypt.BCryptGenerateSymmetricKey.restype = _STATUS
_bcrypt.BCryptEncrypt.argtypes = [
    _HANDLE, ctypes.POINTER(_UCHAR), _ULONG, ctypes.c_void_p,
    ctypes.POINTER(_UCHAR), _ULONG, ctypes.POINTER(_UCHAR), _ULONG,
    ctypes.POINTER(_ULONG), _ULONG
]
_bcrypt.BCryptEncrypt.restype = _STATUS
_bcrypt.BCryptDecrypt.argtypes = _bcrypt.BCryptEncrypt.argtypes
_bcrypt.BCryptDecrypt.restype = _STATUS
_bcrypt.BCryptDestroyKey.argtypes = [_HANDLE]
_bcrypt.BCryptDestroyKey.restype = _STATUS
_bcrypt.BCryptCloseAlgorithmProvider.argtypes = [_HANDLE, _ULONG]
_bcrypt.BCryptCloseAlgorithmProvider.restype = _STATUS

_crypt32.CryptProtectData.argtypes = [
    ctypes.POINTER(_DataBlob), wintypes.LPCWSTR, ctypes.POINTER(_DataBlob),
    ctypes.c_void_p, ctypes.c_void_p, _ULONG, ctypes.POINTER(_DataBlob)
]
_crypt32.CryptProtectData.restype = wintypes.BOOL
_crypt32.CryptUnprotectData.argtypes = [
    ctypes.POINTER(_DataBlob), ctypes.c_void_p, ctypes.POINTER(_DataBlob),
    ctypes.c_void_p, ctypes.c_void_p, _ULONG, ctypes.POINTER(_DataBlob)
]
_crypt32.CryptUnprotectData.restype = wintypes.BOOL
_kernel32.LocalFree.argtypes = [ctypes.c_void_p]
_kernel32.LocalFree.restype = ctypes.c_void_p


def _buffer(value: bytes):
    if not value:
        return None
    return (_UCHAR * len(value)).from_buffer_copy(value)


def _pointer(buffer):
    return ctypes.cast(buffer, ctypes.POINTER(_UCHAR)) if buffer is not None else None


def _check(status: int, operation: str) -> None:
    if status != 0:
        raise OSError(f"{operation} failed with NTSTATUS 0x{status & 0xffffffff:08x}")


def _auth_info(nonce: bytes, aad: bytes, tag: bytes | None):
    nonce_buf = _buffer(nonce)
    aad_buf = _buffer(aad)
    tag_buf = _buffer(tag) if tag is not None else (_UCHAR * 16)()
    info = _AuthInfo()
    info.cbSize = ctypes.sizeof(_AuthInfo)
    info.dwInfoVersion = _BCRYPT_AUTHENTICATED_CIPHER_MODE_INFO_VERSION
    info.pbNonce = _pointer(nonce_buf)
    info.cbNonce = len(nonce)
    info.pbAuthData = _pointer(aad_buf)
    info.cbAuthData = len(aad)
    info.pbTag = _pointer(tag_buf)
    info.cbTag = len(tag_buf)
    info.pbMacContext = None
    info.cbMacContext = 0
    info.cbAAD = 0
    info.cbData = 0
    info.dwFlags = 0
    return info, (nonce_buf, aad_buf, tag_buf)


def _with_key(key: bytes, operation, nonce: bytes, aad: bytes, data: bytes, tag=None):
    if len(key) != 32 or len(nonce) != 12:
        raise ValueError("AES-256-GCM requires a 32-byte key and 12-byte nonce")
    if len(data) > 16 * 1024 * 1024:
        raise ValueError("QA probe limits each operation to 16 MiB")
    if tag is not None and len(tag) != 16:
        raise ValueError("AES-GCM tag must be 16 bytes")

    algorithm = _HANDLE()
    key_handle = _HANDLE()
    key_buf = _buffer(key)
    mode_buf = ctypes.create_unicode_buffer(_BCRYPT_CHAIN_MODE_GCM)
    status = _bcrypt.BCryptOpenAlgorithmProvider(
        ctypes.byref(algorithm), _BCRYPT_AES_ALGORITHM, None, 0
    )
    _check(status, "BCryptOpenAlgorithmProvider")
    try:
        status = _bcrypt.BCryptSetProperty(
            algorithm, _BCRYPT_CHAINING_MODE,
            ctypes.cast(mode_buf, ctypes.POINTER(_UCHAR)),
            ctypes.sizeof(mode_buf), 0
        )
        _check(status, "BCryptSetProperty(GCM)")
        status = _bcrypt.BCryptGenerateSymmetricKey(
            algorithm, ctypes.byref(key_handle), None, 0,
            _pointer(key_buf), len(key), 0
        )
        _check(status, "BCryptGenerateSymmetricKey")
        try:
            info, keepalive = _auth_info(nonce, aad, tag)
            source = _buffer(data) or (_UCHAR * 1)()
            output = (_UCHAR * max(1, len(data)))()
            written = _ULONG()
            fn = _bcrypt.BCryptEncrypt if operation == "encrypt" else _bcrypt.BCryptDecrypt
            status = fn(
                key_handle, _pointer(source), len(data), ctypes.byref(info),
                None, 0, _pointer(output), len(data), ctypes.byref(written), 0
            )
            _check(status, "BCrypt" + operation.title())
            result = bytes(output[:written.value])
            if operation == "encrypt":
                return result, bytes(keepalive[2])
            return result
        finally:
            _check(_bcrypt.BCryptDestroyKey(key_handle), "BCryptDestroyKey")
    finally:
        _check(_bcrypt.BCryptCloseAlgorithmProvider(algorithm, 0),
               "BCryptCloseAlgorithmProvider")


def aes_gcm_encrypt(key: bytes, nonce: bytes, aad: bytes, plaintext: bytes):
    """Return ciphertext and 16-byte GCM tag. QA-only primitive probe."""
    return _with_key(key, "encrypt", nonce, aad, plaintext)


def aes_gcm_decrypt(key: bytes, nonce: bytes, aad: bytes, ciphertext: bytes, tag: bytes):
    """Authenticate before returning plaintext; any tag/AAD mismatch raises."""
    return _with_key(key, "decrypt", nonce, aad, ciphertext, tag)


def _blob(data: bytes):
    if not data:
        raise ValueError("DPAPI does not accept an empty probe blob")
    storage = _buffer(data)
    return _DataBlob(len(data), _pointer(storage)), storage


def dpapi_protect(secret: bytes, entropy: bytes) -> bytes:
    """Wrap a small key with DPAPI CurrentUser. Entropy must be retained."""
    source, source_storage = _blob(secret)
    extra, extra_storage = _blob(entropy)
    result = _DataBlob()
    if not _crypt32.CryptProtectData(
        ctypes.byref(source), "MeetingSplit QA project key",
        ctypes.byref(extra), None, None, _CRYPTPROTECT_UI_FORBIDDEN,
        ctypes.byref(result)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(result.pbData, result.cbData)
    finally:
        _kernel32.LocalFree(ctypes.cast(result.pbData, ctypes.c_void_p))


def dpapi_unprotect(wrapped: bytes, entropy: bytes) -> bytes:
    """Unwrap a CurrentUser DPAPI blob; profile loss must be handled separately."""
    source, source_storage = _blob(wrapped)
    extra, extra_storage = _blob(entropy)
    result = _DataBlob()
    if not _crypt32.CryptUnprotectData(
        ctypes.byref(source), None, ctypes.byref(extra), None, None,
        _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(result)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(result.pbData, result.cbData)
    finally:
        _kernel32.LocalFree(ctypes.cast(result.pbData, ctypes.c_void_p))
