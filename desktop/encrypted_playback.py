"""Qt Multimedia adapter for seekable encrypted in-memory WAV playback."""
from __future__ import annotations
from dataclasses import dataclass
from PySide6.QtCore import QIODevice

from engine.encrypted_playback import EncryptedWavStream


@dataclass(frozen=True)
class EncryptedPlaybackInfo:
    duration_ms:int


class EncryptedPcmQIODevice(QIODevice):
    def __init__(self,reader,parent=None):
        super().__init__(parent)
        self.stream=EncryptedWavStream(reader)
        self.failure=None
        if not self.open(QIODevice.OpenModeFlag.ReadOnly):
            raise RuntimeError("Cannot open encrypted playback device")

    def size(self):
        return self.stream.size()

    def pos(self):
        return self.stream.tell()

    def isSequential(self):
        return False

    def seek(self,position):
        try:
            self.stream.seek(int(position))
            return True
        except (ValueError,TypeError):
            return False

    def readData(self,maxlen):
        try:
            return self.stream.read(int(maxlen))
        except Exception as exc:
            self.failure=exc
            self.setErrorString("Encrypted audio authentication/read failed")
            return b""

    def writeData(self,data):
        return -1

    def close(self):
        self.stream.close()
        return super().close()
