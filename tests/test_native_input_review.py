"""Input evidence and preflight checks are not release clearance."""
from pathlib import Path
import json
import pytest
from qa.native_input_review import inventory
from qa.native_inventory import hash_file
from qa import native_input_review as review

ROOT=Path(__file__).resolve().parents[1]

class Dist:
    def __init__(self,root,name,version,files):
        self.root=root
        self.metadata={'Name':name,'License':'Example'}
        self.version=version
        self.files=list(map(Path,files))
    def locate_file(self,entry):return self.root/entry

def fixture_dist(tmp_path,name,files):
    root=tmp_path/name
    root.mkdir()
    for entry,data in files.items():
        path=root/entry
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    return Dist(root,name,'1',files)

def test_conflicting_media_basename_and_gpu_inputs(tmp_path,monkeypatch):
    monkeypatch.setattr(review,'pe_version',lambda path:None)
    a=fixture_dist(tmp_path,'Qt',{'Qt/avcodec-62.dll':b'one','Qt/avutil-60.dll':b'same','Qt/LICENSE.txt':b'notice'})
    b=fixture_dist(tmp_path,'av',{'av.libs/avcodec-62.dll':b'two','av.libs/avutil-60.dll':b'same'})
    c=fixture_dist(tmp_path,'ctranslate2',{'ctranslate2/cudnn64_9.dll':b'gpu'})
    result=inventory([a,b,c])
    assert len(result['native'])==5
    assert [r['basename'] for r in result['media_basename_conflicts']]==['avcodec-62.dll']
    assert len(result['gpu_vendor_inputs'])==1
    assert not result['release_allowed'] and not result['security_review_complete']
    assert str(tmp_path) not in json.dumps(result)

def test_reportlab_fonts_and_notice_hashes(tmp_path):
    a=fixture_dist(tmp_path,'reportlab',{'reportlab/fonts/Vera.ttf':b'a',
        'reportlab/fonts/VeraBd.ttf':b'b','reportlab/fonts/bitstream-vera-license.txt':b'notice'})
    result=inventory([a])
    assert len(result['pdf_fonts'])==2
    assert len(result['distributions'][0]['notices'])==1
    assert result['distributions'][0]['notices'][0]['sha256']==hash_file(a.root/'reportlab/fonts/bitstream-vera-license.txt')
    assert not result['license_review_complete']

def test_build_has_current_qa_readers_and_browser_exclusion():
    build=(ROOT/'scripts/compilar_windows.bat').read_text(encoding='utf-8')
    install=(ROOT/'scripts/instalar.bat').read_text(encoding='utf-8')
    assert '--ignore-glob=tests/test_ui_*.py' in build
    assert 'import docx,pypdf,pypdfium2' in build
    for requirement in ('python-docx==1.2.0','pypdf==7.2.0','pypdfium2==5.15.2'):
        assert requirement in install
    assert build.index('import docx,pypdf,pypdfium2')<build.index('-m PyInstaller')
    assert 'qt_multimedia' in (ROOT/'desktop/self_check.py').read_text(encoding='utf-8')
    assert 'pdf_writer' in (ROOT/'desktop/self_check.py').read_text(encoding='utf-8')
