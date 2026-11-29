"""Private, user-managed literal correction suggestions. No automatic substitutions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

NAME='DICCIONARIO_PERSONAL.json'
MAX_RULES=500
MAX_BYTES=512*1024


def validate_rules(rules):
    if not isinstance(rules,list) or len(rules)>MAX_RULES:
        raise ValueError('Invalid dictionary size')
    result=[]
    seen=set()
    for rule in rules:
        if not isinstance(rule,dict) or set(rule)!= {'from','to'}:
            raise ValueError('Invalid dictionary rule')
        before,after=rule['from'],rule['to']
        if any(not isinstance(t,str) or not t.strip() or len(t)>200 or
               t!=t.strip() or any(ord(c)<32 for c in t) for t in (before,after)):
            raise ValueError('Dictionary entries must be nonempty single-line phrases')
        if before==after or before in seen:
            raise ValueError('Duplicate or unchanged dictionary phrase')
        seen.add(before)
        result.append({'from':before,'to':after})
    return result


def load_dictionary(base):
    path=Path(base)/NAME
    if path.is_symlink():
        raise ValueError('Unsafe dictionary path')
    if not path.exists():
        return {'rules':[],'sha256':None}
    if not path.is_file() or path.stat().st_size>MAX_BYTES:
        raise ValueError('Invalid dictionary file')
    raw=path.read_bytes()
    data=json.loads(raw.decode('utf-8'))
    if not isinstance(data,dict) or data.get('schema')!=1:
        raise ValueError('Invalid dictionary schema')
    return {'rules':validate_rules(data.get('rules')),'sha256':hashlib.sha256(raw).hexdigest()}


def save_dictionary(base,rules,expected_hash):
    from desktop.storage import validate_local_folder
    from .job import _job_lock,_write_json
    base=validate_local_folder(Path(base))
    clean=validate_rules(rules)
    # Bound the serialized form before replacing a valid prior dictionary.
    data={'schema':1,'rules':clean}
    if len(json.dumps(data,ensure_ascii=False,indent=2).replace('\n','\r\n').encode('utf-8'))>MAX_BYTES:
        raise ValueError('Dictionary file exceeds size limit')
    with _job_lock(base):
        if load_dictionary(base)['sha256']!=expected_hash:
            raise ValueError('Dictionary changed; reopen it before saving')
        _write_json(base/NAME,data)
        return load_dictionary(base)


def suggestions(text,rules):
    """One suggestion per matching rule; preview all exact case-sensitive matches.

    Unicode word boundaries prevent matching inside unrelated words. No regex
    supplied by the user, no recursive replacement, no automatic execution.
    """
    result=[]
    for rule in validate_rules(rules):
        pattern=r'(?<!\w)'+re.escape(rule['from'])+r'(?!\w)'
        candidate,count=re.subn(pattern,lambda _:rule['to'],text)
        if count and candidate!=text:
            result.append({'from':rule['from'],'to':rule['to'],'count':count,'preview':candidate})
    return result
