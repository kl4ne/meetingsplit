"""Explicit Word and PDF export options with source-text preservation."""
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QLabel,QVBoxLayout,
                               QCheckBox,QComboBox)


class DocumentExportDialog(QDialog):
    def __init__(self,tr,parent=None):
        super().__init__(parent)
        self.tr=tr
        self.setWindowTitle(tr('Export transcript','Exportar transcripción'))
        layout=QVBoxLayout(self)
        note=QLabel(tr('Export the selected saved transcript to a new folder. No original text, minutes, or ZIP will be changed. The document language sets headings only.',
                       'Exporta la transcripción guardada seleccionada a una carpeta nueva. No se cambia el texto original, la minuta ni el ZIP. El idioma del documento solo define los encabezados.'))
        note.setWordWrap(True)
        layout.addWidget(note)
        self.word=QCheckBox('Word (.docx)')
        self.pdf=QCheckBox('PDF (.pdf)')
        self.word.setChecked(True)
        self.pdf.setChecked(False)
        self.pdf.setToolTip(tr('Searchable PDF for supported Latin characters; use Word for unsupported scripts.','PDF con texto seleccionable para caracteres latinos compatibles; usa Word para otros alfabetos.'))
        layout.addWidget(self.word)
        layout.addWidget(self.pdf)
        self.timestamps=QCheckBox(tr('Include original timestamps','Incluir marcas de tiempo originales'))
        self.timestamps.setChecked(True)
        layout.addWidget(self.timestamps)
        layout.addWidget(QLabel(tr('Heading language','Idioma de encabezados')))
        self.language=QComboBox()
        self.language.addItem('Español','es')
        self.language.addItem('English','en')
        self.language.setCurrentIndex(0 if tr('en','es')=='es' else 1)
        layout.addWidget(self.language)
        self.buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr('Export','Exportar'))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel','Cancelar'))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.word.toggled.connect(self.update_enabled)
        self.pdf.toggled.connect(self.update_enabled)
        self.update_enabled()

    def update_enabled(self,*_):
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(self.word.isChecked() or self.pdf.isChecked())

    def options(self):
        formats=[fmt for fmt,widget in [('docx',self.word),('pdf',self.pdf)] if widget.isChecked()]
        if not formats:
            raise ValueError('Select at least one document format')
        return {'formats':formats,'language':self.language.currentData(),
                'include_timestamps':self.timestamps.isChecked()}
