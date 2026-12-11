"""URL builders for Google Street View and Apple Look Around."""

# Apple Look Around coverage + viewer by sk-zk (https://github.com/sk-zk/lookaround-map).
# The old host lookmap.eu.pythonanywhere.com now answers with HTTP 301 to this one.
LOOKMAP_BASE = "https://lookmap.skzk.dev/"
APPLE_VECTOR_TILES = "https://boskop.skzk.dev/vector/{z}/{x}/{y}/"
APPLE_VECTOR_TILES_ZMAX = 14
APPLE_RASTER_TILES = "https://boskop.skzk.dev/raster/{z}/{x}/{y}/"   # z3-7 overview

GOOGLE_COVERAGE_TILES = (
    "https://mts2.google.com/mapslt?lyrs=svv&x={x}&y={y}&z={z}"
    "&w=256&h=256&hl=en&style=40,18"
)


def google_url(lat, lon, heading=None, pitch=0, fov=90):
    url = (
        "https://www.google.com/maps/@?api=1&map_action=pano"
        f"&viewpoint={lat:.7f},{lon:.7f}"
    )
    if heading is not None:
        url += f"&heading={heading:.1f}"
    url += f"&pitch={pitch:g}&fov={fov:g}"
    return url


def apple_url(lat, lon, heading=None, pitch=0, viewer="lookmap"):
    """viewer: 'lookmap' (opens the panorama directly) or 'applemaps'."""
    if viewer == "applemaps":
        return f"https://maps.apple.com/?ll={lat:.7f},{lon:.7f}&z=19"
    frag = f"c=18/{lat:.6f}/{lon:.6f}&p={lat:.6f}/{lon:.6f}"
    if heading is not None:
        frag += f"&a={heading:.2f}/{pitch:.2f}"
    return LOOKMAP_BASE + "#" + frag
