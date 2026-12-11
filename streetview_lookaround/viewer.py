"""Opening panoramas outside QGIS: a tab-less browser app window, or the default browser."""

import os
import shutil
import subprocess
import sys
import webbrowser

from qgis.core import QgsMessageLog

LOG_TAG = "Street View & Look Around"


def _find_app_browser():
    cands = []
    if sys.platform.startswith("win"):
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                     os.environ.get("LOCALAPPDATA")):
            if base:
                cands += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                          os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    elif sys.platform == "darwin":
        cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    else:
        cands += [shutil.which(n) or "" for n in
                  ("google-chrome", "chromium", "chromium-browser", "microsoft-edge")]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def open_url(url, mode):
    """mode: 'app' (Edge/Chrome window without tabs) or 'browser'."""
    if mode == "app":
        exe = _find_app_browser()
        if exe:
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1100,750"], close_fds=True)
                return
            except OSError as exc:
                QgsMessageLog.logMessage(f"Could not start {exe}: {exc!r}", LOG_TAG)
    webbrowser.open(url)
