"""Native private dictionary editor; explicit save, no transcript mutation."""
from pathlib import Path
from PySide6.QtWidgets import (QDialog,QDialogButtonBox,QLabel,QVBoxLayout,QPlainTextEdit,
                               QMessageBox,QInputDialog)
from engine.custom_dictionary import load_dictionary,save_dictionary,suggestions


class DictionaryDialog(QDialog):
    def __init__(self,base,tr,parent=None):
        super().__init__(parent)
        self.base=Path(base)
        self.tr=tr
        self.snapshot=load_dictionary(self.base)
        self.setWindowTitle(tr('Personal dictionary','Diccionario personalizado'))
        self.resize(700,480)
        layout=QVBoxLayout(self)
        note=QLabel(tr('One correction per line: original phrase, TAB, corrected phrase. Suggestions match exact case and complete words. Nothing is automatically replaced.',
                       'Una corrección por línea: frase original, TAB, frase corregida. Las sugerencias distinguen mayúsculas y palabras completas. Nada se reemplaza automáticamente.'))
        note.setWordWrap(True);layout.addWidget(note)
        self.field=QPlainTextEdit()
        self.field.setPlaceholderText('Example name\tCorrected name')
        self.field.setPlainText('\n'.join(r['from']+'\t'+r['to'] for r in self.snapshot['rules']))
        layout.addWidget(self.field)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(tr('Save dictionary','Guardar diccionario'))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr('Cancel','Cancelar'))
        buttons.accepted.connect(self.save);buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save(self):
        try:
            rules=[]
            for line in self.field.toPlainText().splitlines():
                if not line.strip(): continue
                parts=line.split('\t')
                if len(parts)!=2:
                    raise ValueError(self.tr('Each line needs exactly one TAB separator.','Cada línea necesita exactamente un separador TAB.'))
                rules.append({'from':parts[0],'to':parts[1]})
            save_dictionary(self.base,rules,self.snapshot['sha256'])
        except Exception as exc:
            QMessageBox.warning(self,self.tr('Check dictionary','Revisa el diccionario'),str(exc))
            return
        super().accept()


def suggest_correction(parent,base,text,tr):
    """User selects one preview and separately confirms applying it to draft."""
    options=suggestions(text,load_dictionary(base)['rules'])
    if not options:
        QMessageBox.information(parent,tr('Dictionary','Diccionario'),
            tr('No matching correction for this segment.','No hay correcciones coincidentes en este segmento.'))
        return None
    labels=[f"{i+1}. {r['from']} → {r['to']} ({r['count']})" for i,r in enumerate(options)]
    label,ok=QInputDialog.getItem(parent,tr('Dictionary suggestions','Sugerencias del diccionario'),
        tr('Choose a correction','Selecciona una corrección'),labels,0,False)
    if not ok:return None
    preview=options[labels.index(label)]['preview']
    # Plain text avoids interpreting transcript HTML.
    box=QMessageBox(parent)
    from PySide6.QtCore import Qt
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setWindowTitle(tr('Confirm correction','Confirmar corrección'))
    box.setText(tr('Apply this preview to the current draft segment?','¿Aplicar esta vista previa al segmento actual del borrador?'))
    box.setInformativeText(preview)
    box.setStandardButtons(QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
    box.setDefaultButton(QMessageBox.StandardButton.No)
    if box.exec()==QMessageBox.StandardButton.Yes:
        return preview
    return None
