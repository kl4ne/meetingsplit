import os

import pytest

from qa.windows_volume_encryption_probe import evaluate_status


def _payload(**overrides):
    value = {
        "provider_available": True,
        "volume_found": True,
        "drive": "C:",
        "conversion_return": 0,
        "conversion_status": 1,
        "encryption_percentage": 100,
        "protection_return": 0,
        "protection_status": 1,
        "method_return": 0,
        "encryption_method": 6,
    }
    value.update(overrides)
    return value


@pytest.mark.parametrize("method", [1, 2, 3, 4, 6, 7])
def test_fully_encrypted_and_protected_aes_methods_are_accepted(method):
    result = evaluate_status(_payload(encryption_method=method))
    assert result["status"] == "protected"


def test_unencrypted_or_partially_encrypted_volume_is_rejected():
    for conversion in [0, 2, 3, 4, 5]:
        assert evaluate_status(_payload(conversion_status=conversion))["status"] == "unprotected"


def test_suspended_key_protection_is_rejected():
    assert evaluate_status(_payload(protection_status=0))["status"] == "unprotected"


def test_hardware_encryption_is_not_accepted_by_qa_policy():
    result = evaluate_status(_payload(encryption_method=5))
    assert result["status"] == "unprotected"
    assert result["reason"] == "hardware-encryption-not-accepted-by-qa-policy"


def test_unknown_or_failed_wmi_never_counts_as_protected():
    assert evaluate_status({"provider_available": False})["status"] == "unknown"
    assert evaluate_status(_payload(method_return=5))["status"] == "unknown"
    assert evaluate_status({"provider_available": True})["status"] == "unknown"


def test_windows_probe_reports_status_without_mutating_volume():
    from qa.windows_volume_encryption_probe import probe_volume
    result = probe_volume(os.environ.get("TEMP", "C:\\"))
    assert result["status"] in {"protected", "unprotected", "unknown"}
    assert "reason" in result or result["status"] == "protected"
