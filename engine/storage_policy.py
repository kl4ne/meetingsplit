"""Storage admission boundary. Encrypted processing is not yet available.

Do not confuse legacy output with encrypted storage. A requested but unavailable
mode must fail before any recording, queue or output is accessed or created.
"""
from pathlib import Path


class StorageModeError(ValueError):
    pass


LEGACY = "legacy"
ENCRYPTED = "encrypted"


def require_legacy(config):
    if not isinstance(config,dict):
        raise StorageModeError("Invalid storage configuration")
    mode=config.get("storage_mode",LEGACY)
    if mode==ENCRYPTED:
        raise StorageModeError("Encrypted processing is not available yet / El procesamiento cifrado todavía no está disponible.")
    if not isinstance(mode,str) or mode!=LEGACY:
        raise StorageModeError("Invalid storage mode / Modo de almacenamiento inválido")


def require_legacy_location(folder):
    """Reject reserved vault namespace and actual vault markers in ancestors.

    This is a routing guard, not an adversarial filesystem access boundary.
    A missing or damaged encrypted pointer does not make a reserved name legacy.
    """
    path=Path(folder)
    for parent in (path,*path.parents):
        if parent.name.casefold().startswith(("meetingsplitvault-","meetingsplitprofile-",".restore-cipher-",".media-cipher-")):
            raise StorageModeError("Encrypted location cannot be used by legacy processing")
        for name in ("current.vault","manifest.vault"):
            marker=parent/name
            if marker.exists() or marker.is_symlink():
                raise StorageModeError("Encrypted location cannot be used by legacy processing")
    return path
