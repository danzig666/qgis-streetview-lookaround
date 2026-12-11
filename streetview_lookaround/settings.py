"""Persistent settings and the settings dialog."""

from qgis.core import QgsSettings
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

PREFIX = "streetview_lookaround/"

DEFAULTS = {
    "viewer": "app",                # app | browser
    "apple_viewer": "lookmap",      # lookmap | applemaps
    "pitch": 0.0,
    "fov": 90,
    "keep_tool_active": True,
    "show_marker": True,
}

VIEWERS = [
    ("app", "Browser app window (Edge/Chrome, no tabs)"),
    ("browser", "Default web browser"),
]


def get(key):
    default = DEFAULTS[key]
    s = QgsSettings()
    if isinstance(default, bool):
        return s.value(PREFIX + key, default, type=bool)
    if isinstance(default, int):
        return s.value(PREFIX + key, default, type=int)
    if isinstance(default, float):
        return s.value(PREFIX + key, default, type=float)
    value = s.value(PREFIX + key, default)
    if key == "viewer" and value not in dict(VIEWERS):   # e.g. "dock" from 1.0
        value = default
    return value


def set(key, value):  # noqa: A001 - module-level setter, mirrors get()
    QgsSettings().setValue(PREFIX + key, value)


def _combo(items, current):
    cb = QComboBox()
    for key, label in items:
        cb.addItem(label, key)
    cb.setCurrentIndex(max(cb.findData(current), 0))
    return cb


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Street View & Look Around – Settings")
        lay = QVBoxLayout(self)
        f = QFormLayout()
        self.viewer = _combo(VIEWERS, get("viewer"))
        f.addRow("Open views in:", self.viewer)
        self.apple_viewer = _combo(
            [("lookmap", "lookmap (opens the panorama directly)"),
             ("applemaps", "Apple Maps web (click the binoculars yourself)")],
            get("apple_viewer"),
        )
        f.addRow("Apple viewer:", self.apple_viewer)
        self.pitch = QDoubleSpinBox()
        self.pitch.setRange(-90, 90)
        self.pitch.setValue(get("pitch"))
        self.pitch.setSuffix("°")
        f.addRow("Camera pitch:", self.pitch)
        self.fov = QSpinBox()
        self.fov.setRange(10, 120)
        self.fov.setValue(get("fov"))
        self.fov.setSuffix("°")
        f.addRow("Google field of view:", self.fov)
        self.keep = QCheckBox("Keep the tool active after a pick")
        self.keep.setChecked(get("keep_tool_active"))
        f.addRow(self.keep)
        self.marker = QCheckBox("Mark the picked position and direction on the map")
        self.marker.setChecked(get("show_marker"))
        f.addRow(self.marker)
        lay.addLayout(f)

        hint = QLabel(
            "<i>Click</i> on the map to open the nearest panorama. "
            "<i>Click and drag</i> to also set the viewing direction. "
            "Esc or right-click cancels a drag. Coverage is shown while the tool is active."
        )
        hint.setWordWrap(True)
        lay.addWidget(hint)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def accept(self):
        set("viewer", self.viewer.currentData())
        set("apple_viewer", self.apple_viewer.currentData())
        set("pitch", self.pitch.value())
        set("fov", self.fov.value())
        set("keep_tool_active", self.keep.isChecked())
        set("show_marker", self.marker.isChecked())
        super().accept()
