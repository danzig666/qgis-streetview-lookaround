"""Street View & Look Around – QGIS plugin."""


def classFactory(iface):
    from .plugin import StreetViewLookAround
    return StreetViewLookAround(iface)
