"""Native bilingual transcript editor. Manual edits only; never writes directly."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QVBoxLayout, QPushButton,
)

from engine.transcript_editor import load_revision_snapshot, apply_manual_edits


def stamp(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000)
    m,ms=divmod(ms,60000)
    s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02}.{ms:03}'


class TranscriptDialog(QDialog):
    EXPORT_DOCUMENTS=2
    def __init__(self, folder, original, revisions, tr, parent=None):
        super().__init__(parent)
        self.folder=folder
        self.original=original
        self.snapshot=original
        self.tr=tr
        self.changes={}
        self.revision_index=0
        self.document_options=None
        self.setWindowTitle(tr('Transcript editor','Editor de transcripciones'))
        self.resize(900,660)
        layout=QVBoxLayout(self)
        note=QLabel(tr('Edit text manually. Timestamps and original files stay unchanged. Saving creates a separate revision; existing minutes and ZIP are not updated.',
            'Corrige el texto manualmente. Las marcas de tiempo y los archivos originales no cambian. Guardar crea una revisión independiente; la minuta y el ZIP existentes no se actualizan.'))
        note.setWordWrap(True)
        layout.addWidget(note)
        row=QHBoxLayout()
        row.addWidget(QLabel(tr('Version','Versión')))
        self.versions=QComboBox()
        self.versions.addItem(tr('Original transcript','Transcripción original'),None)
        for name in revisions:
            self.versions.addItem(name,name)
        row.addWidget(self.versions,1)
        layout.addLayout(row)
        self.search=QLineEdit()
        self.search.setPlaceholderText(tr('Find text or timestamp','Buscar texto o marca de tiempo'))
        layout.addWidget(self.search)
        self.rows=QListWidget()
        layout.addWidget(self.rows,1)
        self.position=QLabel()
        layout.addWidget(self.position)
        self.player_panel=None
        self.player_button=QPushButton(tr('Open synchronized player (WAV)','Abrir reproductor sincronizado (WAV)'))
        layout.addWidget(self.player_button)
        self.player_button.clicked.connect(self.open_player)
        self.player_layout=QVBoxLayout()
        layout.addLayout(self.player_layout)
        self.editor=QLineEdit()
        self.editor.setPlaceholderText(tr('Select a segment to edit','Selecciona un segmento para editar'))
        self.editor.setEnabled(False)
        layout.addWidget(self.editor)
        dictionary_row=QHBoxLayout()
        self.dictionary_button=QPushButton(tr('Manage dictionary','Gestionar diccionario'))
        self.suggest_button=QPushButton(tr('Suggest correction','Sugerir corrección'))
        self.suggest_button.setEnabled(False)
        dictionary_row.addWidget(self.dictionary_button);dictionary_row.addWidget(self.suggest_button)
        layout.addLayout(dictionary_row)
        self.dictionary_button.clicked.connect(self.manage_dictionary)
        self.suggest_button.clicked.connect(self.suggest_dictionary)
        self.export_button=QPushButton(tr('Export saved transcript to Word/PDF','Exportar transcripción guardada a Word/PDF'))
        self.export_button.clicked.connect(self.export_documents)
        layout.addWidget(self.export_button)
        self.count=QLabel()
        layout.addWidget(self.count)
        self.buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        self.save_button=self.buttons.button(QDialogButtonBox.StandardButton.Save)
        self.save_button.setText(tr('Save new revision','Guardar nueva revisión'))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel','Cancelar'))
        self.buttons.accepted.connect(self.accept_checked)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.versions.currentIndexChanged.connect(self.switch_revision)
        self.search.textChanged.connect(self.filter_rows)
        self.rows.currentItemChanged.connect(self.select_row)
        self.rows.itemDoubleClicked.connect(self.seek_selected)
        self.editor.textEdited.connect(self.edit_row)
        self.populate()

    def open_player(self):
        if self.player_panel is not None:
            return
        from desktop.transcript_player import TranscriptPlayer
        self.player_panel=TranscriptPlayer(self.folder,self.tr,self)
        self.player_layout.addWidget(self.player_panel)
        self.player_button.setEnabled(False)
        self.select_row(self.rows.currentItem(),None)

    def seek_selected(self,item):
        if self.player_panel is not None:
            self.player_panel.set_segment(self.snapshot['segments'][item.data(Qt.ItemDataRole.UserRole)])
            if self.player_panel.player is not None:
                self.player_panel.jump_to_segment()

    def done(self,result):
        if self.player_panel is not None and not self.player_panel.shutdown():
            return
        super().done(result)

    def manage_dictionary(self):
        from desktop.dictionary_dialog import DictionaryDialog
        try:
            DictionaryDialog(self.folder.parent,self.tr,self).exec()
        except Exception as exc:
            QMessageBox.warning(self,self.tr('Cannot open dictionary','No se pudo abrir el diccionario'),str(exc))

    def suggest_dictionary(self):
        if self.rows.currentItem() is None:
            return
        from desktop.dictionary_dialog import suggest_correction
        try:
            preview=suggest_correction(self,self.folder.parent,self.editor.text(),self.tr)
            if preview is not None:
                self.editor.setText(preview)
                self.edit_row(preview)
        except Exception as exc:
            QMessageBox.warning(self,self.tr('Cannot suggest correction','No se pudo sugerir corrección'),str(exc))

    def export_documents(self):
        if self.changes:
            QMessageBox.information(self,self.tr('Save corrections first','Guarda primero las correcciones'),
                self.tr('Save a new revision before exporting draft changes.','Guarda una nueva revisión antes de exportar los cambios del borrador.'))
            return
        from desktop.document_export_dialog import DocumentExportDialog
        dialog=DocumentExportDialog(self.tr,self)
        if dialog.exec()!=QDialog.DialogCode.Accepted:
            return
        self.document_options=dialog.options()
        self.done(self.EXPORT_DOCUMENTS)

    def edits(self):
        return [{'index':i,'text':v} for i,v in sorted(self.changes.items())]

    def label(self,i):
        row=self.snapshot['segments'][i]
        text=self.changes.get(i,row['text'])
        return f'[{stamp(row["start"])}] {text}'

    def populate(self):
        self.rows.clear()
        for i,row in enumerate(self.snapshot['segments']):
            item=QListWidgetItem(self.label(i))
            item.setData(Qt.ItemDataRole.UserRole,i)
            self.rows.addItem(item)
        self.filter_rows(self.search.text())
        self.update_count()

    def filter_rows(self,query):
        query=query.casefold().strip()
        first=None
        for i in range(self.rows.count()):
            item=self.rows.item(i)
            show=not query or query in item.text().casefold()
            item.setHidden(not show)
            if show and first is None:
                first=item
        current=self.rows.currentItem()
        if current is None or current.isHidden():
            self.rows.setCurrentItem(first)
        if first is None:
            self.rows.setCurrentRow(-1)
            self.select_row(None,None)

    def select_row(self,current,previous):
        if self.player_panel is not None:
            self.player_panel.set_segment(None if current is None else self.snapshot['segments'][current.data(Qt.ItemDataRole.UserRole)])
        self.editor.setEnabled(current is not None)
        self.suggest_button.setEnabled(current is not None)
        if current is None:
            self.editor.clear()
            self.position.clear()
            return
        i=current.data(Qt.ItemDataRole.UserRole)
        row=self.snapshot['segments'][i]
        self.editor.setText(self.changes.get(i,row['text']))
        self.position.setText(f'{stamp(row["start"])} – {stamp(row["end"])}')

    def edit_row(self,text):
        item=self.rows.currentItem()
        if item is None:
            return
        i=item.data(Qt.ItemDataRole.UserRole)
        if text==self.snapshot['segments'][i]['text']:
            self.changes.pop(i,None)
        else:
            self.changes[i]=text
        item.setText(self.label(i))
        self.update_count()

    def update_count(self):
        self.count.setText(self.tr('Changed segments: ','Segmentos modificados: ')+str(len(self.changes)))
        self.save_button.setEnabled(bool(self.changes))

    def confirm_discard(self):
        if not self.changes:
            return True
        return QMessageBox.question(self,self.tr('Unsaved corrections','Correcciones sin guardar'),
            self.tr('Discard unsaved corrections?','¿Descartar las correcciones sin guardar?'),
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes

    def switch_revision(self,index):
        if index==self.revision_index:
            return
        try:
            if not self.confirm_discard():
                raise InterruptedError()
            name=self.versions.itemData(index)
            snapshot=(self.original if name is None else
                      load_revision_snapshot(self.folder,name,original=self.original))
        except InterruptedError:
            snapshot=None
        except Exception as exc:
            QMessageBox.warning(self,self.tr('Cannot reopen revision','No se pudo abrir la revisión'),str(exc))
            snapshot=None
        if snapshot is None:
            previous=self.versions.blockSignals(True)
            self.versions.setCurrentIndex(self.revision_index)
            self.versions.blockSignals(previous)
            return
        self.revision_index=index
        self.snapshot=snapshot
        self.changes.clear()
        self.populate()

    def accept_checked(self):
        try:
            apply_manual_edits(self.snapshot['segments'],self.edits())
        except ValueError as exc:
            QMessageBox.warning(self,self.tr('Check corrections','Revisa las correcciones'),str(exc))
            return
        super().accept()

    def reject(self):
        if self.confirm_discard():
            super().reject()
