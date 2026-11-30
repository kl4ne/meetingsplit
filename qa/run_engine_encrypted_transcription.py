"""Real Faster-Whisper via internal engine IPC and encrypted resume."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path
import tempfile
import time
import wave

from huggingface_hub import snapshot_download
from qa.run_encrypted_faster_whisper_inference import (
    MODEL_ID,MODEL_REVISION,MODEL_BIN_SHA256,sha256_file,
    generate_synthetic_wav,write_report,
)
from engine.encrypted_transcription import create_internal,run_internal,SimulatedInterruption
from engine.encrypted_meeting import EncryptedMeeting
from engine.encrypted_inference import EncryptedInferenceWorker


def recording(tts):
    with wave.open(io.BytesIO(tts),"rb") as inp:
        channels,width,rate=inp.getnchannels(),inp.getsampwidth(),inp.getframerate()
        speech=inp.readframes(inp.getnframes())
    if width!=2 or len(speech)>12*rate*channels*width:
        raise ValueError("Unexpected synthetic TTS")
    pcm=bytearray(65*rate*channels*width)
    for second in (3,32,50):
        start=second*rate*channels*width
        pcm[start:start+len(speech)]=speech
    output=io.BytesIO()
    with wave.open(output,"wb") as out:
        out.setnchannels(channels);out.setsampwidth(width);out.setframerate(rate);out.writeframes(pcm)
    return output.getvalue()


def run(args):
    started=time.monotonic()
    worker_factory=EncryptedInferenceWorker
    if args.worker_executable is not None:
        executable=args.worker_executable.resolve(strict=True)
        class FrozenWorker(EncryptedInferenceWorker):
            def __init__(self,model_cache,cancel):
                super().__init__(model_cache,cancel,executable=executable)
        worker_factory=FrozenWorker
    args.model_dir.mkdir(parents=True,exist_ok=True)
    snapshot_download(repo_id=MODEL_ID,revision=MODEL_REVISION,local_dir=str(args.model_dir),
        allow_patterns=["config.json","model.bin","tokenizer.json","vocabulary.txt"])
    if sha256_file(args.model_dir/"model.bin")!=MODEL_BIN_SHA256:
        raise RuntimeError("Pinned model hash mismatch")
    wav,_,_,_=generate_synthetic_wav(args.tts_script.resolve())
    with tempfile.TemporaryDirectory(prefix="ms-engine-encrypted-") as temp:
        root=Path(temp)
        source=root/"synthetic-original.wav"
        source.write_bytes(recording(wav))
        original_hash=hashlib.sha256(source.read_bytes()).hexdigest()
        ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
        identity=create_internal(root,source,ffmpeg,model="tiny",language="en",
            cpu_only=True,model_identity=MODEL_BIN_SHA256)
        try:
            run_internal(root,identity,args.model_dir,model="tiny",language="en",
                cpu_only=True,model_identity=MODEL_BIN_SHA256,model_path=args.model_dir,
                interrupt_after=1,worker_factory=worker_factory)
        except SimulatedInterruption:
            pass
        else:
            raise RuntimeError("Expected controlled interruption")
        first=EncryptedMeeting.open_internal(root,identity).read()[2]
        if len(first)!=1 or not first[0]["rows"]:
            raise RuntimeError("First encrypted checkpoint missing")
        rows=run_internal(root,identity,args.model_dir,model="tiny",language="en",
            cpu_only=True,model_identity=MODEL_BIN_SHA256,model_path=args.model_dir,worker_factory=worker_factory)
        final=EncryptedMeeting.open_internal(root,identity).read()[2]
        if len(final)!=2 or final[0]!=first[0]:
            raise RuntimeError("Checkpoint prefix changed")
        if run_internal(root,identity,args.model_dir,model="tiny",language="en",
            cpu_only=True,model_identity=MODEL_BIN_SHA256,model_path=args.model_dir,worker_factory=worker_factory)!=rows:
            raise RuntimeError("Final encrypted recovery differs")
        transcript=" ".join(row["text"] for row in rows)
        if "meeting" not in transcript.lower() or "audio" not in transcript.lower():
            raise RuntimeError("Expected synthetic speech not recognized")
        folder=root/("MeetingSplitVault-"+identity)
        for path in folder.rglob("*"):
            if path.is_file():
                raw=path.read_bytes()
                if raw!=b"0" and not raw.startswith(b"MSVLT002"):
                    raise RuntimeError("Non-ciphertext project file found")
        if hashlib.sha256(source.read_bytes()).hexdigest()!=original_hash:
            raise RuntimeError("Original synthetic source modified")
        return {"ok":True,"synthetic_only":True,"windows":2,"initial_inference":[1],
            "resume_inference":[2],"first_checkpoint_preserved":True,
            "repeat_recovery_identical":True,"rows":rows,"transcript":transcript,
            "model_sha256":MODEL_BIN_SHA256,"source_unchanged":True,
            "project_workspace_ciphertext_only":True,"release_gate_changed":False,
            "seconds":round(time.monotonic()-started,3)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tts-script",type=Path,required=True)
    parser.add_argument("--model-dir",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--worker-executable",type=Path)
    args=parser.parse_args()
    try:
        result=run(args)
        write_report(args.report,result)
        print(json.dumps(result,ensure_ascii=False))
        return 0
    except Exception as exc:
        result={"ok":False,"synthetic_only":True,
            "error":f"{type(exc).__name__}: {str(exc)[:500]}",
            "release_gate_changed":False}
        write_report(args.report,result)
        print(json.dumps(result,ensure_ascii=False))
        raise


if __name__=="__main__":
    raise SystemExit(main())
