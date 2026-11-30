"""Explicit protected QA dispatch using the existing encrypted queue worker.

No automatic fallback to legacy output, AI, caller-selected binaries, or
plaintext result folder. The trusted native caller supplies the QA gate.
"""
from __future__ import annotations

from pathlib import Path
import re

from .audio import bundled_exe
from .control import Cancellation
from .encrypted_batch import QUEUE_ID, MAX_RECORDINGS, _settings, create_queue, load_queue, run_queue
from .encrypted_objects import _root
from .encrypted_profile import EncryptedProfile
from .storage_policy import StorageModeError, require_legacy_location


def validate_request(request, *, qa_enabled=False):
    if qa_enabled is not True:
        raise StorageModeError("Protected processing QA is disabled")
    if not isinstance(request, dict):
        raise ValueError("Invalid protected processing request")
    operation = request.get("operation")
    if operation == "create" and set(request) == {"operation","recordings","settings"}:
        settings = _settings(request["settings"])
        recordings = request["recordings"]
        if (not isinstance(recordings,list) or not 1 <= len(recordings) <= MAX_RECORDINGS
                or any(not isinstance(p,str) or not p or "\x00" in p for p in recordings)):
            raise ValueError("Invalid protected recordings")
        return {"operation":operation,"recordings":list(recordings),"settings":settings}
    if operation == "resume" and set(request) == {"operation","profile_id","queue_id"}:
        if any(not isinstance(request[k],str) or not QUEUE_ID.fullmatch(request[k])
               for k in ("profile_id","queue_id")):
            raise ValueError("Invalid protected queue identifier")
        return dict(request)
    raise ValueError("Unsupported protected processing request")


def dispatch_protected_queue(base, request, *, qa_enabled=False, cancel=None,
                             progress=lambda *_:None):
    """Return only opaque IDs, status and counts; never a legacy output path."""
    request = validate_request(request, qa_enabled=qa_enabled)
    task = cancel or Cancellation()
    task.check()
    root = _root(base)
    cache = root / "Modelos"
    require_legacy_location(cache)
    if cache.is_symlink() or (cache.exists() and _root(cache) != cache):
        raise StorageModeError("Unsafe protected model cache")
    ffmpeg = bundled_exe("ffmpeg")
    if request["operation"] == "create":
        profile = EncryptedProfile.find_or_create_internal(root)
        queue_id = create_queue(profile,request["recordings"],request["settings"],
            expected_generation=profile.snapshot_versioned()[0],cancel=task)["queue_id"]
    else:
        profile = EncryptedProfile.open_internal(root,request["profile_id"])
        queue_id = request["queue_id"]
        load_queue(profile,queue_id)
    task.check()
    progress("Protected queue admitted",0)
    def safe_status(message):
        if isinstance(message,str) and (message in (
                "Encrypted inference worker ready: NVIDIA GPU","Encrypted inference worker ready: CPU")
                or re.fullmatch(r"Encrypted window [1-9][0-9]*/[1-9][0-9]* committed",message)):
            progress(message,0)
    summaries = run_queue(profile,queue_id,root,ffmpeg,cache,cancel=task,
        progress=lambda message:progress(message,0),on_status=safe_status)
    matches = [item for item in summaries if item["queue_id"] == queue_id]
    if len(matches) != 1:
        raise RuntimeError("Protected queue result unavailable")
    summary = matches[0]
    result = {key:summary[key] for key in ("queue_id","status","total","complete","failed","cancelled","queued")}
    result["profile_id"] = profile.identity
    progress("Protected queue finished",100)
    return result
