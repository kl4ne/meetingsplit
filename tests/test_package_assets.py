"""Frozen asset guard checks using synthetic files (no executable generation)."""
from qa import package_assets as assets

def fake_package(tmp_path,monkeypatch):
    fonts=tmp_path/'_internal'/'reportlab'/'fonts';fonts.mkdir(parents=True)
    pins={}
    for name in assets.VERA:
        path=fonts/name;path.write_bytes(name.encode());pins[name]=assets.hash_file(path)
    monkeypatch.setattr(assets,'VERA',pins)
    return fonts

def test_asset_gate_requires_exact_fonts_and_notice(tmp_path,monkeypatch):
    fonts=fake_package(tmp_path,monkeypatch)
    assert assets.blockers(tmp_path)==[]
    (fonts/'Vera.ttf').write_bytes(b'changed')
    (fonts/'bitstream-vera-license.txt').unlink()
    issues=assets.blockers(tmp_path)
    assert len(issues)==2
    assert any('Vera.ttf' in i for i in issues)
    assert any('license.txt' in i for i in issues)

def test_unused_font_blocked_but_license_text_allowed(tmp_path,monkeypatch):
    fonts=fake_package(tmp_path,monkeypatch)
    (fonts/'DarkGarden-copying-gpl.txt').write_text('license notice')
    assert assets.blockers(tmp_path)==[]
    (fonts/'DarkGardenMK.pfb').write_bytes(b'unused font')
    assert any('DarkGarden' in i for i in assets.blockers(tmp_path))

def test_conflicting_media_dlls_are_blocked(tmp_path,monkeypatch):
    fake_package(tmp_path,monkeypatch)
    for name,content in [('one',b'a'),('two',b'a')]:
        p=tmp_path/name;p.mkdir();(p/'avcodec-62.dll').write_bytes(content)
    assert assets.blockers(tmp_path)==[]
    (tmp_path/'two'/'avcodec-62.dll').write_bytes(b'b')
    assert assets.blockers(tmp_path)==['Different native media binaries share basename: avcodec-62.dll']
