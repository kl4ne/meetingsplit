"""Bilingual local batch queue selection and result review."""
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QLabel,QVBoxLayout,QListWidget,
                               QListWidgetItem,QPushButton,QHBoxLayout,QMessageBox)
from engine.batch_processing import list_batches,inspect_batch


class BatchDialog(QDialog):
    RESUME=2
    OPEN_RESULT=3

    def __init__(self,base,tr,selected=None,parent=None):
        super().__init__(parent)
        self.base,self.tr=Path(base),tr
        self.selected_name=None
        self.selected_index=None
        self.setWindowTitle(tr('Recording queues','Colas de grabaciones'))
        self.resize(850,600)
        layout=QVBoxLayout(self)
        note=QLabel(tr('Resume a saved queue with its original settings. Completed recordings are verified, not processed again. Local AI minutes are disabled in batch mode.',
                       'Reanuda una cola guardada con sus ajustes originales. Las grabaciones completadas se verifican, no se procesan de nuevo. Las minutas con IA local están desactivadas en este modo.'))
        note.setWordWrap(True)
        layout.addWidget(note)
        self.queues=QListWidget()
        self.entries=QListWidget()
        layout.addWidget(self.queues,1)
        layout.addWidget(self.entries,2)
        records=list_batches(self.base)
        self.status=QLabel(tr('Queues: ','Colas: ')+str(len(records['queues']))+
            tr(' · Unreadable: ',' · No legibles: ')+str(records['skipped']))
        layout.addWidget(self.status)
        self.resume=QPushButton(tr('Resume / retry queue','Reanudar / reintentar cola'))
        self.open=QPushButton(tr('Open verified result','Abrir resultado verificado'))
        close=QPushButton(tr('Close','Cerrar'))
        bar=QHBoxLayout()
        for b in (self.resume,self.open,close):bar.addWidget(b)
        layout.addLayout(bar)
        self.resume.clicked.connect(self.resume_selected)
        self.open.clicked.connect(self.open_selected)
        close.clicked.connect(self.reject)
        self.resume.setEnabled(False)
        self.open.setEnabled(False)
        self.queues.currentItemChanged.connect(self.show_entries)
        self.entries.currentItemChanged.connect(self.update_open)
        self.entries.itemDoubleClicked.connect(lambda _:self.open_selected())
        states={'complete':tr('Complete','Completada'),'running':tr('Interrupted / running','Interrumpida / en curso'),
                'queued':tr('Queued','En espera'),'needs_review':tr('Needs review','Requiere revisión'),
                'failed':tr('Failed','Fallida'),'cancelled':tr('Cancelled','Cancelada')}
        self.states=states
        selected_row=0
        for i,record in enumerate(records['queues']):
            date=datetime.fromtimestamp(record['mtime_ns']/1e9).strftime('%Y-%m-%d %H:%M')
            item=QListWidgetItem(f"{date} · {record['complete']}/{record['total']} · {states[record['status']]}\n{record['name']}")
            item.setData(Qt.ItemDataRole.UserRole,record['name'])
            self.queues.addItem(item)
            if record['name']==selected:selected_row=i
        if self.queues.count():self.queues.setCurrentRow(selected_row)

    def show_entries(self,item,_previous):
        self.entries.clear()
        self.selected_name=None
        self.selected_index=None
        self.resume.setEnabled(False)
        self.open.setEnabled(False)
        if item is None:return
        try:
            name=item.data(Qt.ItemDataRole.UserRole)
            _,state=inspect_batch(self.base,name)
            self.selected_name=name
            for entry in state['entries']:
                label=self.states[entry['status']]
                if entry.get('error'):
                    label=self.states['needs_review']
                display=f"{entry['index']:03d} · {Path(entry['source']).name} · {label}"
                if entry.get('error'):display+='\n'+str(entry['error'])[:800]
                row=QListWidgetItem(display)
                row.setData(Qt.ItemDataRole.UserRole,entry)
                self.entries.addItem(row)
            self.resume.setEnabled(state['status']!='complete')
            if self.entries.count():self.entries.setCurrentRow(0)
        except Exception as exc:
            self.status.setText(str(exc))

    def update_open(self,item,_previous):
        entry=item.data(Qt.ItemDataRole.UserRole) if item else None
        self.selected_index=entry['index'] if entry else None
        self.open.setEnabled(bool(entry and entry['status']=='complete' and not entry.get('error')))

    def resume_selected(self):
        if self.selected_name and self.resume.isEnabled():
            self.done(self.RESUME)

    def open_selected(self):
        if self.selected_name and self.selected_index and self.open.isEnabled():
            self.done(self.OPEN_RESULT)
