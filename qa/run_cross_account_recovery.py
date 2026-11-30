"""Two disposable Windows runners; synthetic data and public QA key only."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from qa.encrypted_atomic_publication import Vault
from qa.portable_recovery_envelope import seal, restore_new, unseal
from qa.windows_cng_storage_probe import dpapi_protect, dpapi_unprotect

PROJECT = "a"*32
# Public deterministic fixture; NEVER use this key for real backups.
KEY = hashlib.sha256(b"MeetingSplit public synthetic cross-runner QA key v1").digest()
PROBE = b"MeetingSplit synthetic DPAPI cross-account probe"
ENTROPY = b"MeetingSplit|cross-account-qa"
OBJECTS = {"checkpoint.json": b'{"synthetic":true,"transcript":"meeting recovery test"}',
           "audio.bin": bytes(range(256))*512, "empty.bin": b""}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identity():
    command = "[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value"
    value = subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],
                                    timeout=20).decode("ascii").strip()
    if not value.startswith("S-1-"):
        raise RuntimeError("Cannot establish Windows account SID")
    return sha(value.encode("ascii"))


def export(directory):
    directory.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="ms-recovery-source-") as temp:
        vault=Vault.create(Path(temp)/"vault",PROJECT)
        vault.publish(OBJECTS)
        backup=seal(vault.recover(),PROJECT,KEY)
        probe=dpapi_protect(PROBE,ENTROPY)
        if dpapi_unprotect(probe,ENTROPY)!=PROBE:
            raise RuntimeError("Source DPAPI self-check failed")
        (directory/"backup.msrec").write_bytes(backup)
        (directory/"source.dpapi").write_bytes(probe)
        receipt={"source_sid_sha256":identity(),"backup_sha256":sha(backup),
                 "probe_sha256":sha(probe),
                 "objects":{name:sha(data) for name,data in OBJECTS.items()}}
        (directory/"receipt.json").write_text(json.dumps(receipt),encoding="utf-8")
        print(json.dumps({"ok":True,"synthetic_only":True,"source_dpapi_verified":True}))


def restore(directory):
    receipt=json.loads((directory/"receipt.json").read_text(encoding="utf-8"))
    if identity()==receipt["source_sid_sha256"]:
        raise RuntimeError("Runner did not establish a distinct Windows SID")
    backup=(directory/"backup.msrec").read_bytes()
    probe=(directory/"source.dpapi").read_bytes()
    if sha(backup)!=receipt["backup_sha256"] or sha(probe)!=receipt["probe_sha256"]:
        raise RuntimeError("Transferred fixture changed")
    try:
        dpapi_unprotect(probe,ENTROPY)
    except OSError:
        pass
    else:
        raise RuntimeError("Source DPAPI blob unexpectedly decryptable")
    with tempfile.TemporaryDirectory(prefix="ms-recovery-target-") as temp:
        root=Path(temp)
        dest=root/"restored"
        damaged=bytearray(backup)
        damaged[-1]^=1
        for key,data in [(KEY,bytes(damaged)),(b"x"*32,backup)]:
            try:
                restore_new(Vault,dest,PROJECT,key,data)
            except ValueError:
                pass
            else:
                raise RuntimeError("Invalid recovery unexpectedly succeeded")
            if dest.exists():
                raise RuntimeError("Invalid recovery created destination")
        vault=restore_new(Vault,dest,PROJECT,KEY,backup)
        recovered=Vault(dest,PROJECT).recover()
        if recovered!=OBJECTS or {name:sha(data) for name,data in recovered.items()}!=receipt["objects"]:
            raise RuntimeError("Restored data mismatch")
        if unseal(backup,PROJECT,KEY)!=recovered:
            raise RuntimeError("Backup and local vault differ")
        if any(not p.read_bytes().startswith(b"MSVLT002") for p in dest.iterdir() if p.name!="writer.lock"):
            raise RuntimeError("Unexpected restored file format")
        print(json.dumps({"ok":True,"synthetic_only":True,"distinct_windows_sid":True,
             "source_dpapi_rejected":True,"portable_restore_verified":True,
             "new_local_dpapi_verified":True,"wrong_key_and_corruption_rejected":True,
             "objects_verified":len(recovered),"release_gate_changed":False}))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=["export","restore"])
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    (export if args.mode=="export" else restore)(args.directory)
