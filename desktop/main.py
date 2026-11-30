"""Native Windows desktop window with an offline, cinematic HTML UI."""
from __future__ import annotations
import json
import os
from pathlib import Path
import sys
from desktop.web_rendering import configure_web_rendering, harden_page_settings

configure_web_rendering()

from PySide6.QtCore import QEvent, QObject, QThread, QTimer, Qt, QUrl, QSettings, Signal, Slot
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox, QDialog, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QDialogButtonBox, QPushButton
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEngineUrlRequestInterceptor, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from desktop.version import VERSION
from engine.job import can_retry_minutes, retry_minutes, run_job
from engine.control import Cancellation, JobCancelled
from engine.storage_policy import require_legacy
from desktop.storage import configure_data_root, validate_local_folder, UnsafeStorage

ROOT=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))

class BlockNetwork(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        # Visual interface has NO permission to request remote resources.
        if info.requestUrl().scheme().lower() in ('https','http','ws','wss','ftp'):
            info.block(True)

class JobWorker(QObject):
    progress=Signal(str,int)
    transcriptionDeviceChanged=Signal(str)
    documentsExported=Signal(str)
    batchComplete=Signal(str)
    protectedComplete=Signal(str)
    complete=Signal(str)
    error=Signal(str)
    finished=Signal()
    cancelled=Signal(str)
    def __init__(self, configuration, control:Cancellation, *, protected_qa=False):
        super().__init__();self.configuration=configuration;self.control=control
        self.protected_qa=protected_qa
    @Slot()
    def run(self):
        try:
            progress=lambda message,pct:self.progress.emit(message,pct)
            if 'protected_processing' in self.configuration:
                from engine.protected_dispatch import dispatch_protected_queue
                if set(self.configuration)!={'protected_processing','base'}:
                    raise ValueError('Invalid protected worker request')
                result=dispatch_protected_queue(self.configuration['base'],
                    self.configuration['protected_processing'],qa_enabled=self.protected_qa,
                    cancel=self.control,progress=progress)
                self.protectedComplete.emit(json.dumps(result,ensure_ascii=True))
                return
            if batch:=self.configuration.get('batch_processing'):
                from engine.batch_processing import create_batch,run_batch
                base=batch['base']
                queue=batch.get('queue')
                if queue is None:
                    progress('Preparando cola de grabaciones',0)
                    queue=create_batch(base,batch['recordings'],batch['settings'],self.control)
                result=run_batch(queue,base,progress,self.control,
                                 on_transcription_device=self.transcriptionDeviceChanged.emit)
                self.batchComplete.emit(json.dumps({'total':len(result['entries']),
                    'complete':sum(e['status']=='complete' and not e.get('error') for e in result['entries']),
                    'status':result['status']},ensure_ascii=False))
                return
            elif export:=self.configuration.get('document_export'):
                from engine.document_export import export_documents
                saved=export_documents(**export,progress=progress,cancel=self.control)
                self.documentsExported.emit(str(saved))
                output=Path(export['folder'])
            elif revision:=self.configuration.get('manual_revision'):
                from engine.transcript_editor import save_manual_revision
                saved=save_manual_revision(**revision,progress=progress,cancel=self.control)
                self.progress.emit('Revisión manual guardada: '+saved.name,100)
                output=Path(revision['folder'])
            elif review:=self.configuration.get('review_listening'):
                from engine.audio_review import create_reviewed_copy
                output=create_reviewed_copy(**review,progress=progress,cancel=self.control)
                # The completed meeting remains the result context, not the derived folder.
                self.progress.emit('Copia de escucha lista: '+output.name,100)
                output=Path(review['folder'])
            elif folder:=self.configuration.get('retry_minutes_folder'):
                output=retry_minutes(folder,self.configuration['output'],progress,self.control)
            else:
                output=run_job(self.configuration,progress,self.control,
                               on_transcription_device=self.transcriptionDeviceChanged.emit)
            self.complete.emit(str(output))
        except JobCancelled as exc:
            self.cancelled.emit('Protected processing cancelled' if 'protected_processing' in self.configuration else str(exc))
        except Exception as exc:
            self.error.emit('Protected processing failed; review encrypted queue' if 'protected_processing' in self.configuration else str(exc))
        finally:
            self.finished.emit()

class DesktopBridge(QObject):
    fileSelected=Signal(str)
    folderSelected=Signal(str)
    progress=Signal(str,int)
    transcriptionDeviceChanged=Signal(str)
    completed=Signal(str)
    batchStarted=Signal()
    batchFinished=Signal(str)
    protectedFinished=Signal(str)
    failed=Signal(str)
    cancelled=Signal(str)
    def __init__(self, parent=None):
        super().__init__(parent)
        self._thread=None;self._worker=None;self._control=None;self._last_folder=None
        self._source=''
        self._settings=QSettings('MeetingSplit','MeetingSplit')
        self._output=str(self._settings.value('storage/data_root','') or '')
        if self._output:
            try: validate_local_folder(Path(self._output))
            except (OSError,UnsafeStorage): self._output=''


    @Slot(result=str)
    def getUILanguage(self):
        language=str(self._settings.value('ui/language','en') or 'en')
        return language if language in ('en','es') else 'en'

    @Slot(str)
    def setUILanguage(self, language):
        if language in ('en','es'):
            self._settings.setValue('ui/language', language)
            self._settings.sync()

    @Slot()
    def openPayPalSupport(self):
        """Open the public owner-supplied PayPal link in the SYSTEM browser.

        Invoked solely from the support link click; the audio UI stays offline.
        """
        url=QUrl('https://www.paypal.com/ncp/payment/XPUK3HVHJW8KE')
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(None,
                self._tr('Cannot open PayPal','No se pudo abrir PayPal'),
                self._tr('Could not open your browser. Please try again.',
                         'No se pudo abrir el navegador. Inténtalo nuevamente.'))

    def _tr(self, english, spanish):
        return english if self.getUILanguage()=='en' else spanish

    @Slot()
    def pickFile(self):
        file,_=QFileDialog.getOpenFileName(None,self._tr('Select a recording','Selecciona tu grabación'),'',
            self._tr('Audio recordings','Grabaciones')+' (*.mp3 *.m4a *.wav *.aac *.flac *.ogg *.mp4 *.opus *.wma);;'+self._tr('All files','Todos los archivos')+' (*)')
        if file:
            self._source=file
            self.fileSelected.emit(file)

    @Slot()
    def pickOutput(self):
        # LocalAppData is normally outside OneDrive-synced Desktop/Documents.
        safe_start=Path(os.environ.get('LOCALAPPDATA') or str(Path.home()))
        start=self._output if self._output else str(safe_start if safe_start.is_dir() else Path.home())
        folder=QFileDialog.getExistingDirectory(None,
            self._tr('Choose a LOCAL folder for MeetingSplit data (no USB)','Elige una carpeta LOCAL para los datos de MeetingSplit (no USB)'),start)
        if not folder:
            if not self._output:
                self.failed.emit(self._tr('You must choose a local folder before processing.','Debes seleccionar una carpeta local para guardar datos antes de procesar.'))
            return
        try:
            root=configure_data_root(Path(folder))
        except (OSError,UnsafeStorage) as exc:
            QMessageBox.warning(None,self._tr('Drive not allowed','Unidad no permitida'),str(exc))
            self.failed.emit(str(exc));return
        self._output=str(root)
        self._settings.setValue('storage/data_root',self._output)
        self._settings.sync()
        self.folderSelected.emit(self._output)

    @Slot()
    def ensureOutput(self):
        if self._output:return
        QMessageBox.information(None,
            self._tr('MeetingSplit first-time setup','Configuración inicial de MeetingSplit'),
            self._tr(
               'Choose where to store your data, models, and results.\n\n'
               'If your PC has internal C: and D: drives, you can choose either. '
               'If it only has C:, select a folder on C:.\n\n'
               'Removable USB drives such as J: and cloud-synced folders '
               'will not be used for results.\n\n'
               'Your choice will be remembered and can be changed in Settings.',
               'Escoge dónde guardar los datos, modelos y resultados.\n\n'
               'En un equipo con C: y D:, puedes escoger cualquiera de las dos unidades internas. '
               'En un equipo con solo C:, selecciona una carpeta de C:.\n\n'
               'Las unidades USB extraíbles, como J:, y las carpetas sincronizadas con la nube '
               'no se usarán para almacenar los resultados.\n\n'
               'Esta elección se recordará y podrás cambiarla desde la aplicación.'))
        self.pickOutput()

    @Slot(result=str)
    def getDefaultOutput(self):
        return self._output

    @Slot()
    def openUpdates(self):
        if self._thread and self._thread.isRunning():
            return
        from desktop.update_dialog import UpdateDialog
        UpdateDialog(self._tr).exec()

    @Slot()
    def configureComponents(self):
        if self._thread and self._thread.isRunning(): return
        from desktop.component_setup import ComponentDialog
        dialog=ComponentDialog(self._output,self.getUILanguage())
        dialog.exec()
        if dialog.root:
            self._output=dialog.root
            self._settings.setValue('storage/data_root',self._output)
            self._settings.sync();self.folderSelected.emit(self._output)

    @Slot(str)
    def startJob(self, payload):
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'));return
        try:
            conf=json.loads(payload)
            require_legacy(conf)
            conf['isolated_inference']=True
            conf['file']=self._source
            conf['output']=self._output
            conf['model_cache']=str(Path(self._output)/'Modelos')
            if not self._output:raise ValueError(self._tr('Choose a local folder for your data first.','Primero escoge una carpeta local para los datos.'))
            validate_local_folder(Path(self._output))
            if conf.pop('resume_requested',False):
                folder=QFileDialog.getExistingDirectory(None,self._tr('Choose interrupted MeetingSplit job','Escoge trabajo interrumpido de MeetingSplit'),self._output)
                if not folder:
                    self.cancelled.emit(self._tr('Resume cancelled','Reanudación cancelada'));return
                if can_retry_minutes(folder,self._output):
                    self._start_worker({'retry_minutes_folder':folder,'output':self._output})
                    return
                if not self._source:
                    raise ValueError(self._tr('Choose the original recording to resume audio processing.',
                                              'Selecciona la grabación original para reanudar el audio.'))
                conf['resume_folder']=folder
            else:
                conf.pop('resume_folder',None)
                if not self._source:
                    raise ValueError(self._tr('Choose a recording first.','Primero selecciona una grabación.'))
        except Exception as exc:
            self.failed.emit(str(exc));return
        self._start_worker(conf)

    def _begin_batch(self,configuration):
        self._source=''
        self.fileSelected.emit('')
        self.batchStarted.emit()
        self._start_worker({'batch_processing':configuration})

    @Slot(str)
    def startBatch(self,payload):
        if self._thread and self._thread.isRunning():
            return
        try:
            from engine.batch_processing import OPTIONS,MAX_RECORDINGS
            if not self._output:
                raise ValueError(self._tr('Choose a local data folder first.','Escoge primero una carpeta de datos local.'))
            base=validate_local_folder(Path(self._output))
            settings=json.loads(payload)
            require_legacy(settings)
            if not isinstance(settings,dict) or set(settings)-OPTIONS:
                raise ValueError('Invalid batch settings')
            settings['isolated_inference']=True
            files,_=QFileDialog.getOpenFileNames(None,self._tr('Select recordings for batch','Selecciona grabaciones para la cola'),'',
                self._tr('Audio recordings','Grabaciones')+' (*.mp3 *.m4a *.wav *.aac *.flac *.ogg *.mp4 *.opus *.wma)')
            if not files:return
            if len(files)>MAX_RECORDINGS:
                raise ValueError(self._tr('Select at most 100 recordings.','Selecciona un máximo de 100 grabaciones.'))
            if QMessageBox.question(None,self._tr('Start batch','Iniciar cola'),
                self._tr('Process selected recordings sequentially using current settings? Local AI minutes are disabled for batch jobs.',
                         '¿Procesar las grabaciones seleccionadas en secuencia con los ajustes actuales? Las minutas con IA local están desactivadas para las colas.'),
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:
                return
            self._begin_batch({'base':str(base),'recordings':files,'settings':settings})
        except Exception as exc:
            self.failed.emit(str(exc))

    @Slot()
    def openBatchQueues(self):
        if self._thread and self._thread.isRunning():
            return
        try:
            from desktop.batch_dialog import BatchDialog
            from engine.batch_processing import inspect_batch,open_batch_result
            if not self._output:
                raise ValueError(self._tr('Choose a local data folder first.','Escoge primero una carpeta de datos local.'))
            base=validate_local_folder(Path(self._output))
            dialog=BatchDialog(base,self._tr)
            result=dialog.exec()
            if result==dialog.RESUME:
                queue,_=inspect_batch(base,dialog.selected_name)
                self._begin_batch({'base':str(base),'queue':str(queue)})
            elif result==dialog.OPEN_RESULT:
                folder=open_batch_result(base,dialog.selected_name,dialog.selected_index)
                self._source=''
                self.fileSelected.emit('')
                self._completed(str(folder))
        except Exception as exc:
            self.failed.emit(str(exc))

    @Slot()
    def openMeetingHistory(self):
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            from desktop.history_dialog import MeetingHistoryDialog
            from engine.meeting_history import completed_meeting
            if not self._output:
                raise ValueError(self._tr('Select a local data folder first.','Selecciona primero una carpeta de datos local.'))
            base=validate_local_folder(Path(self._output))
            dialog=MeetingHistoryDialog(base,self._tr)
            if dialog.exec()!=QDialog.DialogCode.Accepted:
                return
            folder=completed_meeting(base,dialog.selected_name())
            self._source=''
            self.fileSelected.emit('')
            self._completed(str(folder))
        except Exception as exc:
            self.failed.emit(str(exc))

    @Slot(result=bool)
    def getEncryptedStorageQAEnabled(self):
        value=self._settings.value('experimental/encrypted_storage_qa',False)
        return value is True or str(value).strip().lower() in ('1','true','yes','on')

    def _begin_protected_qa(self, request):
        if not self.getEncryptedStorageQAEnabled():
            self.failed.emit(self._tr('Encrypted storage preview is disabled.','La vista previa del almacenamiento cifrado está desactivada.'))
            return
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            from engine.protected_dispatch import validate_request
            if not self._output:
                raise ValueError('Missing local data root')
            validated=validate_request(request,qa_enabled=True)
            root=validate_local_folder(Path(self._output))
            self._start_worker({'protected_processing':validated,'base':str(root)})
        except Exception:
            self.failed.emit(self._tr('Protected processing request rejected.','Solicitud de procesamiento cifrado rechazada.'))

    @Slot(str)
    def startEncryptedJobQA(self,payload):
        # Hidden QA entry point. Only settings can cross the UI payload; the
        # selected recording and configured root remain native-owned.
        if not self.getEncryptedStorageQAEnabled():
            self._begin_protected_qa(None)
            return
        try:
            settings=json.loads(payload)
        except (TypeError,ValueError):
            self.failed.emit(self._tr('Protected processing request rejected.','Solicitud de procesamiento cifrado rechazada.'))
            return
        self._begin_protected_qa({'operation':'create','recordings':[self._source],'settings':settings})

    @Slot(str,str)
    def resumeEncryptedQueueQA(self,profile_id,queue_id):
        self._begin_protected_qa({'operation':'resume','profile_id':profile_id,'queue_id':queue_id})

    @Slot()
    def openEncryptedMeetingHistory(self):
        # QA-only surface; protected processing remains unavailable to normal users.
        if not self.getEncryptedStorageQAEnabled():
            self.failed.emit(self._tr('Encrypted storage preview is disabled.','La vista previa del almacenamiento cifrado está desactivada.'))
            return
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            if not self._output:
                raise ValueError(self._tr('Choose a local data folder first.','Escoge primero una carpeta de datos local.'))
            base=validate_local_folder(Path(self._output))
            from desktop.encrypted_transcript_dialog import EncryptedMeetingHistoryDialog,EncryptedTranscriptDialog
            history=EncryptedMeetingHistoryDialog(base,self._tr)
            if history.exec()!=QDialog.DialogCode.Accepted:
                return
            EncryptedTranscriptDialog(base,history.selected_project_id,self._tr).exec()
        except Exception as exc:
            QMessageBox.warning(None,self._tr('Encrypted project unavailable','Proyecto cifrado no disponible'),str(exc))

    @Slot()
    def editTranscript(self):
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            from engine.job import _project_folder
            from engine.transcript_editor import load_editor_snapshot, list_revisions, load_revision_snapshot
            from desktop.transcript_dialog import TranscriptDialog
            if not self._last_folder or not self._output:
                raise ValueError(self._tr('No completed meeting selected.','No hay una reunión completada seleccionada.'))
            base=validate_local_folder(Path(self._output))
            folder=_project_folder(self._last_folder,base)
            original=load_editor_snapshot(folder)
            dialog=TranscriptDialog(folder,original,list_revisions(folder),self._tr)
            result=dialog.exec()
            if result==dialog.EXPORT_DOCUMENTS:
                self._start_worker({'document_export':{'folder':str(folder),'base':str(base),
                    **dialog.document_options,'expected_transcript_hash':original['source_transcript_sha256'],
                    'revision':dialog.snapshot.get('revision'),
                    'expected_revision_hash':dialog.snapshot.get('revision_receipt_sha256')}})
                return
            if result!=QDialog.DialogCode.Accepted:
                self.cancelled.emit(self._tr('Transcript editing cancelled','Edición de transcripción cancelada'))
                return
            self._start_worker({'manual_revision':{'folder':str(folder),'base':str(base),
                'edits':dialog.edits(),'expected_transcript_hash':original['source_transcript_sha256'],
                'parent_revision':dialog.snapshot.get('revision'),
                'expected_revision_hash':dialog.snapshot.get('revision_receipt_sha256')}})
        except Exception as exc:
            self.failed.emit(str(exc))

    @Slot()
    def createReviewedListening(self):
        """Native confirmation: no interval is selected automatically."""
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            from engine.audio_review import review_plan, selected_ranges
            from engine.job import _project_folder
            if not self._last_folder or not self._output:
                raise ValueError(self._tr('No completed meeting selected.','No hay una reunión completada seleccionada.'))
            base=validate_local_folder(Path(self._output))
            folder=_project_folder(self._last_folder,base)
            plan=review_plan(folder)
            if not plan['intervals']:
                raise ValueError(self._tr('No eligible silence intervals.','No hay intervalos de silencio elegibles.'))
            source,_=QFileDialog.getOpenFileName(None,self._tr('Select original PCM WAV','Selecciona el WAV PCM original'),
                         str(Path(self._source).parent) if self._source else self._output,'WAV (*.wav)')
            if not source:
                self.cancelled.emit(self._tr('Listening copy cancelled','Copia de escucha cancelada'))
                return
            dialog=QDialog()
            dialog.setWindowTitle(self._tr('Review silences','Revisar silencios'))
            layout=QVBoxLayout(dialog)
            note=QLabel(self._tr('Listen to the original before selecting intervals. Quiet speech may be detected as silence. Only checked intervals are shortened in a separate copy; original and ZIP stay unchanged.',
                'Escucha el original antes de seleccionar intervalos. La voz baja puede detectarse como silencio. Solo se acortan los intervalos marcados en una copia independiente; el original y el ZIP no cambian.'))
            note.setWordWrap(True);layout.addWidget(note)
            listen=QPushButton(self._tr('Open original in audio player','Abrir original en reproductor'))
            listen.clicked.connect(lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(source)))
            layout.addWidget(listen)
            choices=QListWidget();layout.addWidget(choices)
            def stamp(value):
                minutes,seconds=divmod(value,60)
                return f'{int(minutes):02d}:{seconds:06.3f}'
            for start,end in plan['intervals']:
                item=QListWidgetItem(f'{stamp(start)} – {stamp(end)}  ({end-start-.5:.2f} s)')
                item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Unchecked)
                choices.addItem(item)
            buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
            buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons);dialog.resize(650,500)
            if dialog.exec()!=QDialog.DialogCode.Accepted:
                self.cancelled.emit(self._tr('Listening copy cancelled','Copia de escucha cancelada'));return
            indices=[i for i in range(choices.count()) if choices.item(i).checkState()==Qt.CheckState.Checked]
            if not indices:
                self.cancelled.emit(self._tr('No intervals selected','No se seleccionaron intervalos'));return
            selected_ranges(plan,indices)
            self._start_worker({'review_listening':{'folder':str(folder),'base':str(base),'source':source,
                'indices':indices,'expected_plan_hash':plan['plan_sha256']}})
        except Exception as exc:
            self.failed.emit(str(exc))

    @Slot()
    def retryLocalMinutes(self):
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        if self._last_folder:
            self._start_worker({'retry_minutes_folder':self._last_folder,'output':self._output})

    @Slot(result=str)
    def getTranscriptionDevice(self):
        if self._last_folder:
            path = Path(self._last_folder) / 'manifest.json'
            try:
                if not path.is_symlink():
                    device = json.loads(path.read_text(encoding='utf-8')).get('device')
                    if device in ('CPU', 'NVIDIA GPU'):
                        return device
            except (OSError, ValueError, AttributeError):
                pass
        return ''

    @Slot(result=str)
    def getSummaryStatus(self):
        if self._last_folder:
            path=Path(self._last_folder)/'manifest.json'
            try:
                if not path.is_symlink():
                    state=json.loads(path.read_text(encoding='utf-8')).get('summary_status')
                    if state in ('failed','needs_review','excluded','complete'):
                        return state
            except (OSError,ValueError):
                pass
        return ''

    def _start_worker(self,conf):
        self._control=Cancellation()
        self._thread=QThread(self)
        self._worker=JobWorker(conf,self._control,protected_qa=(
            'protected_processing' in conf and self.getEncryptedStorageQAEnabled()))
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self.progress.emit)
        self._worker.transcriptionDeviceChanged.connect(self.transcriptionDeviceChanged.emit)
        self._worker.documentsExported.connect(self._documents_exported)
        self._worker.batchComplete.connect(self.batchFinished.emit)
        self._worker.protectedComplete.connect(self.protectedFinished.emit)
        self._worker.complete.connect(self._completed)
        self._worker.cancelled.connect(self.cancelled.emit)
        self._worker.error.connect(self.failed.emit)
        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._thread.deleteLater)
        self._thread.finished.connect(self._cleanup)
        self._thread.start()

    @Slot(str)
    def _documents_exported(self,path):
        box=QMessageBox()
        box.setWindowTitle(self._tr('Documents exported','Documentos exportados'))
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(self._tr('The new documents are saved in:','Los documentos nuevos se guardaron en:'))
        box.setInformativeText(path)
        open_button=box.addButton(self._tr('Open folder','Abrir carpeta'),QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Ok)
        box.exec()
        if box.clickedButton()==open_button:
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    @Slot(str)
    def _completed(self, path):
        self._last_folder=path
        self.completed.emit(path)

    @Slot()
    def _cleanup(self):
        self._thread=None
        self._worker=None
        self._control=None

    @Slot()
    def cancelJob(self):
        if self._control and self._thread and self._thread.isRunning():
            self._control.cancel()
            self.progress.emit(self._tr('Cancelling; completed parts will be kept...','Cancelando; se conservarán las partes completadas...'),0)

    @Slot(result=str)
    def getResultIndex(self):
        """Return only known generated files from the completed job folder."""
        if not self._last_folder:
            return '[]'
        root=Path(self._last_folder)
        if not root.is_dir():
            return '[]'
        exact={'TRANSCRIPCION_COMPLETA.txt':'Transcripción completa',
               'TRANSCRIPCION_SIN_MARCAS.txt':self._tr('Plain-text transcript','Transcripción sin marcas de tiempo'),
               'MINUTA_NO_GENERADA.txt':self._tr('Local minutes failed — diagnostic','Minuta no generada — diagnóstico'),
               'TRANSCRIPCION_SUBTITULOS.srt':'Subtítulos SRT',
               'TRANSCRIPCION_MARCAS_TIEMPO.json':'Transcripción con marcas (JSON)',
               'RESUMEN_Y_MINUTA_LOCAL.md':'Resumen y minuta local',
               'MINUTA_EVIDENCIAS.json':self._tr('Minutes evidence (JSON)','Evidencias de minuta (JSON)'),
               'RESULTADOS_COMPLETOS.zip':'Paquete ZIP',
               'INSTRUCCIONES_CHATGPT_GEMINI.txt':'Instrucciones para IA'}
        try:
            manifest_path=root/'manifest.json'
            if not manifest_path.is_symlink():
                from engine.audio_options import recorded_copies
                copies=recorded_copies(json.loads(manifest_path.read_text(encoding='utf-8')))
                for name,label in {'AUDIO_MEJORADO.wav':'Copia de audio mejorado (WAV)',
                                   'PLAN_REVISION_SILENCIOS.json':'Plan de revisión de silencios (JSON)'}.items():
                    if name in copies: exact[name]=label
        except (OSError,ValueError,KeyError,TypeError):
            pass
        files=[]
        for name,title in exact.items():
            path=root/name
            if path.is_file() and not path.is_symlink():
                files.append({'name':name,'label':title,'bytes':path.stat().st_size})
        return json.dumps(files,ensure_ascii=False)

    @Slot(str)
    def openOutputFile(self, name):
        """Open a generated, explicitly allowlisted result; prevent traversal."""
        if not self._last_folder or not isinstance(name,str):
            return
        names={'TRANSCRIPCION_COMPLETA.txt','TRANSCRIPCION_SIN_MARCAS.txt','TRANSCRIPCION_SUBTITULOS.srt',
               'TRANSCRIPCION_MARCAS_TIEMPO.json',
               'MINUTA_NO_GENERADA.txt','MINUTA_EVIDENCIAS.json',
               'RESUMEN_Y_MINUTA_LOCAL.md','RESULTADOS_COMPLETOS.zip',
               'INSTRUCCIONES_CHATGPT_GEMINI.txt'}
        root=Path(self._last_folder).resolve()
        if name in ('AUDIO_MEJORADO.wav','PLAN_REVISION_SILENCIOS.json'):
            try:
                from engine.audio_options import recorded_copies
                manifest_path=root/'manifest.json'
                if manifest_path.is_symlink() or name not in recorded_copies(json.loads(manifest_path.read_text(encoding='utf-8'))):
                    return
            except (OSError,ValueError,KeyError,TypeError):
                return
            if (root/name).is_symlink():
                return
        elif name not in names:
            return
        file=(root/name).resolve()
        if file.parent==root and file.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(file)))

    @Slot(result=str)
    def getSpeakerSidecarIndex(self):
        """Return only verified anonymous speaker analyses for the selected meeting."""
        if not self._last_folder or not self._output:
            return '[]'
        try:
            from engine.job import _project_folder
            from engine.speaker_sidecar import list_speaker_sidecars, load_speaker_sidecar
            base=validate_local_folder(Path(self._output))
            folder=_project_folder(self._last_folder,base)
            result=[]
            for name in list_speaker_sidecars(folder):
                try:
                    loaded=load_speaker_sidecar(folder,name)
                    result.append({'id':name,'model':loaded['sidecar']['model'],
                                   'model_revision':loaded['sidecar']['model_revision']})
                except (OSError,ValueError,KeyError,TypeError):
                    continue
            return json.dumps(result,ensure_ascii=False)
        except (OSError,ValueError,UnsafeStorage,KeyError,TypeError):
            return '[]'

    @Slot()
    def openSpeakerAnalysis(self):
        """Open the newest valid speaker sidecar in a read-only native dialog."""
        if self._thread and self._thread.isRunning():
            self.failed.emit(self._tr('A meeting is already processing.','Hay una reunión procesándose.'))
            return
        try:
            from engine.job import _project_folder
            from engine.transcript_editor import load_editor_snapshot
            from engine.speaker_sidecar import list_speaker_sidecars, load_speaker_sidecar
            from desktop.speaker_dialog import SpeakerAnalysisDialog
            if not self._last_folder or not self._output:
                raise ValueError(self._tr('No completed meeting selected.','No hay una reunión completada seleccionada.'))
            base=validate_local_folder(Path(self._output))
            folder=_project_folder(self._last_folder,base)
            snapshot=load_editor_snapshot(folder)
            analyses=[]
            for name in list_speaker_sidecars(folder):
                try:
                    loaded=load_speaker_sidecar(folder,name)
                    analyses.append({'id':name,'model':loaded['sidecar']['model'],
                                     'model_revision':loaded['sidecar']['model_revision'],
                                     'sidecar_sha256':loaded['sidecar_sha256'],
                                     'sidecar':loaded['sidecar']})
                except (OSError,ValueError,KeyError,TypeError):
                    continue
            if not analyses:
                raise ValueError(self._tr('No valid speaker analysis is available for this transcript.',
                                          'No hay un análisis de hablantes válido para esta transcripción.'))
            SpeakerAnalysisDialog(snapshot,analyses,self._tr).exec()
        except Exception as exc:
            QMessageBox.warning(None,self._tr('Speaker analysis unavailable','Análisis de hablantes no disponible'),str(exc))

    @Slot()
    def openResult(self):
        if self._last_folder and Path(self._last_folder).is_dir():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_folder))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f'MeetingSplit | Private Audio Studio | v{VERSION}')
        self.resize(1366,880)
        self.setMinimumSize(920,670)
        self.web=QWebEngineView(self)
        self.setCentralWidget(self.web)
        harden_page_settings(self.page().settings())
        self.page().setBackgroundColor(QColor("#f3f1ec"))
        self._interceptor=BlockNetwork(self)
        self.page().profile().setUrlRequestInterceptor(self._interceptor)
        self.bridge=DesktopBridge(self)
        self.channel=QWebChannel(self.page())
        self.channel.registerObject('desktop',self.bridge)
        self.page().setWebChannel(self.channel)
        self.web.loadFinished.connect(self._page_loaded)
        self.web.load(QUrl.fromLocalFile(str(ROOT/'ui'/'index.html')))

    def page(self):
        return self.web.page()

    def _page_loaded(self, ok):
        if ok and sys.platform=='win32':
            # Refresh the embedded surface once after navigation. Resizing the
            # viewport invalidates the Chromium frame even before mouse input.
            self.setContentsMargins(0,0,1,0)
            QTimer.singleShot(50,self._restore_viewport)
        self._refresh_frame()

    def _restore_viewport(self):
        self.setContentsMargins(0,0,0,0)
        self._refresh_frame()

    def _refresh_frame(self):
        self.web.update()
        delegate=self.web.focusProxy()
        if delegate is not None:
            delegate.update()

    def changeEvent(self,event):
        super().changeEvent(event)
        if event.type()==QEvent.Type.WindowStateChange:
            QTimer.singleShot(0,self._refresh_frame)

    def closeEvent(self, event):
        thread=self.bridge._thread
        if thread and thread.isRunning():
            QMessageBox.warning(self,
                'Meeting in progress' if self.bridge.getUILanguage()=='en' else 'Grabación en proceso',
                ('Press CANCEL and wait for processing to stop.\nCompleted results will be kept.' if self.bridge.getUILanguage()=='en' else
                 'Para salir, pulsa CANCELAR y espera a que el motor se detenga.\nLos resultados ya completados se conservarán.'))
            event.ignore()
            return
        super().closeEvent(event)


def main():
    app=QApplication(sys.argv)
    app.setApplicationName('MeetingSplit')
    app.setApplicationVersion(VERSION)
    app.setOrganizationName('MeetingSplit')
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)
    view=MainWindow();view.show()
    sys.exit(app.exec())

if __name__=='__main__':main()
