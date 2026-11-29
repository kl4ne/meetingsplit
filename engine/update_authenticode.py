"""Windows Authenticode inspection only; no execution, signing or trust enrollment."""
from pathlib import Path
import ctypes
import base64
import json
import os
import re
import subprocess

from .update_verifier import verify_installer
from .update_state import _unsafe

# LiteralPath passed through a process-local environment variable, never code.
SCRIPT=r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$modulePath = [System.IO.Path]::Combine($PSHOME,'Modules','Microsoft.PowerShell.Security','Microsoft.PowerShell.Security.psd1')
Import-Module -Name $modulePath -ErrorAction Stop
$s = Microsoft.PowerShell.Security\Get-AuthenticodeSignature -LiteralPath $env:MS_UPDATE_QA_PATH
$hash = $null
if ($null -ne $s.SignerCertificate) {
  $sha = [System.Security.Cryptography.SHA256]::Create()
  try { $hash = ([BitConverter]::ToString($sha.ComputeHash($s.SignerCertificate.RawData))).Replace('-','').ToLowerInvariant() }
  finally { $sha.Dispose() }
}
[ordered]@{status=[string]$s.Status; certificate_sha256=$hash; signature_type=[string]$s.SignatureType} | ConvertTo-Json -Compress
'''


def _inspect(path):
    if os.name!='nt':
        raise RuntimeError('Windows Authenticode required')
    # Use the actual Windows system directory, not an executable found on PATH.
    buffer=ctypes.create_unicode_buffer(32768)
    length=ctypes.windll.kernel32.GetSystemDirectoryW(buffer,len(buffer))
    if not 0<length<len(buffer):
        raise RuntimeError('Windows system directory unavailable')
    powershell=Path(buffer.value)/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    if not powershell.is_file():
        raise RuntimeError('Windows PowerShell unavailable')
    # Do not inherit PowerShell 7 or user module paths into Windows PowerShell 5.1.
    env=dict(os.environ,MS_UPDATE_QA_PATH=str(path),PSModulePath=str(powershell.parent/'Modules'))
    # EncodedCommand preserves the fixed script across Windows CLI quoting.
    command=base64.b64encode(SCRIPT.encode('utf-16-le')).decode('ascii')
    try:
        result=subprocess.run([str(powershell),'-NoLogo','-NoProfile','-NonInteractive','-EncodedCommand',command],
            env=env,capture_output=True,text=True,encoding='utf-8',errors='strict',timeout=30,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),check=True)
        if len(result.stdout)>4096:
            raise ValueError('Invalid signature inspection output')
        return json.loads(result.stdout)
    except (OSError,subprocess.SubprocessError,UnicodeError,ValueError) as exc:
        raise ValueError('Windows Authenticode inspection failed; installer not trusted') from exc


def verify_authenticode(path,update,*,trusted_certificate_hashes,cancel=None):
    """Require signed bytes and exact trusted signer certificate fingerprint.

    PowerShell's platform status is not a complete independent revocation,
    timestamp, certificate rotation or execution policy. Keep launch disabled.
    """
    pins=frozenset(trusted_certificate_hashes)
    if not pins or any(not isinstance(v,str) or not re.fullmatch(r'[0-9a-f]{64}',v) for v in pins):
        raise ValueError('No valid trusted Authenticode signer configured')
    path=Path(path)
    if _unsafe(path) or path.stat().st_nlink!=1 or any(_unsafe(p) for p in path.absolute().parents):
        raise ValueError('Unsafe installer signature path')
    verify_installer(path,update,cancel=cancel)
    if cancel:cancel.check()
    info=_inspect(path.resolve(strict=True))
    if (not isinstance(info,dict) or info.get('status')!='Valid'
            or info.get('signature_type')!='Authenticode'
            or info.get('certificate_sha256') not in pins):
        raise ValueError('Installer Authenticode signature or signer not trusted')
    if cancel:cancel.check()
    verify_installer(path,update,cancel=cancel)
    return True
