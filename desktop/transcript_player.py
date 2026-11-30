"""Source-only native PCM WAV playback prototype, optional Qt Multimedia.

No playback source is set until original hash, format and duration verify.
The player never receives a URL from the web UI.
"""
from pathlib import Path

from PySide6.QtCore import Qt, QThread, QUrl, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFileDialog, QSlider, QComboBox

from engine.control import Cancellation
from engine.playback_source import verify_playback_source, verify_unchanged, segment_position_ms
from desktop.encrypted_playback import EncryptedPcmQIODevice, EncryptedPlaybackInfo


class VerifyWorker(QThread):
    verified=Signal(object)
    failed=Signal(str)
    def __init__(self, folder, path, parent=None):
        super().__init__(parent)
        self.folder,self.path=folder,path
        self.task=Cancellation()

    def run(self):
        try:
            self.verified.emit(verify_playback_source(self.folder,self.path,self.task))
        except Exception as exc:
            self.failed.emit(str(exc))


class TranscriptPlayer(QWidget):
    def __init__(self, folder, tr, parent=None):
        super().__init__(parent)
        self.folder,self.tr=Path(folder),tr
        self.source=None
        self.encrypted_device=None
        self.worker=None
        self.segment=None
        self.ready=False
        self.closing=False
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        self.status=QLabel(tr('Select the original PCM WAV to listen.','Selecciona el WAV PCM original para escuchar.'))
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.player=None
        try:
            from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
            self.player=QMediaPlayer(self)
            self.output=QAudioOutput(self)
            self.player.setAudioOutput(self.output)
        except (ImportError,OSError,RuntimeError):
            self.player=None
            self.status.setText(tr('Playback component unavailable. Text editing remains available.','Componente de reproducción no disponible. La edición sigue disponible.'))
            return
        self.choose=QPushButton(tr('Open original WAV','Abrir WAV original'))
        self.play=QPushButton(tr('Play','Reproducir'))
        self.pause=QPushButton(tr('Pause','Pausar'))
        self.stop=QPushButton(tr('Stop','Detener'))
        self.jump=QPushButton(tr('Go to segment','Ir al segmento'))
        self.speed=QComboBox()
        for rate in (.75,1.,1.25,1.5):
            self.speed.addItem(f'{rate:g}×',rate)
        self.speed.setCurrentIndex(1)
        bar=QHBoxLayout()
        for control in (self.choose,self.play,self.pause,self.stop,self.jump,self.speed):
            bar.addWidget(control)
        layout.addLayout(bar)
        self.slider=QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0,0)
        layout.addWidget(self.slider)
        self.clock=QLabel('00:00:00 / 00:00:00')
        layout.addWidget(self.clock)
        self.choose.clicked.connect(self.choose_source)
        self.play.clicked.connect(self.play_checked)
        self.pause.clicked.connect(self.player.pause)
        self.stop.clicked.connect(self.player.stop)
        self.jump.clicked.connect(self.jump_to_segment)
        self.slider.sliderReleased.connect(lambda:self.seek(self.slider.value()))
        self.speed.currentIndexChanged.connect(lambda:self.player.setPlaybackRate(float(self.speed.currentData())))
        self.player.durationChanged.connect(self.refresh_ready)
        self.player.seekableChanged.connect(self.refresh_ready)
        self.player.mediaStatusChanged.connect(self.refresh_ready)
        self.player.positionChanged.connect(self.position_changed)
        self.player.errorOccurred.connect(self.player_error)
        self.enable_controls()

    def choose_source(self):
        if self.worker is not None or self.closing:
            return
        path,_=QFileDialog.getOpenFileName(self,self.tr('Choose original PCM WAV','Selecciona el WAV PCM original'),str(self.folder.parent),'WAV (*.wav)')
        if not path:
            return
        self.player.stop()
        self.player.setSource(QUrl())
        if self.encrypted_device is not None:
            self.encrypted_device.close()
            self.encrypted_device=None
        self.source=None
        self.ready=False
        self.status.setText(self.tr('Verifying original recording…','Verificando grabación original…'))
        self.choose.setEnabled(False)
        self.enable_controls()
        self.worker=VerifyWorker(self.folder,path,self)
        self.worker.verified.connect(self.load_verified)
        self.worker.failed.connect(self.verification_failed)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def worker_finished(self):
        if self.worker is not None:
            self.worker.deleteLater()
            self.worker=None
        self.choose.setEnabled(True)

    def verification_failed(self,message):
        self.source=None
        self.ready=False
        if self.encrypted_device is not None:
            self.encrypted_device.close()
            self.encrypted_device=None
        self.status.setText(self.tr('Recording rejected: ','Grabación rechazada: ')+message)
        self.enable_controls()

    def load_verified(self,source):
        if self.closing:
            return
        try:
            verify_unchanged(source)
        except (OSError,ValueError) as exc:
            self.verification_failed(str(exc))
            return
        if self.encrypted_device is not None:
            self.encrypted_device.close()
            self.encrypted_device=None
        self.source=source
        self.ready=False
        self.status.setText(self.tr('Opening verified local WAV…','Abriendo WAV local verificado…'))
        self.player.setSource(QUrl.fromLocalFile(str(source.path)))

    def load_encrypted(self,reader):
        """Open the authenticated in-memory PCM device; no plaintext media path."""
        if self.closing or self.player is None:
            return
        self.player.stop()
        self.player.setSource(QUrl())
        if self.encrypted_device is not None:
            self.encrypted_device.close()
        self.source=EncryptedPlaybackInfo(round(reader.samples*1000/16000))
        self.ready=False
        try:
            self.encrypted_device=EncryptedPcmQIODevice(reader,self)
            self.status.setText(self.tr('Opening encrypted audio…','Abriendo audio cifrado…'))
            self.player.setSourceDevice(self.encrypted_device,QUrl('memory:/encrypted-meeting.wav'))
        except Exception as exc:
            self.verification_failed(str(exc))

    def refresh_ready(self,*args):
        duration=self.player.duration()
        if self.source is None:
            self.ready=False
        elif duration>0 and abs(duration-self.source.duration_ms)>50:
            self.ready=False
            self.status.setText(self.tr('Playback duration does not match the recording.','La duración de reproducción no coincide con la grabación.'))
        else:
            self.ready=bool(duration>0 and self.player.isSeekable() and
                self.player.mediaStatus() not in (self.player.MediaStatus.InvalidMedia,self.player.MediaStatus.NoMedia,self.player.MediaStatus.LoadingMedia))
            if self.ready:
                self.status.setText(self.tr('Verified original WAV ready.','WAV original verificado y listo.'))
                self.slider.setRange(0,duration)
        self.enable_controls()

    def enable_controls(self):
        if self.player is None:
            return
        for control in (self.play,self.pause,self.stop,self.slider,self.speed):
            control.setEnabled(self.ready)
        self.jump.setEnabled(self.ready and self.segment is not None)

    def checked(self):
        if not self.ready or self.source is None:
            return False
        if self.encrypted_device is not None:
            if not self.encrypted_device.isOpen() or self.encrypted_device.failure is not None:
                self.verification_failed('Encrypted playback stream is unavailable')
                return False
            return True
        try:
            verify_unchanged(self.source)
        except (OSError,ValueError) as exc:
            self.player.stop()
            self.player.setSource(QUrl())
            self.verification_failed(str(exc))
            return False
        return True

    def play_checked(self):
        if self.checked():
            self.player.play()

    def seek(self,position):
        if self.checked():
            self.player.setPosition(max(0,min(int(position),self.player.duration())))

    def set_segment(self,segment):
        self.segment=segment
        self.enable_controls()

    def jump_to_segment(self):
        if self.checked() and self.segment is not None:
            try:
                self.seek(segment_position_ms(self.segment,self.source.duration_ms))
            except ValueError as exc:
                self.status.setText(str(exc))

    def position_changed(self,position):
        if self.encrypted_device is not None and self.encrypted_device.failure is not None:
            self.player.stop()
            self.verification_failed(str(self.encrypted_device.failure))
            return
        from desktop.transcript_dialog import stamp
        if not self.slider.isSliderDown():
            self.slider.setValue(position)
        self.clock.setText(f'{stamp(position/1000)} / {stamp(self.player.duration()/1000)}')

    def player_error(self,error,message):
        self.ready=False
        self.status.setText(self.tr('Playback error: ','Error de reproducción: ')+message)
        self.enable_controls()

    def shutdown(self):
        """Stop local I/O and never destroy an active verification thread."""
        self.closing=True
        if self.player is not None:
            self.player.stop()
            self.player.setSource(QUrl())
        if self.encrypted_device is not None:
            self.encrypted_device.close()
            self.encrypted_device=None
        if self.worker is not None and self.worker.isRunning():
            self.worker.task.cancel()
            if not self.worker.wait(1500):
                self.status.setText(self.tr('Cancelling verification. Close again when it finishes.','Cancelando verificación. Cierra de nuevo cuando termine.'))
                return False
        return True
