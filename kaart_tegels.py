# -*- coding: utf-8 -*-
"""
kaart_tegels.py -- een echte kaart onder een GPS-route [2026-12-11].

Haalt kaarttegels (standaard OpenStreetMap) op voor het gebied van een route,
plakt ze aan elkaar en geeft een beeld terug in Web-Mercator-meters, zodat
matplotlib de route er precies op kan tekenen. Tegels worden bewaard in een
cache-map, zodat een rapport opnieuw maken geen nieuwe aanvragen doet.

Gebruiksvoorwaarden: OpenStreetMap-tegels mogen voor licht, niet-commercieel
gebruik met een herkenbare User-Agent en met naamsvermelding
("© OpenStreetMap-bijdragers"); geen massaal downloaden. Per kaart zijn dat
hooguit enkele tientallen tegels, en die worden bewaard.

Zonder internet (of als de dienst weigert) geeft `kaart_beeld` None terug en
tekent de aanroeper de route zonder achtergrond.
"""
from __future__ import annotations

import io
import math
from pathlib import Path
from typing import Callable, Optional

import numpy as np

R = 6378137.0                      # Web-Mercator-straal (m)
TEGEL = 256                        # pixels per tegel

BRONNEN = {
    "osm": {"url": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
            "bron": "© OpenStreetMap-bijdragers", "max_zoom": 17},
    "opentopomap": {"url": "https://tile.opentopomap.org/{z}/{x}/{y}.png",
                    "bron": "© OpenStreetMap-bijdragers, SRTM | stijl © OpenTopoMap (CC-BY-SA)",
                    "max_zoom": 15},
}
USER_AGENT = ("Thermopoulos-HESTIA/2026 (niet-commercieel onderzoek naar hitteveiligheid; "
              "https://github.com/KoosdeBoer247/thermopoulos)")


# ---------------------------------------------------------------- omrekenen
def naar_mercator(lat, lon):
    """Graden -> Web-Mercator-meters (x, y)."""
    lat = np.clip(np.asarray(lat, dtype=float), -85.05, 85.05)
    lon = np.asarray(lon, dtype=float)
    x = R * np.radians(lon)
    y = R * np.log(np.tan(math.pi / 4 + np.radians(lat) / 2))
    return x, y


def tegel_van(lat: float, lon: float, z: int) -> tuple[float, float]:
    """Tegelcoördinaten (met fractie) voor zoomniveau z."""
    n = 2 ** z
    lat_r = math.radians(max(-85.05, min(85.05, lat)))
    xt = (lon + 180.0) / 360.0 * n
    yt = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return xt, yt


def tegel_rand_mercator(xt: int, yt: int, z: int) -> tuple[float, float, float, float]:
    """Linker-, rechter-, onder- en bovenrand van tegel (xt, yt) in mercator-meters."""
    n = 2 ** z
    breedte = 2 * math.pi * R / n
    x0 = -math.pi * R + xt * breedte
    y1 = math.pi * R - yt * breedte
    return x0, x0 + breedte, y1 - breedte, y1


def kies_zoom(lat_min, lat_max, lon_min, lon_max, max_px: int = 1400, max_zoom: int = 16) -> int:
    """Hoogste zoom waarbij het gebied in max_px pixels (breed en hoog) past."""
    for z in range(max_zoom, 1, -1):
        x0, y1 = tegel_van(lat_max, lon_min, z)
        x1, y0 = tegel_van(lat_min, lon_max, z)
        if (x1 - x0) * TEGEL <= max_px and (y0 - y1) * TEGEL <= max_px:
            return z
    return 2


# ---------------------------------------------------------------- ophalen
def _standaard_haal(url: str) -> bytes:
    import requests
    r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    r.raise_for_status()
    return r.content


def kaart_beeld(lat_min, lat_max, lon_min, lon_max, cache: Optional[Path] = None, bron: str = "osm",
                marge: float = 0.08, max_px: int = 1400,
                haal: Optional[Callable[[str], bytes]] = None) -> Optional[dict]:
    """Kaart voor een gebied. Geeft {'beeld': uint8-array, 'extent': (x0, x1, y0, y1) in mercator,
    'bron': naamsvermelding, 'zoom': z} of None als er geen tegels te krijgen zijn."""
    from PIL import Image
    info = BRONNEN.get(bron, BRONNEN["osm"])
    haal = haal or _standaard_haal
    dla = max(lat_max - lat_min, 0.005) * marge
    dlo = max(lon_max - lon_min, 0.005) * marge
    lat_min, lat_max, lon_min, lon_max = lat_min - dla, lat_max + dla, lon_min - dlo, lon_max + dlo
    z = kies_zoom(lat_min, lat_max, lon_min, lon_max, max_px, info["max_zoom"])
    xa, ya = tegel_van(lat_max, lon_min, z)
    xb, yb = tegel_van(lat_min, lon_max, z)
    xs = range(int(math.floor(xa)), int(math.floor(xb)) + 1)
    ys = range(int(math.floor(ya)), int(math.floor(yb)) + 1)
    if len(xs) * len(ys) > 64:                      # nooit massaal ophalen
        return None
    doek = Image.new("RGB", (len(xs) * TEGEL, len(ys) * TEGEL), (240, 240, 236))
    gelukt = 0
    for i, xt in enumerate(xs):
        for j, yt in enumerate(ys):
            pad = Path(cache) / bron / str(z) / str(xt) / f"{yt}.png" if cache else None
            try:
                if pad is not None and pad.exists():
                    data = pad.read_bytes()
                else:
                    data = haal(info["url"].format(z=z, x=xt, y=yt))
                    if pad is not None:
                        pad.parent.mkdir(parents=True, exist_ok=True)
                        pad.write_bytes(data)
                doek.paste(Image.open(io.BytesIO(data)).convert("RGB"), (i * TEGEL, j * TEGEL))
                gelukt += 1
            except Exception:
                continue
    if gelukt == 0:
        return None
    x0, _, _, y1 = tegel_rand_mercator(xs[0], ys[0], z)
    _, x1, y0, _ = tegel_rand_mercator(xs[-1], ys[-1], z)
    return {"beeld": np.asarray(doek), "extent": (x0, x1, y0, y1), "bron": info["bron"], "zoom": z,
            "volledig": gelukt == len(xs) * len(ys)}


def teken_achtergrond(ax, kaart: dict, xlim, ylim):
    """Kaart onder de assen (mercator), met naamsvermelding rechtsonder."""
    ax.imshow(kaart["beeld"], extent=kaart["extent"], origin="upper", zorder=0, interpolation="lanczos")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.text(0.995, 0.005, kaart["bron"], transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
            color="#333", bbox=dict(facecolor="white", alpha=0.75, lw=0, pad=1.5), zorder=10)
