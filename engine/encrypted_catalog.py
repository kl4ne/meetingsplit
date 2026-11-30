"""Internal read-only catalog; no plaintext path or UI activation."""
from .encrypted_objects import NAMESPACE,IDENTITY,_root
from .encrypted_meeting import EncryptedMeeting


def list_encrypted_internal(base):
    root=_root(base)
    result=[]
    skipped=0
    for folder in root.iterdir():
        if not folder.name.startswith(NAMESPACE):
            continue
        identity=folder.name[len(NAMESPACE):]
        try:
            if not IDENTITY.fullmatch(identity):
                raise ValueError("Invalid project ID")
            meeting=EncryptedMeeting.open_internal(root,identity)
            _,m,completed=meeting.read()
            result.append({"project_id":identity,"source_name":m["source_name"],
                "created":m["created"],"status":m["status"],
                "duration_seconds":m["duration_seconds"],
                "completed_parts":len(completed),"part_count":m["part_count"],
                "transcript_ready":m["status"]=="complete"})
        except (OSError,ValueError,TypeError,UnicodeError):
            skipped+=1
    result.sort(key=lambda item:(item["created"],item["project_id"]),reverse=True)
    return {"meetings":result,"skipped":skipped}
