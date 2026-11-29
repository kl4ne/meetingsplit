"""Read-only machine-scope rollback floor for the disabled Windows updater.

The privileged installer/service must provision and advance this value. This
reader never writes it, creates keys, elevates, or falls back to user state.
The deployment must separately verify registry ACLs and privileged writers;
this is not protection against an administrator or a machine snapshot rollback.
"""
import json
import os

from .update_verifier import _unique, _version

KEY = r'SOFTWARE\MeetingSplit\UpdateSecurity'
VALUE = 'RollbackFloor'
MAX_VALUE = 4096
FIELDS = {'schema', 'product', 'platform', 'version', 'sequence'}


def _decode(raw):
    if not isinstance(raw, str) or not 0 < len(raw) <= MAX_VALUE:
        raise ValueError('Invalid machine rollback floor size')
    try:
        data = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, RecursionError) as exc:
        raise ValueError('Invalid machine rollback floor JSON') from exc
    if (not isinstance(data, dict) or set(data) != FIELDS
            or type(data['schema']) is not int or data['schema'] != 1
            or data['product'] != 'MeetingSplit' or data['platform'] != 'windows-x64'):
        raise ValueError('Invalid machine rollback floor identity')
    _version(data['version'])
    if type(data['sequence']) is not int or not 0 <= data['sequence'] <= 2**63-1:
        raise ValueError('Invalid machine rollback floor sequence')
    return {'version': data['version'], 'sequence': data['sequence']}


def _read_registry(reg):
    # The explicit native 64-bit view prevents accidental use of a redirected
    # per-architecture key. All probes request rights without modifying data.
    view = reg.KEY_WOW64_64KEY
    try:
        with reg.OpenKey(reg.HKEY_LOCAL_MACHINE, KEY, 0,
                         reg.KEY_QUERY_VALUE | view) as key:
            raw, kind = reg.QueryValueEx(key, VALUE)
        if kind != reg.REG_SZ:
            raise ValueError('Invalid machine rollback floor registry type')
        # Check each right separately: a combined request could be denied
        # while the caller still has one dangerous individual permission.
        for access in (reg.KEY_SET_VALUE, reg.KEY_CREATE_SUB_KEY,
                       0x00010000, 0x00040000, 0x00080000):
            try:
                with reg.OpenKey(reg.HKEY_LOCAL_MACHINE, KEY, 0, access | view):
                    raise ValueError('Machine rollback floor writable by current process')
            except PermissionError as exc:
                if getattr(exc, 'winerror', None) != 5:
                    raise
        return _decode(raw)
    except OSError as exc:
        raise ValueError('Machine rollback floor unavailable; trusted recovery required') from exc


def read_machine_floor():
    """Fail closed on missing, malformed, inaccessible or writable anchor.

    This reader assumes a separately secured HKLM path and a trusted
    non-elevated process. It is intentionally not called by the disabled UI.
    """
    if os.name != 'nt':
        raise ValueError('Windows machine rollback floor required')
    import winreg
    return _read_registry(winreg)


def prepare_floor_advance(current_raw, manifest_raw, signature, *, trusted_keys, now):
    """Prepare a strictly increasing registry value from a signed manifest.

    No registry write occurs. A future privileged, serialized writer must
    reread the actual machine value under its lock, call this function with
    its own trusted keyring and clock, then commit before acknowledging the
    reservation. Never derive current_raw from replaceable per-user state.
    A valid older snapshot cannot authorize a decrease from the real floor.
    """
    from .update_verifier import verify_manifest
    current = _decode(current_raw)
    verified = verify_manifest(manifest_raw, signature, trusted_keys=trusted_keys,
                               current_version=current['version'],
                               highest_sequence=current['sequence'], now=now)
    result = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                  version=verified.version, sequence=verified.sequence)
    raw = json.dumps(result, sort_keys=True, separators=(',', ':'))
    _decode(raw)
    return raw
