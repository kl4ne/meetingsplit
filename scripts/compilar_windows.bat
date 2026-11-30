@echo off
setlocal EnableExtensions
cd /d "%~dp0\.."
set "RELEASE=1.0.2"
set "PORTABLE_BASENAME=MeetingSplit-v%RELEASE%-Windows-portable"
if /I "%~1"=="--portable-only" set "PORTABLE_BASENAME=%PORTABLE_BASENAME%-candidate"
rem Only this build process: avoid harvesting unrelated Poppler/ICU DLLs from host PATH.
set "PATH=%CD%\.venv\Scripts;%CD%\bin;%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0"
if /I "%~1"=="--release" (
 .venv\Scripts\python.exe qa\check_release_gate.py
 if errorlevel 1 exit /b 3
)
echo.
echo ========= MeetingSplit %RELEASE% - Windows Build =========
if not exist .venv\Scripts\python.exe (
 echo ERROR: prepara Python 3.14.10 con scripts\instalar.bat antes de compilar.
 exit /b 1
)
.venv\Scripts\python.exe qa\check_build_runtime.py
if errorlevel 1 exit /b 1
if not exist bin\ffmpeg.exe (
 echo ERROR: no se encontro bin\ffmpeg.exe. No se permite un ejecutable incompleto.
 exit /b 1
)
if not exist bin\ffprobe.exe (
 echo ERROR: no se encontro bin\ffprobe.exe. No se permite un ejecutable incompleto.
 exit /b 1
)
.venv\Scripts\python.exe -c "import docx,pypdf,pypdfium2,cryptography"
if errorlevel 1 (
 echo ERROR: instala los lectores independientes de QA con scripts\instalar.bat.
 exit /b 1
)
.venv\Scripts\python.exe -m pytest -q --ignore-glob=tests/test_ui_*.py
if errorlevel 1 (
 echo ERROR: las pruebas de motor no pasaron. Se suspende la compilacion.
 exit /b 1
)
.venv\Scripts\python.exe qa\collect_licenses.py
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir --windowed ^
 --name MeetingSplit --icon "assets\meetingsplit.ico" ^
 --version-file "scripts\windows_version.txt" ^
 --additional-hooks-dir "scripts\hooks" ^
 --add-data "ui;ui" ^
 --add-data "docs;docs" --add-data "LICENSE;." ^
 --add-data "build\legal;legal" ^
 --add-data ".venv\Lib\site-packages\reportlab\fonts\Vera.ttf;reportlab\fonts" ^
 --add-data ".venv\Lib\site-packages\reportlab\fonts\VeraBd.ttf;reportlab\fonts" ^
 --add-data ".venv\Lib\site-packages\reportlab\fonts\bitstream-vera-license.txt;reportlab\fonts" ^
 --hidden-import desktop.component_setup --hidden-import desktop.cuda_probe ^
 --add-binary "bin\ffmpeg.exe;bin" --add-binary "bin\ffprobe.exe;bin" ^
 --add-binary "bin\*.dll;bin" ^
 --collect-all faster_whisper --collect-all ctranslate2 --collect-all PySide6.QtWebEngineWidgets ^
 --hidden-import PySide6.QtWebEngineCore --hidden-import PySide6.QtWebChannel ^
 run.py
if errorlevel 1 (
 echo ERROR: fallo PyInstaller. No se genero instalador.
 exit /b 1
)
if not exist dist\MeetingSplit\MeetingSplit.exe (
 echo ERROR: falta dist\MeetingSplit\MeetingSplit.exe.
 exit /b 1
)
.venv\Scripts\python.exe qa\audit_package.py dist\MeetingSplit
if errorlevel 1 exit /b 1
rem Produce an evidence-only, hash-pinned manifest of the ACTUAL frozen package.
rem Output is kept outside the scanned package to avoid a self-referential hash.
.venv\Scripts\python.exe qa\native_inventory.py dist\MeetingSplit --output build\native-inventory.json
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe qa\native_provenance.py dist\MeetingSplit --bin bin --output build\native-provenance.json
if errorlevel 1 exit /b 1
set "CHECK=%TEMP%\meetingsplit-build-check-%RANDOM%.json"
powershell.exe -NoProfile -NonInteractive -Command "$p=Start-Process -FilePath 'dist\MeetingSplit\MeetingSplit.exe' -ArgumentList @('--self-check',([char]34+$env:CHECK+[char]34)) -PassThru -WindowStyle Hidden; if (-not $p.WaitForExit(60000)) { Stop-Process -Id $p.Id -Force; exit 3 }; exit $p.ExitCode"
set "PROBE_EXIT=%ERRORLEVEL%"
if not exist "%CHECK%" (
 echo ERROR: el ejecutable no genero diagnostico; Qt o el empaquetado podrian estar incompletos.
 exit /b 1
)
type "%CHECK%"
del /q "%CHECK%" >nul 2>&1
if not "%PROBE_EXIT%"=="0" (
 echo ERROR: el ejecutable no paso sus verificaciones obligatorias.
 exit /b 1
)
if /I "%~1"=="--qa-frozen-only" goto qa_frozen_complete
powershell.exe -NoProfile -NonInteractive -Command "Compress-Archive -Path '.\dist\MeetingSplit\*' -DestinationPath '.\dist\%PORTABLE_BASENAME%.zip' -Force"
if errorlevel 1 exit /b 1
if /I "%~1"=="--portable-only" goto portable_complete
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ISCC%" (
 "%ISCC%" "%CD%\scripts\MeetingSplit.iss"
 if errorlevel 1 exit /b 2
) else (
 echo NOTA: Inno Setup no esta instalado. Se creo un ZIP portable, no un Setup.
)
goto portable_complete
:qa_frozen_complete
echo EXITO: ejecutable congelado validado para QA; no se creo ZIP ni instalador.
exit /b 0
:portable_complete
echo.
echo EXITO: compilacion y prueba basica del EXE completadas en este equipo.
echo NOTA: faltan las pruebas con audio real y NVIDIA en tu ASUS.
exit /b 0
