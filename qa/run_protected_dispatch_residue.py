"""Synthetic real CPU inference through the protected dispatcher, cancel/resume and residue QA."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

from huggingface_hub import snapshot_download
from qa.run_encrypted_faster_whisper_inference import (
    MODEL_ID, MODEL_REVISION, MODEL_BIN_SHA256, generate_synthetic_wav, sha256_file, write_report,
)
from qa.run_engine_encrypted_transcription import recording
from engine.control import Cancellation, JobCancelled
from engine.protected_dispatch import dispatch_protected_queue
from engine.encrypted_profile import EncryptedProfile
from engine.encrypted_batch import list_queues, load_queue
from engine.encrypted_meeting import EncryptedMeeting
from engine.encrypted_objects import NAMESPACE

SOURCE_NAME = "PRIVATE-SYNTHETIC-DISPATCH-RECORDING.wav"


def scan(root, temp, cache):
    count = 0
    needles = [SOURCE_NAME.encode(), SOURCE_NAME.encode("utf-16le"), b"Please review the audio pipeline"]
    for path in root.rglob("*"):
        if path.is_relative_to(cache) or path == cache:
            continue
        if not path.is_file():
            continue
        raw = path.read_bytes()
        if path.name in ("writer.lock", ".job.lock") and raw in (b"", b"0"):
            continue
        if not raw.startswith(b"MSVLT002") or any(n.lower() in raw.lower() for n in needles):
            raise RuntimeError("Non-ciphertext or sentinel residue in protected data root")
        count += 1
    leftovers = [p for p in temp.rglob("*") if p.is_file()]
    if leftovers:
        raise RuntimeError("Residual file in dedicated process temporary directory")
    return count


def run(args):
    started = time.monotonic()
    # Keep external source, model cache, private storage and monitored TEMP distinct.
    with tempfile.TemporaryDirectory(prefix="ms-dispatch-qa-") as directory:
        workspace = Path(directory)
        root, inputs, transient = (workspace / x for x in ("data", "input", "temp"))
        for path in (root, inputs, transient):
            path.mkdir()
        cache = root / "Modelos"
        cache.mkdir()
        model = Path(snapshot_download(repo_id=MODEL_ID,revision=MODEL_REVISION,cache_dir=str(cache),
            allow_patterns=["config.json","model.bin","tokenizer.json","vocabulary.txt"]))
        if sha256_file(model/"model.bin") != MODEL_BIN_SHA256:
            raise RuntimeError("Pinned model hash mismatch")
        # The real child resolves the ordinary Tiny name via this isolated cache.
        # Establish its local main reference to the previously verified revision.
        refs = model.parent.parent / "refs"
        refs.mkdir(exist_ok=True)
        (refs/"main").write_text(MODEL_REVISION,encoding="ascii")
        wav,_,_,_=generate_synthetic_wav(args.tts_script.resolve())
        source = inputs / SOURCE_NAME
        source.write_bytes(recording(wav))
        original = sha256_file(source)
        overrides={"TEMP":str(transient),"TMP":str(transient),"HF_HUB_OFFLINE":"1",
                   "HF_HUB_DISABLE_TELEMETRY":"1"}
        previous={name:os.environ.get(name) for name in overrides}
        os.environ.update(overrides)
        old_temp = tempfile.tempdir
        tempfile.tempdir = str(transient)
        try:
            settings={"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True,
                      "model_identity":MODEL_BIN_SHA256}
            cancel = Cancellation()
            events = []
            def first_progress(message, percent):
                events.append(message)
                if message == "Encrypted window 1/2 committed":
                    cancel.cancel()
            try:
                dispatch_protected_queue(root,{"operation":"create","recordings":[str(source)],
                    "settings":settings},qa_enabled=True,cancel=cancel,progress=first_progress)
            except JobCancelled:
                pass
            else:
                raise RuntimeError("Expected cancellation after first committed window")
            profile = EncryptedProfile.find_or_create_internal(root)
            queues = list_queues(profile)
            if len(queues)!=1 or queues[0]["cancelled"]!=1:
                raise RuntimeError("Cancelled queue receipt missing")
            queue_id=queues[0]["queue_id"]
            entry=load_queue(profile,queue_id)["entries"][0]
            meeting=EncryptedMeeting.open_internal(root,entry["project_id"])
            _,manifest,first=meeting.read()
            if manifest["status"]!="cancelled" or len(first)!=1 or not first[0]["rows"]:
                raise RuntimeError("Cancellation did not preserve exactly one checkpoint")
            cancelled_count=scan(root,transient,cache)
            held = inputs / "synthetic-source-held.wav"
            source.rename(held)
            resumed_events=[]
            result=dispatch_protected_queue(root,{"operation":"resume","profile_id":profile.identity,
                "queue_id":queue_id},qa_enabled=True,progress=lambda message,_:resumed_events.append(message))
            if result["status"]!="complete" or result["complete"]!=1:
                raise RuntimeError("Protected dispatcher did not resume to completion")
            _,manifest,final=meeting.read()
            if manifest["status"]!="complete" or len(final)!=2 or final[0]!=first[0]:
                raise RuntimeError("Encrypted checkpoint prefix changed")
            committed=[m for m in resumed_events if m.startswith("Encrypted window ")]
            if committed!=["Encrypted window 2/2 committed"]:
                raise RuntimeError("Resume repeated or omitted a window")
            transcript=" ".join(r["text"] for e in final for r in e["rows"]).lower()
            if "meeting" not in transcript or "audio" not in transcript:
                raise RuntimeError("Expected synthetic speech not recognized")
            final_count=scan(root,transient,cache)
            if sha256_file(held)!=original or sha256_file(model/"model.bin")!=MODEL_BIN_SHA256:
                raise RuntimeError("Source or pinned model changed")
            return {"ok":True,"synthetic_only":True,"device":"CPU","dispatcher":"source",
                "cancelled_after_window":1,"resumed_windows":[2],"checkpoint_preserved":True,
                "original_source_unchanged":True,"resumed_without_original_path":True,
                "ciphertext_files_after_cancel":cancelled_count,"ciphertext_files_after_resume":final_count,
                "dedicated_temp_residual_files":0,"model_sha256":MODEL_BIN_SHA256,
                "release_gate_changed":False,"seconds":round(time.monotonic()-started,3)}
        finally:
            tempfile.tempdir=old_temp
            for name,value in previous.items():
                if value is None:
                    os.environ.pop(name,None)
                else:
                    os.environ[name]=value


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tts-script",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    try:
        result=run(args)
        write_report(args.report,result)
        print(json.dumps(result))
        return 0
    except Exception as exc:
        write_report(args.report,{"ok":False,"synthetic_only":True,
            "error":f"{type(exc).__name__}: {str(exc)[:300]}","release_gate_changed":False})
        raise


if __name__=="__main__":
    raise SystemExit(main())
