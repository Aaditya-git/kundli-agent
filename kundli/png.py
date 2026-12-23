"""PNG export for sharing a kundli on WhatsApp and similar apps.

Python has no built-in SVG rasteriser, so this uses whichever converter the
machine already has: rsvg-convert, or a Chrome/Chromium browser in headless
mode. Nothing is installed or downloaded.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

_CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
)


def _find_chrome() -> str | None:
    for c in _CHROME_CANDIDATES:
        path = c if os.path.isabs(c) and os.path.exists(c) else shutil.which(c)
        if path:
            return path
    return None


def available() -> bool:
    return bool(shutil.which("rsvg-convert") or _find_chrome())


def _size(svg: str) -> tuple[int, int]:
    m = re.search(r'<svg[^>]*\swidth="(\d+)"[^>]*\sheight="(\d+)"', svg)
    if not m:
        raise ValueError("SVG has no width and height")
    return int(m.group(1)), int(m.group(2))


def svg_to_png(svg: str, out: str | Path, scale: float = 2.0) -> Path:
    """Render SVG text to a PNG file. Scale 2 gives a sharp image on phones."""
    out = Path(out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    w, h = _size(svg)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "kundli.svg"
        src.write_text(svg, encoding="utf-8")
        rsvg = shutil.which("rsvg-convert")
        if rsvg:
            subprocess.run([rsvg, "-z", str(scale), "-o", str(out), str(src)], check=True)
            return out
        chrome = _find_chrome()
        if not chrome:
            raise RuntimeError("PNG export needs rsvg-convert or Chrome/Chromium installed")
        page = Path(tmp) / "kundli.html"
        page.write_text(
            "<!doctype html><meta charset='utf-8'>"
            "<style>html,body{margin:0}</style>" + svg, encoding="utf-8")
        subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             f"--user-data-dir={Path(tmp) / 'profile'}",
             f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
             f"--screenshot={out}", page.as_uri()],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    if not out.exists():
        raise RuntimeError("the converter did not produce a PNG")
    return out
