"""Read-only native meeting browser with explicit completed-result selection."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QLabel,QLineEdit,QListWidget,
                               QListWidgetItem,QVBoxLayout)
from engine.meeting_history import list_meetings


class MeetingHistoryDialog(QDialog):
    def __init__(self,base,tr,parent=None):
        super().__init__(parent)
        self.tr=tr
        self.setWindowTitle(tr('Meeting history','Historial de reuniones'))
        self.resize(820,570)
        layout=QVBoxLayout(self)
        note=QLabel(tr('Local meetings only. Interrupted or failed jobs remain listed but cannot be opened as completed results. Resume them using the existing workflow.',
                       'Solo reuniones locales. Los trabajos interrumpidos o fallidos aparecen en la lista, pero no se abren como resultados completos. Reanúdalos con el flujo existente.'))
        note.setWordWrap(True);layout.addWidget(note)
        self.search=QLineEdit()
        self.search.setPlaceholderText(tr('Find a meeting','Buscar reunión'))
        layout.addWidget(self.search)
        self.rows=QListWidget();layout.addWidget(self.rows,1)
        data=list_meetings(base)
        self.records=data['meetings']
        self.summary=QLabel(tr('Meetings: ','Reuniones: ')+str(len(self.records))+
                            tr(' · Unreadable: ',' · No legibles: ')+str(data['skipped']))
        layout.addWidget(self.summary)
        statuses={'complete':tr('Complete','Completada'),'started':tr('Interrupted/in progress','Interrumpida/en curso'),
                  'failed':tr('Failed','Fallida'),'cancelled':tr('Cancelled','Cancelada')}
        for entry in self.records:
            duration=entry['duration_seconds']
            time='' if duration is None else f' · {int(duration)//60}m {int(duration)%60:02d}s'
            item=QListWidgetItem(f"{entry['source_name']} · {statuses[entry['status']]}{time}\n{entry['created']}")
            item.setData(Qt.ItemDataRole.UserRole,entry)
            self.rows.addItem(item)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Open|QDialogButtonBox.StandardButton.Cancel)
        self.open_button=buttons.button(QDialogButtonBox.StandardButton.Open)
        self.open_button.setText(tr('Open results','Abrir resultados'))
        self.open_button.setEnabled(False)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel','Cancelar'))
        layout.addWidget(buttons)
        buttons.accepted.connect(self.accept_checked);buttons.rejected.connect(self.reject)
        self.rows.currentItemChanged.connect(self.selection_changed)
        self.rows.itemDoubleClicked.connect(lambda _:self.accept_checked())
        self.search.textChanged.connect(self.filter_rows)

    def selection_changed(self,*args):
        item=self.rows.currentItem()
        self.open_button.setEnabled(bool(item and not item.isHidden() and
            item.data(Qt.ItemDataRole.UserRole)['status']=='complete'))

    def filter_rows(self,query):
        query=query.casefold().strip()
        for i in range(self.rows.count()):
            item=self.rows.item(i)
            item.setHidden(query not in item.text().casefold())
        self.selection_changed()

    def selected_name(self):
        item=self.rows.currentItem()
        if not item or item.isHidden() or item.data(Qt.ItemDataRole.UserRole)['status']!='complete':
            return None
        return item.data(Qt.ItemDataRole.UserRole)['folder']

    def accept_checked(self):
        if self.selected_name() is not None:
            super().accept()
