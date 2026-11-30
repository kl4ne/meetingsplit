"""Read-only bilingual view of verified anonymous speaker labels."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QHeaderView, QLabel,
    QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from desktop.transcript_dialog import stamp


def build_display_rows(snapshot: dict, sidecar: dict, tr):
    """Join verified speaker sidecar rows to the exact original transcript."""
    if sidecar.get("source_transcript_sha256") != snapshot.get("source_transcript_sha256"):
        raise ValueError(tr("Speaker analysis does not match this transcript.",
                            "El análisis de hablantes no corresponde a esta transcripción."))
    source = snapshot.get("segments")
    aligned = sidecar.get("segments")
    if not isinstance(source, list) or not isinstance(aligned, list) or len(source) != len(aligned):
        raise ValueError(tr("Speaker analysis segment count is invalid.",
                            "La cantidad de segmentos del análisis no es válida."))

    ordered = sorted(sidecar.get("speaker_ids", []),
                     key=lambda item: (float(item["first_seen"]), item["speaker_id"]))
    labels = {
        item["speaker_id"]: tr("Speaker ", "Hablante ") + str(index + 1)
        for index, item in enumerate(ordered)
    }
    statuses = {
        "assigned": tr("Assigned", "Asignado"),
        "mixed": tr("Multiple speakers in this segment", "Varios hablantes en este segmento"),
        "overlap": tr("Overlapping speech", "Voces superpuestas"),
        "uncertain": tr("Uncertain", "Incierto"),
        "unassigned": tr("No speaker assigned", "Sin hablante asignado"),
    }

    rows = []
    for index, (original, result) in enumerate(zip(source, aligned)):
        if (result.get("segment_index") != index
                or result.get("start") != original.get("start")
                or result.get("end") != original.get("end")
                or result.get("part") != original.get("part")):
            raise ValueError(tr("Speaker analysis changed the transcript timeline.",
                                "El análisis de hablantes alteró la línea de tiempo de la transcripción."))
        speaker_id = result.get("speaker_id")
        speaker = labels.get(speaker_id, tr("—", "—"))
        candidates = result.get("candidates", [])
        if result.get("status") == "assigned" and speaker_id in labels:
            coverage = next((item["coverage"] for item in candidates
                             if item["speaker_id"] == speaker_id), None)
            if coverage is not None:
                speaker += f" ({round(float(coverage) * 100)}%)"
        elif candidates:
            details = [
                f'{labels[item["speaker_id"]]} {round(float(item["coverage"]) * 100)}%'
                for item in candidates if item["speaker_id"] in labels
            ]
            if details:
                speaker = " · ".join(details)

        rows.append({
            "time": f'[{stamp(original["start"])} – {stamp(original["end"])}]',
            "speaker": speaker,
            "status": statuses[result["status"]],
            "text": original["text"],
        })
    return rows


class SpeakerAnalysisDialog(QDialog):
    """Displays validated labels alongside the original transcript, without editing."""

    def __init__(self, snapshot, analyses, tr, parent=None):
        super().__init__(parent)
        if not analyses:
            raise ValueError(tr("No valid speaker analysis is available.",
                                "No hay un análisis de hablantes válido disponible."))
        self.snapshot = snapshot
        self.analyses = analyses
        self.tr = tr
        self.setWindowTitle(tr("Speaker analysis", "Análisis de hablantes"))
        self.resize(1100, 700)
        layout = QVBoxLayout(self)

        notice = QLabel(tr(
            "Anonymous speaker labels only; this does not identify people. "
            "The original transcript, timestamps and audio remain unchanged.",
            "Etiquetas anónimas únicamente; no identifican personas. "
            "La transcripción original, las marcas de tiempo y el audio permanecen intactos."
        ))
        notice.setWordWrap(True)
        layout.addWidget(notice)

        self.versions = QComboBox()
        for item in analyses:
            label = f'{item["model"]} · {item["id"][-8:]}'
            self.versions.addItem(label, item["id"])
        layout.addWidget(self.versions)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            tr("Time", "Tiempo"),
            tr("Speaker", "Hablante"),
            tr("Classification", "Clasificación"),
            tr("Original transcript", "Transcripción original"),
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table, 1)

        self.metadata = QLabel()
        self.metadata.setWordWrap(True)
        layout.addWidget(self.metadata)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)
        self.versions.currentIndexChanged.connect(self.show_selected)
        self.show_selected(0)

    def show_selected(self, index):
        if index < 0 or index >= len(self.analyses):
            self.table.setRowCount(0)
            return
        item = self.analyses[index]
        rows = build_display_rows(self.snapshot, item["sidecar"], self.tr)
        self.table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column, key in enumerate(("time", "speaker", "status", "text")):
                cell = QTableWidgetItem(row[key])
                cell.setFlags(cell.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_index, column, cell)
        self.metadata.setText(
            self.tr("Model: ", "Modelo: ") + item["model"] +
            " · " + self.tr("Revision: ", "Revisión: ") + item["model_revision"] +
            " · SHA-256: " + item["sidecar_sha256"][:16]
        )
