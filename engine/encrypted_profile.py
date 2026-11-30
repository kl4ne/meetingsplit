"""Separate encrypted local profile vault for private dictionary and queue metadata.

The opaque profile ID is visible in its folder name; user phrases, recording
paths, queue settings, statuses and errors belong only in authenticated objects.
No legacy plaintext migration or automatic fallback is performed.
"""
from __future__ import annotations
from pathlib import Path
import re
import uuid

from .encrypted_objects import _root
from .encrypted_generation import Vault,VaultError

PROFILE_NAMESPACE="MeetingSplitProfile-"
PROFILE_ID=re.compile(r"[0-9a-f]{32}")


class EncryptedProfile:
    def __init__(self,vault,identity):
        self._vault=vault
        self.identity=identity

    @classmethod
    def create_internal(cls,base):
        root=_root(base)
        identity=uuid.uuid4().hex
        vault=Vault.create(root/(PROFILE_NAMESPACE+identity),identity)
        return cls(vault,identity)

    @classmethod
    def open_internal(cls,base,identity):
        if not isinstance(identity,str) or not PROFILE_ID.fullmatch(identity):
            raise VaultError("Invalid encrypted profile identifier")
        root=_root(base)
        folder=root/(PROFILE_NAMESPACE+identity)
        profile=cls(Vault(folder,identity),identity)
        profile.snapshot_versioned()
        return profile

    @classmethod
    def find_or_create_internal(cls,base):
        """Open the only existing profile; never silently pick between identities."""
        root=_root(base)
        matches=[]
        for path in root.iterdir():
            if not path.name.casefold().startswith(PROFILE_NAMESPACE.casefold()):
                continue
            if path.is_symlink() or not path.is_dir() or not path.name.startswith(PROFILE_NAMESPACE):
                raise VaultError("Unsafe encrypted profile namespace entry")
            identity=path.name[len(PROFILE_NAMESPACE):]
            if not PROFILE_ID.fullmatch(identity):
                raise VaultError("Malformed encrypted profile namespace entry")
            matches.append(identity)
        if len(matches)>1:
            raise VaultError("Multiple encrypted profiles exist; select an explicit profile")
        if matches:
            return cls.open_internal(root,matches[0])
        return cls.create_internal(root)

    def snapshot_versioned(self):
        return self._vault.recover_versioned()

    def snapshot(self):
        return self._vault.recover()

    def commit(self,objects,*,expected_generation):
        if not isinstance(expected_generation,str) or not PROFILE_ID.fullmatch(expected_generation):
            raise VaultError("Encrypted profile writes require a generation token")
        return self._vault.publish(objects,expected_generation=expected_generation)
