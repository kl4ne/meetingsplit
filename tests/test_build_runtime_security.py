from pathlib import Path
from qa.check_build_runtime import blockers

ROOT=Path(__file__).resolve().parents[1]

def test_old_runtime_is_rejected():
    assert blockers((3,11,9),(3,0,13),(3,45,1),64)
    assert blockers((3,14,10),(3,0,13),(3,50,4),64)
    assert blockers((3,14,10),(3,5,9),(3,45,1),64)
    assert blockers((3,14,10),(3,5,9),(3,50,4),32)
    assert not blockers((3,14,10),(3,5,9),(3,50,4),64)

def test_ci_and_build_require_approved_runtime():
    workflow=(ROOT/'.github/workflows/windows-build.yml').read_text(encoding='utf-8')
    assert workflow.count("python-version: '3.14.10'")==2
    script=(ROOT/'scripts/compilar_windows.bat').read_text(encoding='utf-8')
    assert script.index('qa\\check_build_runtime.py')<script.index('-m PyInstaller')


def test_openssl_actual_runtime_version_string():
    from qa.check_build_runtime import openssl_runtime_version
    assert openssl_runtime_version('OpenSSL 3.5.9 29 Sep 2026')==(3,5,9)
    assert blockers((3,14,10),openssl_runtime_version('OpenSSL 3.0.13 30 Jan 2024'),(3,50,4),64)
    assert blockers((3,14,10),openssl_runtime_version('OpenSSL 3.5.9-dev'),(3,50,4),64)
    assert blockers((3,14,10),openssl_runtime_version('LibreSSL 4.0.0'),(3,50,4),64)


def test_frozen_qa_mode_never_creates_archive_or_installer():
    script=(ROOT/'scripts/compilar_windows.bat').read_text(encoding='utf-8')
    qa=script.index('if /I "%~1"=="--qa-frozen-only" goto qa_frozen_complete')
    archive=script.index('Compress-Archive')
    installer=script.index('set "ISCC=')
    assert qa < archive < installer
    assert ':qa_frozen_complete' in script
    assert 'no se creo ZIP ni instalador' in script
