"""Native read-only encrypted meeting history and transcript editor.

All transcript/audio access stays inside authenticated encrypted objects.
Plaintext exports require a separate confirmation and a user-chosen destination.
"""
from __future__ import annotations
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QVBoxLayout,QHBoxLayout,QLabel,
    QListWidget,QListWidgetItem,QPushButton,QComboBox,QLineEdit,QMessageBox,QFileDialog)

from engine.encrypted_catalog import list_encrypted_internal
from engine.encrypted_meeting import EncryptedMeeting
from engine.encrypted_media import open_internal
from engine.encrypted_playback import export_plaintext_audio,export_plaintext_transcript
from engine.transcript_editor import apply_manual_edits




def _plain_message(parent,icon,title,text):
    box=QMessageBox(parent)
    box.setIcon(icon)
    box.setWindowTitle(title)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(str(text))
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.exec()


def _stamp(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02}.{ms:03}"


class EncryptedMeetingHistoryDialog(QDialog):
    def __init__(self,base,tr,parent=None):
        super().__init__(parent)
        self.base=Path(base);self.tr=tr
        self.selected_project_id=None
        self.setWindowTitle(tr("Encrypted meeting history","Historial de reuniones cifradas"))
        self.resize(760,520)
        layout=QVBoxLayout(self)
        note=QLabel(tr("Only authenticated encrypted projects are listed. Original recordings and project vaults are not opened in Explorer.",
                       "Solo se muestran proyectos cifrados autenticados. Las grabaciones originales y las bóvedas no se abren en el Explorador."))
        note.setWordWrap(True);layout.addWidget(note)
        self.items=QListWidget();layout.addWidget(self.items,1)
        self.status=QLabel();layout.addWidget(self.status)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Open|QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Open).setText(tr("Open transcript","Abrir transcripción"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Close","Cerrar"))
        buttons.accepted.connect(self.open_selected);buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.open_button=buttons.button(QDialogButtonBox.StandardButton.Open)
        self.open_button.setEnabled(False)
        self.items.currentItemChanged.connect(self.update_selection)
        self.items.itemDoubleClicked.connect(lambda _:self.open_selected())
        self.refresh()

    def refresh(self):
        self.items.clear()
        catalog=list_encrypted_internal(self.base)
        for entry in catalog["meetings"]:
            duration=f"{entry['duration_seconds']/60:.1f} min"
            state={"complete":self.tr("Complete","Completada"),"started":self.tr("In progress","En curso"),
                   "failed":self.tr("Failed","Fallida"),"cancelled":self.tr("Cancelled","Cancelada")}.get(entry["status"],entry["status"])
            safe_name="".join(ch if ord(ch)>=32 and ord(ch)!=127 else " " for ch in entry["source_name"])[:180]
            label=f"{safe_name}  ·  {entry['created'][:19]}  ·  {duration}  ·  {state}  ·  {entry['completed_parts']}/{entry['part_count']}"
            item=QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole,entry["project_id"])
            item.setData(Qt.ItemDataRole.UserRole+1,entry["transcript_ready"])
            self.items.addItem(item)
        self.status.setText(self.tr("Authenticated projects: ","Proyectos autenticados: ")+str(len(catalog["meetings"]))+
            self.tr(" · Skipped invalid: "," · No válidos omitidos: ")+str(catalog["skipped"]))
        if self.items.count():self.items.setCurrentRow(0)

    def update_selection(self,current,_previous):
        self.open_button.setEnabled(bool(current and current.data(Qt.ItemDataRole.UserRole+1)))

    def open_selected(self):
        item=self.items.currentItem()
        if item is None or not item.data(Qt.ItemDataRole.UserRole+1):return
        self.selected_project_id=item.data(Qt.ItemDataRole.UserRole)
        super().accept()


class EncryptedTranscriptDialog(QDialog):
    def __init__(self,base,project_id,tr,parent=None):
        super().__init__(parent)
        self.base=Path(base);self.project_id=project_id;self.tr=tr
        self.meeting=EncryptedMeeting.open_internal(self.base,project_id)
        self.generation,self.manifest,self.checkpoints=self.meeting.read()
        if self.manifest["status"]!="complete" or len(self.checkpoints)!=self.manifest["part_count"]:
            raise ValueError("Only a completed encrypted transcript can be opened")
        self.original=self._original_rows()
        self.source_hash=self.meeting.transcript_sha256()
        self.revisions=self.meeting.list_revisions()
        self.latest_revision_id=self.revisions[-1]["id"] if self.revisions else None
        self.current_revision_id=self.latest_revision_id
        self.snapshot_rows=(self.meeting.load_revision(self.latest_revision_id)
                            if self.latest_revision_id else [dict(row) for row in self.original])
        self.changes={}
        self.player_panel=None
        self.profile=None
        self.setWindowTitle(tr("Encrypted transcript","Transcripción cifrada"))
        self.resize(920,700)
        layout=QVBoxLayout(self)
        self.note=QLabel(tr("Original checkpoints are immutable. Manual corrections create a separate encrypted revision. Older revisions are read-only.",
                            "Los checkpoints originales son inmutables. Las correcciones crean una revisión cifrada independiente. Las revisiones anteriores son de solo lectura."))
        self.note.setWordWrap(True);layout.addWidget(self.note)
        row=QHBoxLayout()
        row.addWidget(QLabel(tr("Version","Versión")))
        self.versions=QComboBox()
        self.versions.addItem(tr("Original transcript","Transcripción original"),None)
        for index,revision in enumerate(self.revisions,1):
            self.versions.addItem(f"{tr('Revision','Revisión')} {index} · {revision['created'][:19]}",revision["id"])
        row.addWidget(self.versions,1);layout.addLayout(row)
        self.search=QLineEdit();self.search.setPlaceholderText(tr("Find text or timestamp","Buscar texto o marca de tiempo"))
        layout.addWidget(self.search)
        self.rows=QListWidget();layout.addWidget(self.rows,1)
        self.position=QLabel();layout.addWidget(self.position)
        self.player_layout=QVBoxLayout();layout.addLayout(self.player_layout)
        self.player_button=QPushButton(tr("Open encrypted audio player","Abrir reproductor de audio cifrado"))
        self.player_button.clicked.connect(self.open_player);layout.addWidget(self.player_button)
        self.editor=QLineEdit();self.editor.setPlaceholderText(tr("Select a segment to edit","Selecciona un segmento para editar"))
        self.editor.setEnabled(False);layout.addWidget(self.editor)
        tools=QHBoxLayout()
        self.dictionary_button=QPushButton(tr("Manage encrypted dictionary","Gestionar diccionario cifrado"))
        self.suggest_button=QPushButton(tr("Suggest correction","Sugerir corrección"))
        tools.addWidget(self.dictionary_button);tools.addWidget(self.suggest_button);layout.addLayout(tools)
        self.dictionary_button.clicked.connect(self.manage_dictionary)
        self.suggest_button.clicked.connect(self.suggest_dictionary)
        exports=QHBoxLayout()
        self.export_text_button=QPushButton(tr("Export transcript (TXT/SRT/JSON)","Exportar transcripción (TXT/SRT/JSON)"))
        self.export_audio_button=QPushButton(tr("Export audio (WAV)","Exportar audio (WAV)"))
        exports.addWidget(self.export_text_button);exports.addWidget(self.export_audio_button);layout.addLayout(exports)
        self.export_text_button.clicked.connect(self.export_transcript)
        self.export_audio_button.clicked.connect(self.export_audio)
        self.count=QLabel();layout.addWidget(self.count)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Close)
        self.save_button=buttons.button(QDialogButtonBox.StandardButton.Save)
        self.save_button.setText(tr("Save new encrypted revision","Guardar nueva revisión cifrada"))
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr("Close","Cerrar"))
        self.save_button.clicked.connect(self.save_revision)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.versions.currentIndexChanged.connect(self.switch_revision)
        self.search.textChanged.connect(self.filter_rows)
        self.rows.currentItemChanged.connect(self.select_row)
        self.rows.itemDoubleClicked.connect(self.seek_selected)
        self.editor.textEdited.connect(self.edit_row)
        self.populate()

    def _original_rows(self):
        rows=[dict(row) for entry in self.checkpoints for row in entry["rows"]]
        rows.sort(key=lambda row:(row["start"],row["part"]))
        return rows

    def _editable(self):
        return self.current_revision_id==self.latest_revision_id

    def _label(self,index):
        row=self.snapshot_rows[index]
        return f"[{_stamp(row['start'])}] {self.changes.get(index,row['text'])}"

    def populate(self):
        self.rows.clear()
        for index in range(len(self.snapshot_rows)):
            item=QListWidgetItem(self._label(index))
            item.setData(Qt.ItemDataRole.UserRole,index);self.rows.addItem(item)
        self.filter_rows(self.search.text());self.update_count()
        editable=self._editable()
        self.editor.setEnabled(editable and self.rows.currentItem() is not None)
        self.suggest_button.setEnabled(editable and self.rows.currentItem() is not None)
        self.save_button.setEnabled(editable and bool(self.changes))
        self.note.setText(self.tr("Original checkpoints are immutable. Manual corrections create a separate encrypted revision. The latest revision can be edited; older revisions are read-only.",
            "Los checkpoints originales son inmutables. Las correcciones crean una revisión cifrada independiente. La última revisión puede editarse; las anteriores son de solo lectura."))

    def filter_rows(self,query):
        query=query.casefold().strip();first=None
        for index in range(self.rows.count()):
            item=self.rows.item(index)
            show=not query or query in item.text().casefold()
            item.setHidden(not show)
            if show and first is None:first=item
        current=self.rows.currentItem()
        if current is None or current.isHidden():self.rows.setCurrentItem(first)
        if first is None:
            self.rows.setCurrentRow(-1);self.select_row(None,None)

    def select_row(self,current,_previous):
        editable=self._editable()
        self.editor.setEnabled(bool(current and editable))
        self.suggest_button.setEnabled(bool(current and editable))
        if current is None:
            self.editor.clear();self.position.clear()
        else:
            index=current.data(Qt.ItemDataRole.UserRole);row=self.snapshot_rows[index]
            self.editor.setText(self.changes.get(index,row["text"]))
            self.position.setText(f"{_stamp(row['start'])} – {_stamp(row['end'])}")
        if self.player_panel is not None:
            self.player_panel.set_segment(None if current is None else self.snapshot_rows[current.data(Qt.ItemDataRole.UserRole)])

    def edit_row(self,text):
        item=self.rows.currentItem()
        if item is None or not self._editable():return
        index=item.data(Qt.ItemDataRole.UserRole)
        if text==self.snapshot_rows[index]["text"]:self.changes.pop(index,None)
        else:self.changes[index]=text
        item.setText(self._label(index));self.update_count()

    def update_count(self):
        self.count.setText(self.tr("Changed segments: ","Segmentos modificados: ")+str(len(self.changes)))
        self.save_button.setEnabled(self._editable() and bool(self.changes))

    def confirm_discard(self):
        if not self.changes:return True
        return QMessageBox.question(self,self.tr("Unsaved corrections","Correcciones sin guardar"),
            self.tr("Discard unsaved corrections?","¿Descartar las correcciones sin guardar?"),
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes

    def switch_revision(self,index):
        selected=self.versions.itemData(index)
        if selected==self.current_revision_id:return
        if not self.confirm_discard():
            previous=self.versions.blockSignals(True);self.versions.setCurrentIndex(
                next((i for i in range(self.versions.count()) if self.versions.itemData(i)==self.current_revision_id),0))
            self.versions.blockSignals(previous);return
        self.current_revision_id=selected
        self.snapshot_rows=(self.meeting.load_revision(selected) if selected else [dict(row) for row in self.original])
        self.changes.clear();self.populate()

    def open_player(self):
        if self.player_panel is not None:return
        from desktop.transcript_player import TranscriptPlayer
        from engine.encrypted_objects import NAMESPACE
        try:
            self.player_panel=TranscriptPlayer(self.base/(NAMESPACE+self.project_id),self.tr,self)
            self.player_layout.addWidget(self.player_panel)
            if self.player_panel.player is None:
                self.player_button.setEnabled(False);return
            self.player_panel.choose.setEnabled(False)
            self.player_panel.load_encrypted(open_internal(self.base,self.project_id))
            self.player_button.setEnabled(False)
            self.select_row(self.rows.currentItem(),None)
        except Exception as exc:
            _plain_message(self,QMessageBox.Icon.Warning,self.tr("Encrypted playback unavailable","Reproducción cifrada no disponible"),exc)
            if self.player_panel is not None:
                self.player_panel.shutdown()
                self.player_panel.deleteLater()
                self.player_panel=None

    def seek_selected(self,item):
        if self.player_panel is not None:
            self.player_panel.set_segment(self.snapshot_rows[item.data(Qt.ItemDataRole.UserRole)])
            if self.player_panel.player is not None:self.player_panel.jump_to_segment()

    def manage_dictionary(self):
        try:
            from engine.encrypted_profile import EncryptedProfile
            from desktop.encrypted_dictionary_dialog import EncryptedDictionaryDialog
            if self.profile is None:self.profile=EncryptedProfile.find_or_create_internal(self.base)
            EncryptedDictionaryDialog(self.profile,self.tr,self).exec()
        except Exception as exc:
            _plain_message(self,QMessageBox.Icon.Warning,self.tr("Cannot open encrypted dictionary","No se pudo abrir el diccionario cifrado"),exc)

    def suggest_dictionary(self):
        if self.rows.currentItem() is None:return
        try:
            from engine.encrypted_profile import EncryptedProfile
            from desktop.encrypted_dictionary_dialog import suggest_encrypted_correction
            if self.profile is None:self.profile=EncryptedProfile.find_or_create_internal(self.base)
            preview=suggest_encrypted_correction(self,self.profile,self.editor.text(),self.tr)
            if preview is not None:
                self.editor.setText(preview);self.edit_row(preview)
        except Exception as exc:
            _plain_message(self,QMessageBox.Icon.Warning,self.tr("Cannot suggest correction","No se pudo sugerir corrección"),exc)

    def save_revision(self):
        if not self._editable() or not self.changes:return
        try:
            edited,_=apply_manual_edits(self.snapshot_rows,
                [{"index":index,"text":text} for index,text in sorted(self.changes.items())])
            result=self.meeting.save_revision(edited,expected_generation=self.generation,
                expected_transcript_sha256=self.source_hash,
                expected_parent_revision_id=self.latest_revision_id)
            self._reload(result["revision_id"])
            _plain_message(self,QMessageBox.Icon.Information,self.tr("Revision saved","Revisión guardada"),
                self.tr("The new transcript revision is encrypted and saved separately.","La nueva revisión de la transcripción está cifrada y guardada por separado."))
        except Exception as exc:
            _plain_message(self,QMessageBox.Icon.Warning,self.tr("Cannot save revision","No se pudo guardar la revisión"),exc)

    def _reload(self,select_revision=None):
        self.meeting=EncryptedMeeting.open_internal(self.base,self.project_id)
        self.generation,self.manifest,self.checkpoints=self.meeting.read()
        self.original=self._original_rows()
        self.source_hash=self.meeting.transcript_sha256()
        self.revisions=self.meeting.list_revisions()
        self.latest_revision_id=self.revisions[-1]["id"] if self.revisions else None
        self.current_revision_id=select_revision if select_revision is not None else self.latest_revision_id
        self.snapshot_rows=(self.meeting.load_revision(self.current_revision_id) if self.current_revision_id
                            else [dict(row) for row in self.original])
        self.changes.clear()
        previous=self.versions.blockSignals(True);self.versions.clear()
        self.versions.addItem(self.tr("Original transcript","Transcripción original"),None)
        for index,revision in enumerate(self.revisions,1):
            self.versions.addItem(f"{self.tr('Revision','Revisión')} {index} · {revision['created'][:19]}",revision["id"])
        self.versions.setCurrentIndex(next((i for i in range(self.versions.count())
            if self.versions.itemData(i)==self.current_revision_id),0))
        self.versions.blockSignals(previous)
        self.populate()

    def export_transcript(self):
        filters="Text (*.txt);;Subtitles (*.srt);;JSON (*.json)"
        path,selected=QFileDialog.getSaveFileName(self,self.tr("Export plaintext transcript","Exportar transcripción sin cifrar"),
            str(Path.home()/"transcript.txt"),filters)
        if not path:return
        suffix=Path(path).suffix.lower()
        fmt={".txt":"txt",".srt":"srt",".json":"json"}.get(suffix)
        if fmt is None:
            fmt="txt";path+=".txt"
        if QMessageBox.question(self,self.tr("Confirm plaintext export","Confirmar exportación sin cifrar"),
            self.tr("This creates a plaintext copy outside the encrypted project. Continue?","Esto crea una copia sin cifrar fuera del proyecto cifrado. ¿Continuar?"),
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return
        try:
            result=export_plaintext_transcript(self.base,self.project_id,path,format=fmt,
                revision_id=self.current_revision_id,confirm_plaintext=True)
            _plain_message(self,QMessageBox.Icon.Information,self.tr("Export complete","Exportación completada"),result["path"])
        except Exception as exc:
            _plain_message(self,QMessageBox.Icon.Warning,self.tr("Export failed","Falló la exportación"),exc)

    def export_audio(self):
        path,_=QFileDialog.getSaveFileName(self,self.tr("Export plaintext audio","Exportar audio sin cifrar"),
            str(Path.home()/"meeting.wav"),"WAV (*.wav)")
        if not path:return
        if Path(path).suffix.lower()!=".wav":path+=".wav"
        if QMessageBox.question(self,self.tr("Confirm plaintext export","Confirmar exportación sin cifrar"),
            self.tr("This creates a plaintext WAV copy outside the encrypted project. Continue?","Esto crea una copia WAV sin cifrar fuera del proyecto cifrado. ¿Continuar?"),
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return
        try:
            result=export_plaintext_audio(self.base,self.project_id,path,confirm_plaintext=True)
            QMessageBox.information(self,self.tr("Export complete","Exportación completada"),str(result["path"]))
        except Exception as exc:
            QMessageBox.warning(self,self.tr("Export failed","Falló la exportación"),str(exc))

    def done(self,result):
        if self.player_panel is not None and not self.player_panel.shutdown():return
        super().done(result)
