"""Prevent accidental GPL media reintroduction in main's QA packaging."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def test_public_ci_is_tests_only_and_rejects_legacy_packaging_requests():
    workflow = (ROOT/'.github/workflows/windows-build.yml').read_text(encoding='utf-8')
    assert 'branches: [main]' in workflow
    assert 'qa/consolidated-20261021' not in workflow
    guard = workflow.split('Reject legacy public packaging requests before checkout', 1)[1].split('      - uses:', 1)[0]
    assert "github.event_name == 'workflow_dispatch' && (inputs.package_for_qa || inputs.portable_for_qa)" in guard
    assert "run: throw 'Binary packaging is disabled in public CI." in guard
    assert workflow.index('Reject legacy public packaging requests before checkout') < workflow.index('actions/checkout@v4')
    assert workflow.count('default: false') == 2
    assert 'Python engine and integration tests' in workflow
    assert 'Browser UI regression tests' in workflow
    assert 'pip_audit --local' in workflow
    assert workflow.count('uses: actions/upload-artifact@v4') == 1
    assert 'path: python-sbom-audit.json' in workflow
    for forbidden in ('compilar_windows.bat', 'prepare_lgpl_media.ps1', 'windows_installer_smoke.ps1',
                      'dist/', '0.8.6', 'MeetingSplit_Setup', 'choco install innosetup'):
        assert forbidden not in workflow
    gate = json.loads((ROOT/'qa/release_gate.json').read_text(encoding='utf-8'))
    assert gate['release_allowed'] is False


def test_media_source_and_native_audit_are_pinned():
    setup = (ROOT/'scripts/prepare_lgpl_media.ps1').read_text(encoding='utf-8')
    assert 'autobuild-2026-11-24-12-41' in setup
    assert 'dbed3e64d68de76472bf2cd0b0f3250384fb96bac14b635a708e998f6e1d6996' in setup
    assert 'dd2ce779fa0b5f5889a6d9e00fbbbc39f58e247e52d31044272648fe16ff1dbf' in setup
    assert '--no-binary av' in setup
    assert 'delvewheel repair' in setup
    builder = (ROOT/'scripts/compilar_windows.bat').read_text(encoding='utf-8')
    assert '--add-binary "bin\\*.dll;bin"' in builder
    assert 'qa\\audit_package.py dist\\MeetingSplit' in builder
    audit = (ROOT/'qa/audit_package.py').read_text(encoding='utf-8')
    assert 'GPL codecs detected' in audit
    assert "('--enable-gpl','--enable-nonfree','--enable-libx264'" in audit


def test_public_ci_uses_pinned_lgpl_ffmpeg_tools_without_building_or_packaging():
    workflow = (ROOT/'.github/workflows/windows-build.yml').read_text(encoding='utf-8')
    helper = (ROOT/'qa/prepare_lgpl_ffmpeg_tools.ps1').read_text(encoding='utf-8')
    assert 'qa/prepare_lgpl_ffmpeg_tools.ps1' in workflow.replace(chr(92), '/')
    assert 'prepare_lgpl_media.ps1' not in workflow
    assert 'autobuild-2026-11-24-12-41' in helper
    assert 'dbed3e64d68de76472bf2cd0b0f3250384fb96bac14b635a708e998f6e1d6996' in helper
    assert '81544256' in helper
    assert 'Not a packaged application binary' in helper
