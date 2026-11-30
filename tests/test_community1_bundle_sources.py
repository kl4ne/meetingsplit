from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_single_click_bundle_is_complete():
    root = ROOT / "qa" / "community1_bundle"
    required = (
        "Probar_Community1.cmd", "Probar_Community1.ps1", "Firewall_QA.ps1",
        "Restaurar_Red_QA.cmd", "Restaurar_Red_QA.ps1", "LEEME.txt",
        "model-manifest.json",
    )
    for name in required:
        assert (root / name).is_file(), name


def test_python_launcher_runs_unprivileged_and_has_single_uac_helper():
    text = (ROOT / "qa/community1_bundle/Probar_Community1.ps1").read_text(encoding="utf-8")
    assert "Start-Process -FilePath $pythonExe" in text
    python_launch = text.split("Start-Process -FilePath $pythonExe", 1)[1].splitlines()[0]
    assert "-Verb RunAs" not in python_launch
    assert "-Verb RunAs" in text


def test_firewall_cleanup_preserves_record_if_rule_removal_fails():
    text = (ROOT / "qa/community1_bundle/Firewall_QA.ps1").read_text(encoding="utf-8")
    assert "if (!$cleanupError -and (Test-Path -LiteralPath $record))" in text
    assert "El registro se conserva para Restaurar_Red_QA.cmd." in text
