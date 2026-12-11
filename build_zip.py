"""Build streetview_lookaround.zip for 'Install from ZIP' in QGIS."""
import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
PLUGIN = "streetview_lookaround"

with zipfile.ZipFile(os.path.join(ROOT, PLUGIN + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for folder, _, files in os.walk(os.path.join(ROOT, PLUGIN)):
        if "__pycache__" in folder:
            continue
        for name in files:
            if name.endswith(".pyc"):
                continue
            path = os.path.join(folder, name)
            z.write(path, os.path.relpath(path, ROOT))
print("built", PLUGIN + ".zip")
