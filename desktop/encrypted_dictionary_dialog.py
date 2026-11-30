"""Native manager for the encrypted profile's private correction dictionary."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QLabel,QVBoxLayout,QPlainTextEdit,
                               QMessageBox,QInputDialog,QHBoxLayout,QPushButton)

from engine.encrypted_dictionary import load_dictionary,save_dictionary,suggestions


class EncryptedDictionaryDialog(QDialog):
    def __init__(self,profile,tr,parent=None):
        super().__init__(parent)
        self.profile,self.tr=profile,tr
        self.snapshot=load_dictionary(profile)
        self.setWindowTitle(tr("Encrypted personal dictionary","Diccionario personal cifrado"))
        self.resize(700,480)
        layout=QVBoxLayout(self)
        note=QLabel(tr(
            "One correction per line: original phrase, TAB, corrected phrase. Suggestions are exact and case-sensitive. Nothing is automatically replaced.",
            "Una corrección por línea: frase original, TAB, frase corregida. Las sugerencias son exactas y distinguen mayúsculas. Nada se reemplaza automáticamente."))
        note.setWordWrap(True);layout.addWidget(note)
        self.field=QPlainTextEdit()
        self.field.setPlaceholderText("Original phrase\tCorrected phrase")
        self.field.setPlainText("\n".join(r["from"]+"\t"+r["to"] for r in self.snapshot["rules"]))
        layout.addWidget(self.field)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(tr("Save encrypted dictionary","Guardar diccionario cifrado"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel","Cancelar"))
        buttons.accepted.connect(self.save);buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save(self):
        try:
            rules=[]
            for line in self.field.toPlainText().splitlines():
                if not line.strip():continue
                parts=line.split("\t")
                if len(parts)!=2:
                    raise ValueError(self.tr("Each line needs exactly one TAB separator.","Cada línea necesita exactamente un separador TAB."))
                rules.append({"from":parts[0],"to":parts[1]})
            saved=save_dictionary(self.profile,rules,
                expected_generation=self.snapshot["generation"],expected_hash=self.snapshot["sha256"])
        except Exception as exc:
            QMessageBox.warning(self,self.tr("Check dictionary","Revisa el diccionario"),str(exc))
            return
        self.snapshot=saved
        super().accept()


def suggest_encrypted_correction(parent,profile,text,tr):
    options=suggestions(text,profile)
    if not options:
        QMessageBox.information(parent,tr("Dictionary","Diccionario"),
            tr("No matching correction for this segment.","No hay correcciones coincidentes en este segmento."))
        return None
    labels=[f"{i+1}. {r['from']} → {r['to']} ({r['count']})" for i,r in enumerate(options)]
    label,ok=QInputDialog.getItem(parent,tr("Dictionary suggestions","Sugerencias del diccionario"),
        tr("Choose a correction","Selecciona una corrección"),labels,0,False)
    if not ok:return None
    preview=options[labels.index(label)]["preview"]
    box=QMessageBox(parent)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setWindowTitle(tr("Confirm correction","Confirmar corrección"))
    box.setText(tr("Apply this preview to the current draft segment?","¿Aplicar esta vista previa al segmento actual del borrador?"))
    box.setInformativeText(preview)
    box.setStandardButtons(QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return preview if box.exec()==QMessageBox.StandardButton.Yes else None
