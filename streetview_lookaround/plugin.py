"""Street View & Look Around – main plugin class."""

import os

from qgis.core import QgsApplication

try:
    from qgis.PyQt.QtGui import QAction          # Qt6
except ImportError:
    from qgis.PyQt.QtWidgets import QAction      # Qt5
from qgis.PyQt.QtGui import QIcon

from . import coverage, settings, urls, viewer
from .map_tool import PanoramaMapTool, ViewMarker

MENU = "&Street View && Look Around"
_ICONS = os.path.join(os.path.dirname(__file__), "icons")

TOOLS = {
    "google": ("google.svg", "Google Street View"),
    "apple": ("apple.svg", "Apple Look Around"),
}


class StreetViewLookAround:
    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.toolbar = None
        self.tools = {}
        self.tool_actions = {}
        self.act_settings = None
        self.marker = None
        self._leaving_after_pick = False

    def initGui(self):
        mw = self.iface.mainWindow()
        self.toolbar = self.iface.addToolBar("Street View & Look Around")
        self.toolbar.setObjectName("StreetViewLookAroundToolbar")
        self.marker = ViewMarker(self.canvas)

        for service, (icon, title) in TOOLS.items():
            act = QAction(QIcon(os.path.join(_ICONS, icon)), title, mw)
            act.setCheckable(True)
            act.setToolTip(f"{title}\nShows coverage. Click on the map to open the panorama, "
                           "click and drag to set the viewing direction.")
            tool = PanoramaMapTool(self.canvas, service)
            tool.setAction(act)
            tool.picked.connect(lambda lat, lon, h, s=service: self._picked(s, lat, lon, h))
            tool.activated.connect(lambda s=service: self._coverage_on(s))
            tool.deactivated.connect(lambda s=service: self._tool_left(s))
            act.triggered.connect(lambda checked, t=tool: self._toggle(t, checked))
            self.toolbar.addAction(act)
            self.iface.addPluginToMenu(MENU, act)
            self.tools[service] = tool
            self.tool_actions[service] = act

        self.act_settings = QAction(QgsApplication.getThemeIcon("/mActionOptions.svg"), "Settings…", mw)
        self.act_settings.triggered.connect(self._open_settings)
        self.iface.addPluginToMenu(MENU, self.act_settings)
        # Give the submenu in the Plugins menu the plugin icon.
        for a in self.iface.pluginMenu().actions():
            if a.menu() is not None and a.text() == MENU:
                a.setIcon(QIcon(os.path.join(_ICONS, "tool.svg")))

    def unload(self):
        for tool in self.tools.values():
            if self.canvas.mapTool() is tool:
                self.canvas.unsetMapTool(tool)
            tool.cleanup()
        for service in TOOLS:
            coverage.remove(service)
        for act in list(self.tool_actions.values()) + [self.act_settings]:
            self.iface.removePluginMenu(MENU, act)
        if self.toolbar:
            self.toolbar.deleteLater()
        if self.marker:
            self.marker.remove()
        self.canvas.refresh()

    # ------------------------------------------------------------------
    def _toggle(self, tool, checked):
        if checked:
            self.canvas.setMapTool(tool)
        else:
            self.canvas.unsetMapTool(tool)

    def _coverage_on(self, service):
        err = coverage.add(service)
        if err:
            self.iface.messageBar().pushWarning("Street View & Look Around", err)

    def _tool_left(self, service):
        # Leaving the tool (another map tool chosen) clears the direction
        # marker too, unless the plugin itself just left the tool after a
        # pick ("Keep the tool active" off): then the marker is the result.
        if not self._leaving_after_pick:
            self.marker.clear()
        coverage.remove(service)
        # Removing a layer does not always trigger a repaint right away
        # (the canvas keeps showing its cached image); force one.
        self.canvas.refresh()

    def _picked(self, service, lat, lon, heading):
        h = None if heading < 0 else heading
        pitch = settings.get("pitch")
        if service == "google":
            url = urls.google_url(lat, lon, h, pitch, settings.get("fov"))
        else:
            url = urls.apple_url(lat, lon, h, pitch, settings.get("apple_viewer"))
        if settings.get("show_marker"):
            self.marker.set_wgs84(lat, lon, h)
        viewer.open_url(url, settings.get("viewer"))
        if not settings.get("keep_tool_active"):
            self._leaving_after_pick = True
            try:
                self.canvas.unsetMapTool(self.tools[service])
            finally:
                self._leaving_after_pick = False

    def _open_settings(self):
        dlg = settings.SettingsDialog(self.iface.mainWindow())
        if dlg.exec() and not settings.get("show_marker"):
            self.marker.clear()
