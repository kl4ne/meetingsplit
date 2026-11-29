"""Privileged writer candidate for an already provisioned machine anchor.

No public endpoint, UI wiring, elevation, key creation or initial reset.
A single trusted privileged process must own all writes; this module's lock
serializes threads, not independent processes. The privileged host must
provide its own trusted keys and UTC clock, never caller-supplied trust.
"""
import os
import threading

from .update_machine_anchor import KEY, VALUE, _decode, prepare_floor_advance

_LOCK = threading.Lock()


def _advance_registry(reg, manifest_raw, signature, *, trusted_keys, now):
    """Write, flush and reread before acknowledging a signed advance.

    Missing or corrupt existing state fails closed. A failure after SetValueEx
    is ambiguous: never roll back or reset the anchor; trusted recovery must
    examine the actual value before proceeding.
    """
    access = reg.KEY_QUERY_VALUE | reg.KEY_SET_VALUE | reg.KEY_WOW64_64KEY
    with _LOCK:
        try:
            with reg.OpenKey(reg.HKEY_LOCAL_MACHINE, KEY, 0, access) as key:
                current, kind = reg.QueryValueEx(key, VALUE)
                if kind != reg.REG_SZ:
                    raise ValueError('Invalid machine rollback floor registry type')
                target = prepare_floor_advance(current, manifest_raw, signature,
                                               trusted_keys=trusted_keys, now=now)
                # Recheck before write. This is not an atomic cross-process CAS.
                observed, observed_kind = reg.QueryValueEx(key, VALUE)
                if observed != current or observed_kind != kind:
                    raise ValueError('Machine rollback floor changed; trusted recovery required')
                reg.SetValueEx(key, VALUE, 0, reg.REG_SZ, target)
                reg.FlushKey(key)
                stored, stored_kind = reg.QueryValueEx(key, VALUE)
                if stored_kind != reg.REG_SZ or stored != target:
                    raise ValueError('Machine rollback floor commit not confirmed')
                return _decode(stored)
        except OSError as exc:
            raise ValueError('Machine rollback floor write not confirmed; trusted recovery required') from exc


def advance_machine_floor(manifest_raw, signature, *, trusted_keys, now):
    """Candidate entry for a separately secured, exclusive privileged host."""
    if os.name != 'nt':
        raise ValueError('Windows privileged machine anchor required')
    import ctypes
    import winreg
    if not ctypes.windll.shell32.IsUserAnAdmin():
        raise ValueError('Privileged machine anchor writer required')
    return _advance_registry(winreg, manifest_raw, signature,
                             trusted_keys=trusted_keys, now=now)
