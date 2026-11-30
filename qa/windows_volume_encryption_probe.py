"""QA-only read-only BitLocker/Device Encryption status probe.

Uses Microsoft's Win32_EncryptableVolume WMI provider. It never enables,
disables, suspends or changes encryption. Unknown is not treated as protected.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

_ALLOWED_METHODS = {1, 2, 3, 4, 6, 7}
_METHOD_NAMES = {
    0: "none",
    1: "aes-128-diffuser",
    2: "aes-256-diffuser",
    3: "aes-128",
    4: "aes-256",
    5: "hardware-encryption",
    6: "xts-aes-128",
    7: "xts-aes-256",
}
_STATUS_NAMES = {
    0: "fully-decrypted",
    1: "fully-encrypted",
    2: "encryption-in-progress",
    3: "decryption-in-progress",
    4: "encryption-paused",
    5: "decryption-paused",
}


def evaluate_status(payload: dict) -> dict:
    """Classify a WMI response conservatively and preserve raw numeric values."""
    result = dict(payload)
    required = (
        "conversion_return", "conversion_status",
        "protection_return", "protection_status",
        "method_return", "encryption_method",
    )
    if not payload.get("provider_available", False):
        result["status"] = "unknown"
        result.setdefault("reason", "provider-unavailable")
        return result
    if any(not isinstance(payload.get(key), int) for key in required):
        result["status"] = "unknown"
        result.setdefault("reason", "incomplete-wmi-response")
        return result
    if any(payload[key] != 0 for key in (
        "conversion_return", "protection_return", "method_return"
    )):
        result["status"] = "unknown"
        result["reason"] = "wmi-method-failed"
        return result

    method = payload["encryption_method"]
    result["method_name"] = _METHOD_NAMES.get(method, "unknown")
    result["conversion_name"] = _STATUS_NAMES.get(
        payload["conversion_status"], "unknown"
    )
    protected = (
        payload["conversion_status"] == 1
        and payload["protection_status"] == 1
        and method in _ALLOWED_METHODS
    )
    result["status"] = "protected" if protected else "unprotected"
    if method == 5:
        result["reason"] = "hardware-encryption-not-accepted-by-qa-policy"
    elif payload["conversion_status"] != 1:
        result["reason"] = "volume-not-fully-encrypted"
    elif payload["protection_status"] != 1:
        result["reason"] = "key-protection-not-on"
    elif method not in _ALLOWED_METHODS:
        result["reason"] = "unsupported-encryption-method"
    else:
        result["reason"] = "fully-encrypted-and-key-protected"
    return result


def _powershell_script(drive: str) -> str:
    if not re.fullmatch(r"[A-Z]:", drive):
        raise ValueError("Drive must be a normalized Windows drive letter")
    return rf"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$drive = '{drive}'
try {{
  $ns = 'root/CIMv2/Security/MicrosoftVolumeEncryption'
  $volume = Get-CimInstance -Namespace $ns -ClassName Win32_EncryptableVolume -Filter "DriveLetter='$drive'"
  if (-not $volume) {{
    [pscustomobject]@{{ provider_available=$true; volume_found=$false; reason='volume-not-found' }} | ConvertTo-Json -Compress
    exit 0
  }}
  $conversion = Invoke-CimMethod -InputObject $volume -MethodName GetConversionStatus -Arguments @{{ PrecisionFactor=[uint32]0 }}
  $protection = Invoke-CimMethod -InputObject $volume -MethodName GetProtectionStatus
  $method = Invoke-CimMethod -InputObject $volume -MethodName GetEncryptionMethod
  [pscustomobject]@{{
    provider_available=$true
    volume_found=$true
    drive=$drive
    conversion_return=[int]$conversion.ReturnValue
    conversion_status=[int]$conversion.ConversionStatus
    encryption_percentage=[int]$conversion.EncryptionPercentage
    protection_return=[int]$protection.ReturnValue
    protection_status=[int]$protection.ProtectionStatus
    method_return=[int]$method.ReturnValue
    encryption_method=[int]$method.EncryptionMethod
  }} | ConvertTo-Json -Compress
}} catch {{
  $reason = 'provider-error'
  if ($_.Exception.Message -match 'access is denied|unauthorized') {{ $reason = 'access-denied-elevation-may-be-required' }}
  [pscustomobject]@{{ provider_available=$false; volume_found=$false; reason=$reason; error_type=$_.Exception.GetType().FullName }} | ConvertTo-Json -Compress
}}
"""


def probe_volume(path: str) -> dict:
    """Read status for the local volume containing path; never changes it."""
    if os.name != "nt":
        return {"status": "unknown", "reason": "windows-only", "provider_available": False}
    drive = os.path.splitdrive(os.path.abspath(path))[0].upper()
    if not re.fullmatch(r"[A-Z]:", drive):
        return {"status": "unknown", "reason": "path-has-no-local-drive", "provider_available": False}
    try:
        completed = subprocess.run(
            [
                "powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive",
                "-ExecutionPolicy", "Bypass", "-Command", _powershell_script(drive),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=20, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "status": "unknown",
            "reason": "powershell-unavailable-or-timeout",
            "error_type": type(exc).__name__,
            "provider_available": False,
        }
    if completed.returncode != 0:
        return {
            "status": "unknown",
            "reason": "powershell-query-failed",
            "return_code": completed.returncode,
            "provider_available": False,
        }
    try:
        raw = json.loads(completed.stdout.strip())
    except (json.JSONDecodeError, TypeError):
        return {
            "status": "unknown",
            "reason": "invalid-wmi-json",
            "provider_available": False,
        }
    if not raw.get("volume_found", False):
        raw["status"] = "unknown"
        raw.setdefault("reason", "volume-not-found")
        return raw
    return evaluate_status(raw)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(probe_volume(str(args.path)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
