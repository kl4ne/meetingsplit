"""Reproducibly assemble the one-folder Community-1 Windows QA bundle."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MODULES = (
    "__init__.py", "community1_local_trial.py", "community1_output.py",
    "community1_evaluation.py", "speaker_der.py", "verify_trial.py",
)
FIXED = {
    "model-manifest.json": "970fa6a4a86bcb300ff5a10839ffdd69312898a3118bfc2ca07877f72aff58b4",
    "fixture.wav": "066e031a6c7060808771c2f12d2a7851c1550e81a5e956aa3cdcec1a769e7656",
    "reference.json": "52ec2c24d3ba67c0d82669156244c914f7c740c002060b6792971eca08590a11",
    "speaker-lock.txt": "144934a8ce154b146222928a6a289e3f2d6d8266d96a02ed9ef11ff62af19b87",
}
BUNDLE_FILES = ("Probar_Community1.cmd", "Probar_Community1.ps1",
                "Firewall_QA.ps1", "Restaurar_Red_QA.cmd",
                "Restaurar_Red_QA.ps1", "LEEME.txt", "model-manifest.json")


def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()


def assemble(fixture_dir: Path, runtime_dir: Path, output: Path) -> dict:
    fixture_dir=fixture_dir.resolve(strict=True)
    runtime_dir=runtime_dir.resolve(strict=True)
    output=output.resolve()
    stage=output.parent/"MeetingSplit_Community1_PAQUETE_COMPLETO"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    qa_dir=stage/"qa"
    qa_dir.mkdir()
    for name in MODULES:
        src=ROOT/"qa"/name
        if not src.is_file():
            raise FileNotFoundError(src)
        shutil.copy2(src,qa_dir/name)
    bundle=ROOT/"qa"/"community1_bundle"
    for name in BUNDLE_FILES:
        src=bundle/name
        if not src.is_file():
            raise FileNotFoundError(src)
        shutil.copy2(src,stage/name)
    for name in ("fixture.wav","reference.json"):
        shutil.copy2(fixture_dir/name,stage/name)
    shutil.copy2(runtime_dir/"speaker-lock.txt",stage/"speaker-lock.txt")
    for name,expected in FIXED.items():
        actual=sha(stage/name)
        if actual!=expected:
            raise ValueError(f"SHA256 mismatch for {name}: {actual}")
    # Validate manifest structure and pinned revision.
    manifest=json.loads((stage/"model-manifest.json").read_text(encoding="utf-8"))
    if manifest.get("model")!="pyannote/speaker-diarization-community-1" or manifest.get("revision")!="3533c8cf8e369892e6b79ff1bf80f7b0286a54ee":
        raise ValueError("Unexpected model identity/revision")
    if set(manifest.get("files",{}))!={"config.yaml","embedding/pytorch_model.bin","segmentation/pytorch_model.bin","plda/plda.npz","plda/xvec_transform.npz"}:
        raise ValueError("Unexpected model file set")
    # Compile every included module.
    for path in qa_dir.glob("*.py"):
        compile(path.read_text(encoding="utf-8-sig"),str(path),"exec")
    sums=[]
    for path in sorted(p for p in stage.rglob("*") if p.is_file()):
        sums.append(f"{sha(path)}  {path.relative_to(stage).as_posix()}")
    (stage/"SHA256SUMS.txt").write_text("\n".join(sums)+"\n",encoding="ascii")
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path in sorted(p for p in stage.rglob("*") if p.is_file()):
            archive.write(path,path.relative_to(stage).as_posix())
    with zipfile.ZipFile(output,"r") as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC failure")
        names=set(archive.namelist())
        expected_names={p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}
        if names!=expected_names:
            raise ValueError("ZIP entry mismatch")
        checks={}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            digest,name=line.split("  ",1)
            checks[name]=digest
        if set(checks)!=names-{"SHA256SUMS.txt"}:
            raise ValueError("Checksum manifest mismatch")
        for name,digest in checks.items():
            if hashlib.sha256(archive.read(name)).hexdigest()!=digest:
                raise ValueError("Checksum mismatch: "+name)
    return {"output":str(output),"bytes":output.stat().st_size,
            "sha256":sha(output),"files":len(expected_names),
            "model_revision":manifest["revision"],"release_allowed":False}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--fixture-dir",required=True,type=Path)
    p.add_argument("--runtime-dir",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    args=p.parse_args()
    print(json.dumps(assemble(args.fixture_dir,args.runtime_dir,args.output),indent=2))


if __name__=="__main__":
    main()
