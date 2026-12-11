"""Coverage layers: Google Street View (raster XYZ) and Apple Look Around (vector tiles)."""

from qgis.core import (
    QgsDataSourceUri,
    QgsLineSymbol,
    QgsMessageLog,
    QgsProject,
    QgsRasterLayer,
    QgsVectorTileBasicRenderer,
    QgsVectorTileBasicRendererStyle,
    QgsVectorTileLayer,
)
from qgis.PyQt.QtGui import QColor

from . import urls

PROP = "streetview_lookaround/coverage"   # custom layer property: "google" | "apple"
LOG_TAG = "Street View & Look Around"

NAMES = {
    "google": "Google Street View coverage",
    "apple": "Apple Look Around coverage",
}

# lookmap's coverage_type values
_CAR, _TREKKER = 2, 3


def _line_geometry_type():
    try:
        from qgis.core import Qgis
        return Qgis.GeometryType.Line          # QGIS >= 3.30
    except AttributeError:
        from qgis.core import QgsWkbTypes
        return QgsWkbTypes.LineGeometry


def _xyz_uri(url, zmax, zmin=0):
    uri = QgsDataSourceUri()
    uri.setParam("type", "xyz")
    uri.setParam("url", url)
    uri.setParam("zmin", str(zmin))
    uri.setParam("zmax", str(zmax))
    return uri


def _google_layer():
    uri = _xyz_uri(urls.GOOGLE_COVERAGE_TILES, 18)
    uri.setParam("http-header:referer", "")
    layer = QgsRasterLayer(bytes(uri.encodedUri()).decode(), NAMES["google"], "wms")
    if layer.isValid():
        layer.setOpacity(0.85)
    return layer


# Apple: lookmap serves raster overview tiles up to z7 and vector tiles from
# z8 (its z3-4 vector tiles are ~15 MB each). Switch between them by scale.
_APPLE_SWITCH_SCALE = 2_500_000     # about zoom level 8


def _apple_overview_layer():
    uri = _xyz_uri(urls.APPLE_RASTER_TILES, 7, zmin=3)
    layer = QgsRasterLayer(bytes(uri.encodedUri()).decode(), NAMES["apple"] + " (overview)", "wms")
    if layer.isValid():
        layer.setOpacity(0.9)
        layer.setScaleBasedVisibility(True)
        layer.setMaximumScale(_APPLE_SWITCH_SCALE)     # hidden when zoomed in further
    return layer


def _apple_layer():
    uri = _xyz_uri(urls.APPLE_VECTOR_TILES, urls.APPLE_VECTOR_TILES_ZMAX, zmin=8)
    layer = QgsVectorTileLayer(bytes(uri.encodedUri()).decode(), NAMES["apple"])
    if not layer.isValid():
        return layer
    layer.setScaleBasedVisibility(True)
    layer.setMinimumScale(_APPLE_SWITCH_SCALE)         # hidden when zoomed out further
    gtype = _line_geometry_type()
    styles = []
    for label, expr, color, width in (
        ("Car", f'"coverage_type" = {_CAR}', "#00b84a", 0.7),
        ("Trekker (on foot)", f'"coverage_type" = {_TREKKER}', "#c040ff", 0.6),
        ("Other", f'"coverage_type" NOT IN ({_CAR}, {_TREKKER})', "#00b84a", 0.5),
    ):
        st = QgsVectorTileBasicRendererStyle(label, "panos", gtype)
        st.setFilterExpression(expr)
        sym = QgsLineSymbol.createSimple({"line_color": color, "line_width": str(width),
                                          "capstyle": "round", "joinstyle": "round"})
        sym.setColor(QColor(color))
        st.setSymbol(sym)
        styles.append(st)
    renderer = QgsVectorTileBasicRenderer()
    renderer.setStyles(styles)
    layer.setRenderer(renderer)
    layer.setOpacity(0.9)
    return layer


def find(kind):
    return [lyr for lyr in QgsProject.instance().mapLayers().values()
            if lyr.customProperty(PROP) == kind]


def add(kind):
    """Add the coverage layer(s) on top of the layer tree. Returns an error string or None."""
    if find(kind):
        return None
    layers = [_google_layer()] if kind == "google" else [_apple_overview_layer(), _apple_layer()]
    for layer in layers:
        if not layer.isValid():
            msg = f"{NAMES[kind]} could not be loaded."
            QgsMessageLog.logMessage(f"{msg} {layer.error().summary()}", LOG_TAG)
            return msg
    project = QgsProject.instance()
    for layer in layers:
        layer.setCustomProperty(PROP, kind)
        project.addMapLayer(layer, False)
        project.layerTreeRoot().insertLayer(0, layer)
    return None


def remove(kind):
    ids = [lyr.id() for lyr in find(kind)]
    if ids:
        QgsProject.instance().removeMapLayers(ids)
