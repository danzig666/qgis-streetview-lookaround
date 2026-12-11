"""Map tool: click = position, click-and-drag = position + viewing direction."""

import math

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsPointXY,
    QgsProject,
)
from qgis.gui import QgsMapTool, QgsRubberBand
from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QCursor

try:
    from qgis.core import Qgis
    _POINT, _LINE = Qgis.GeometryType.Point, Qgis.GeometryType.Line
except AttributeError:  # QGIS < 3.30
    from qgis.core import QgsWkbTypes
    _POINT, _LINE = QgsWkbTypes.PointGeometry, QgsWkbTypes.LineGeometry

_DRAG_THRESHOLD_PX = 6
_WGS84 = QgsCoordinateReferenceSystem("EPSG:4326")


def bearing(lat1, lon1, lat2, lon2):
    """Initial great-circle bearing in degrees, 0 = north, clockwise."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360.0) % 360.0


class ViewMarker:
    """A point + direction arrow on the canvas showing the current view."""

    def __init__(self, canvas, color="#e8261c"):
        self.canvas = canvas
        self._last = None
        self.pt = QgsRubberBand(canvas, _POINT)
        self.pt.setColor(QColor(color))
        self.pt.setIconSize(12)
        self.pt.setWidth(3)
        try:
            self.pt.setIcon(QgsRubberBand.IconType.ICON_CIRCLE)
        except AttributeError:
            self.pt.setIcon(QgsRubberBand.ICON_CIRCLE)
        self.line = QgsRubberBand(canvas, _LINE)
        self.line.setColor(QColor(color))
        self.line.setWidth(3)

    def _to_map(self):
        return QgsCoordinateTransform(_WGS84, self.canvas.mapSettings().destinationCrs(),
                                      QgsProject.instance())

    def set_wgs84(self, lat, lon, heading):
        """Draw the marker; the arrow keeps a fixed length in screen pixels."""
        if self._last is None:
            self.canvas.extentsChanged.connect(self._redraw)
        self._last = (lat, lon, heading)
        self._redraw()

    def _redraw(self):
        if self._last is None:
            return
        lat, lon, heading = self._last
        center = self._to_map().transform(QgsPointXY(lon, lat))
        self.set_map(center, heading, keep=True)

    def set_map(self, center, heading, tip=None, keep=False):
        self._reset()
        if not keep:
            self._forget()
        self.pt.addPoint(center)
        if heading is None and tip is None:
            return
        mupp = self.canvas.mapUnitsPerPixel()
        if tip is None:
            length = 40 * mupp
            # The canvas may be rotated and the CRS north may differ from
            # true north; good enough for a visual hint.
            rad = math.radians(heading - self.canvas.rotation())
            tip = QgsPointXY(center.x() + length * math.sin(rad),
                             center.y() + length * math.cos(rad))
        ang = math.atan2(tip.x() - center.x(), tip.y() - center.y())
        head = 12 * mupp
        left = QgsPointXY(tip.x() - head * math.sin(ang - 0.45), tip.y() - head * math.cos(ang - 0.45))
        right = QgsPointXY(tip.x() - head * math.sin(ang + 0.45), tip.y() - head * math.cos(ang + 0.45))
        for p in (center, tip, left, tip, right):
            self.line.addPoint(p)

    def _reset(self):
        self.pt.reset(_POINT)
        self.line.reset(_LINE)

    def _forget(self):
        if self._last is not None:
            try:
                self.canvas.extentsChanged.disconnect(self._redraw)
            except TypeError:
                pass
            self._last = None

    def clear(self):
        self._forget()
        self._reset()

    def remove(self):
        self.clear()
        scene = self.canvas.scene()
        for rb in (self.pt, self.line):
            scene.removeItem(rb)


class PanoramaMapTool(QgsMapTool):
    # lat, lon, heading (-1 = not set)
    picked = pyqtSignal(float, float, float)

    def __init__(self, canvas, service):
        super().__init__(canvas)
        self.service = service      # "google" | "apple"
        self.canvas = canvas
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))
        self.drag = ViewMarker(canvas, "#ff8800")
        self._start = None          # map point
        self._start_px = None

    def _xform(self):
        return QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), _WGS84,
                                      QgsProject.instance())

    def canvasPressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self._cancel()
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._start = self.toMapCoordinates(event.pos())
        self._start_px = event.pos()
        self.drag.set_map(self._start, None)

    def canvasMoveEvent(self, event):
        if self._start is None:
            return
        if (event.pos() - self._start_px).manhattanLength() < _DRAG_THRESHOLD_PX:
            return
        end = self.toMapCoordinates(event.pos())
        self.drag.set_map(self._start, None, tip=end)
        xf = self._xform()
        a, b = xf.transform(self._start), xf.transform(end)
        from qgis.utils import iface
        iface.statusBarIface().showMessage(
            f"Viewing direction: {bearing(a.y(), a.x(), b.y(), b.x()):.0f}°", 2000)

    def canvasReleaseEvent(self, event):
        if self._start is None or event.button() != Qt.MouseButton.LeftButton:
            return
        xf = self._xform()
        a = xf.transform(self._start)
        heading = -1.0
        if (event.pos() - self._start_px).manhattanLength() >= _DRAG_THRESHOLD_PX:
            b = xf.transform(self.toMapCoordinates(event.pos()))
            heading = bearing(a.y(), a.x(), b.y(), b.x())
        self._start = None
        self.drag.clear()
        self.picked.emit(a.y(), a.x(), heading)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            if self._start is not None:
                self._cancel()
            else:
                self.canvas.unsetMapTool(self)
            event.accept()
            return
        event.ignore()

    def _cancel(self):
        self._start = None
        self.drag.clear()

    def deactivate(self):
        self._cancel()
        super().deactivate()

    def cleanup(self):
        self.drag.remove()
