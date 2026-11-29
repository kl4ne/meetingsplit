"""Verify collection of original notices without installing or building anything."""
import hashlib
import json
from pathlib import PurePosixPath

from qa import collect_licenses as collector


def test_collect_html_credits_and_report_missing_notices(tmp_path, monkeypatch):
    source=tmp_path/'wheel'
    source.mkdir()
    credits=b'<html>Original Chromium credits fixture</html>'
    (source/'credits.html').write_bytes(credits)
    (source/'LICENSE.txt').write_bytes(b'Original license fixture')
    (source/'NOTICE.txt').write_bytes(b'x'*100)
    (source/'ordinary.html').write_bytes(b'Not a notice')
    class Dist:
        metadata={'Name':'fixture','License':'fixture'}
        version='1'
        files=[PurePosixPath(p) for p in ('credits.html','LICENSE.txt','NOTICE.txt',
                                         'ordinary.html','missing-notice.txt','../LICENSE')]
        def locate_file(self,entry):
            return source/str(entry)
    root=tmp_path/'repo'
    (root/'docs').mkdir(parents=True)
    (root/'docs'/'THIRD_PARTY_REVIEW.md').write_text('fixture',encoding='utf-8')
    monkeypatch.setattr(collector,'ROOT',root)
    monkeypatch.setattr(collector,'NOTICE_LIMIT',80)
    monkeypatch.setattr(collector.metadata,'distributions',lambda:[Dist()])
    collector.main()
    target=root/'build'/'legal'
    row=json.loads((target/'DEPENDENCY_INVENTORY.json').read_text(encoding='utf-8'))[0]
    assert (target/'fixture'/'credits.html').read_bytes()==credits
    assert not (target/'fixture'/'ordinary.html').exists()
    assert not (target/'fixture'/'NOTICE.txt').exists()
    assert len(row['notices'])==2
    assert len(row['notice_collection_gaps'])==3
    evidence={item['path']:item for item in row['notice_evidence']}
    assert evidence['fixture/credits.html']['sha256']==hashlib.sha256(credits).hexdigest()
    assert evidence['fixture/credits.html']['bytes']==len(credits)
