"""Windows current-user DPAPI protection for update state, no key provisioning.

DPAPI detects corruption and protects against other ordinary users. It does not
prevent same-user malicious code or restoration of an older valid encrypted blob.
"""
import ctypes
from ctypes import wintypes
import os

MAX_BLOB=131072
PREFIX=b'MS-UPD-DPAPI-1\0'
ENTROPY=b'MeetingSplit update state schema 1'


class Blob(ctypes.Structure):
    _fields_=[('cbData',wintypes.DWORD),('pbData',ctypes.POINTER(ctypes.c_ubyte))]


def _transform(data,protect):
    if os.name!='nt':
        raise RuntimeError('Windows DPAPI required')
    if not isinstance(data,bytes) or not 0<len(data)<=MAX_BLOB:
        raise ValueError('Invalid DPAPI input size')
    crypto=ctypes.WinDLL('crypt32',use_last_error=True)
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.LocalFree.argtypes=[ctypes.c_void_p]
    kernel.LocalFree.restype=ctypes.c_void_p
    def blob(value):
        array=(ctypes.c_ubyte*len(value)).from_buffer_copy(value)
        return Blob(len(value),ctypes.cast(array,ctypes.POINTER(ctypes.c_ubyte))),array
    incoming,buffer=blob(data)
    entropy,entropy_buffer=blob(ENTROPY)
    output=Blob()
    func=crypto.CryptProtectData if protect else crypto.CryptUnprotectData
    second=wintypes.LPCWSTR if protect else ctypes.c_void_p
    func.argtypes=[ctypes.POINTER(Blob),second,ctypes.POINTER(Blob),ctypes.c_void_p,
                   ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(Blob)]
    func.restype=wintypes.BOOL
    try:
        if not func(ctypes.byref(incoming),None,ctypes.byref(entropy),None,None,1,ctypes.byref(output)):
            raise ValueError('Windows update state protection failed')
        if not 0<output.cbData<=MAX_BLOB or not output.pbData:
            raise ValueError('Invalid DPAPI output')
        return ctypes.string_at(output.pbData,output.cbData)
    finally:
        ctypes.memset(buffer,0,len(buffer))
        if output.pbData:
            ctypes.memset(output.pbData,0,output.cbData)
            kernel.LocalFree(ctypes.cast(output.pbData,ctypes.c_void_p))


def seal(data):
    return PREFIX+_transform(data,True)


def unseal(data):
    if not isinstance(data,bytes) or not data.startswith(PREFIX):
        raise ValueError('Protected update state required; no plaintext fallback')
    return _transform(data[len(PREFIX):],False)
