"""Synthetic MSIX storage parity check using the unchanged 1.0.2 storage module."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import sys

from desktop.storage import (
    UnsafeStorage, classify_storage, validate_local_folder,
    _native_windows_bus_type, _windows_bus_type, _windows_drive_type,
)


def identity():
    fn=ctypes.windll.kernel32.GetCurrentPackageFullName
    fn.argtypes=[ctypes.POINTER(wintypes.UINT),wintypes.LPWSTR]
    fn.restype=wintypes.LONG
    size=wintypes.UINT()
    rc=fn(ctypes.byref(size),None)
    if rc==15700:
        return None
    if rc!=122 or not size.value:
        raise RuntimeError('Package identity query failed')
    name=ctypes.create_unicode_buffer(size.value)
    if fn(ctypes.byref(size),name)!=0:
        raise RuntimeError('Package identity query failed')
    return name.value


def report(root, mode):
    root=Path(root).resolve(strict=True)
    if not root.name.startswith('msix-runtime-') or not (root/'qa-sentinel.txt').is_file():
        raise ValueError('Expected disposable synthetic root')
    package=identity()
    if mode=='baseline' and package is not None:
        raise ValueError('Baseline must be unpackaged')
    if mode=='seed' and (not package or not package.startswith('MeetingSplit.Feasibility.QA_')):
        raise ValueError('Expected synthetic package identity')
    letter=root.drive[0].upper()
    drive_type=_windows_drive_type(letter)
    native_bus=_native_windows_bus_type(letter)
    effective_bus=_windows_bus_type(letter)
    system_drive=root.drive.upper()==os.environ.get('SystemDrive','C:').upper()
    expected=classify_storage(drive_type,effective_bus,is_system_drive=system_drive)[0]
    try:
        actual=validate_local_folder(root)==root
    except UnsafeStorage:
        actual=False
    if actual!=expected:
        raise RuntimeError('Local folder classification differs from storage policy')
    cloud=root/'OneDrive'
    cloud.mkdir(exist_ok=True)
    try:
        validate_local_folder(cloud)
    except UnsafeStorage as exc:
        if 'nube' not in str(exc):
            raise RuntimeError('Cloud guard did not run before disk guard')
    else:
        raise RuntimeError('Synthetic cloud folder unexpectedly accepted')
    if any(classify_storage(3,bus)[0] for bus in ('USB','Unknown','Virtual','SD','iSCSI','')):
        raise RuntimeError('Blocked bus accepted')
    if classify_storage(4,'NVMe')[0] or not classify_storage(3,'NVMe')[0]:
        raise RuntimeError('Storage policy regression')
    data={'identity':package,'drive_type':drive_type,'native_bus':native_bus,
          'effective_bus':effective_bus,'system_drive':system_drive,
          'local_folder_allowed':actual,'cloud_blocked':True,'policy_checks':True}
    output=root/('baseline.json' if mode=='baseline' else 'packaged.json')
    with output.open('x',encoding='utf-8') as stream:
        json.dump(data,stream,indent=2)
    return 0


if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('baseline','seed'):
        raise SystemExit(2)
    raise SystemExit(report(sys.argv[2],sys.argv[1]))
