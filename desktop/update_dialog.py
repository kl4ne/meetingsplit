"""Bilingual release-readiness UI. No production update channel is configured.

This dialog cannot start a network request or an installation. Activation needs
a separately reviewed native controller, trusted keys/origin and install policy.
"""
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QDialogButtonBox
from desktop.version import VERSION


class UpdateDialog(QDialog):
    def __init__(self,tr,parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('MeetingSplit updates','Actualizaciones de MeetingSplit'))
        self.resize(520,310)
        layout=QVBoxLayout(self)
        title=QLabel(tr('Installed application version: ','Versión de la aplicación instalada: ')+VERSION)
        layout.addWidget(title)
        self.status=QLabel(tr(
            'The secure update channel is not configured. No update check or download is available.',
            'El canal de actualizaciones seguras no está configurado. No se pueden buscar ni descargar actualizaciones.'))
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        note=QLabel(tr(
            'Your recordings and transcripts stay local. Future updates will require a separate check and download authorization. No installer will run automatically.',
            'Tus grabaciones y transcripciones permanecen locales. Las futuras actualizaciones requerirán autorización separada para buscar y descargar. Ningún instalador se ejecutará automáticamente.'))
        note.setWordWrap(True)
        layout.addWidget(note)
        self.check_button=QPushButton(tr('Check for updates','Buscar actualizaciones'))
        self.download_button=QPushButton(tr('Download verified update','Descargar actualización verificada'))
        for button in (self.check_button,self.download_button):
            button.setEnabled(False)
            button.setToolTip(tr('Trusted production channel required','Se requiere un canal de producción confiable'))
            layout.addWidget(button)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr('Close','Cerrar'))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
