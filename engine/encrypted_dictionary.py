"""Encrypted profile dictionary; no plaintext file and no automatic migration."""
from __future__ import annotations
import hashlib
import json

from .custom_dictionary import validate_rules,suggestions as preview_suggestions

OBJECT="dictionary.json"
MAX_BYTES=512*1024


def _loads(raw):
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:
                raise ValueError("Duplicate encrypted dictionary JSON key")
            result[key]=value
        return result
    data=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    if not isinstance(data,dict) or set(data)!={"schema","rules"} or type(data["schema"])is not int or data["schema"]!=1:
        raise ValueError("Invalid encrypted dictionary schema")
    return {"schema":1,"rules":validate_rules(data["rules"])}


def load_dictionary(profile):
    generation,objects=profile.snapshot_versioned()
    raw=objects.get(OBJECT)
    if raw is None:
        return {"rules":[],"sha256":None,"generation":generation}
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES:
        raise ValueError("Encrypted dictionary exceeds its bound")
    data=_loads(raw)
    return {"rules":data["rules"],"sha256":hashlib.sha256(raw).hexdigest(),
            "generation":generation}


def save_dictionary(profile,rules,*,expected_generation,expected_hash):
    generation,objects=profile.snapshot_versioned()
    if generation!=expected_generation:
        raise ValueError("Stale encrypted profile generation")
    current=objects.get(OBJECT)
    current_hash=hashlib.sha256(current).hexdigest() if current is not None else None
    if current_hash!=expected_hash:
        raise ValueError("Encrypted dictionary changed; reopen before saving")
    clean=validate_rules(rules)
    raw=json.dumps({"schema":1,"rules":clean},sort_keys=True,
        separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    if len(raw)>MAX_BYTES:
        raise ValueError("Encrypted dictionary exceeds its bound")
    updated=dict(objects)
    updated[OBJECT]=raw
    new_generation=profile.commit(updated,expected_generation=generation)
    return {"rules":clean,"sha256":hashlib.sha256(raw).hexdigest(),
            "generation":new_generation}


def suggestions(text,profile):
    return preview_suggestions(text,load_dictionary(profile)["rules"])
