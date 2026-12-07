# -*- coding: utf-8 -*-
"""
klimaatzone.py -- climate zone of a location, shared by the Data Engine and Klimatos
====================================================================================

[2026-12-07] One module decides the climate zone of a location, so that the
ERA5 land-sea correction follows the same zone rules in the Data Engine
(HESTIA, PYROX) and in Klimatos. The rules are those of THALASSA
(github.com/KoosdeBoer247/THALASSA, analysis plan section 3):

  * the Koppen-Geiger class from the map of Beck et al. (2023), 1991-2020,
    0.1 degree (data/koppen_geiger_0p1.tif, CC BY 4.0, gloh2o.org/koppen);
    on a water pixel the nearest land pixel within 3 pixels;
  * a coastal site (sea within 10 km) inside one of the four boxes of the
    eastern-boundary upwelling coasts is zone 'Koude kust', whatever its
    Koppen class;
  * otherwise the zone follows the table KOPPEN_NAAR_ZONE.

The map, the table and the boxes are copied unchanged from THALASSA version
1.16 (thalassa_config.json). CHECKSUM_KAART is the SHA-256 of the map; the
map is checked against it when it is first read, and a different map gives
no zone (None) rather than a silently different one.

Never raises: without the map, without Pillow or for a location with no land
pixel nearby zone() returns None and the caller keeps its old behaviour.
"""
from __future__ import annotations

import hashlib
import logging
import math
from functools import lru_cache
from pathlib import Path
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent
KAART = HERE / "data" / "koppen_geiger_0p1.tif"
CHECKSUM_KAART = "59b749fe6711e72c720ff903044eb0efb4373524ee434740ed7384a0284c155b"
KUST_MAX_KM = 10.0             # THALASSA: coast = sea within 10 km

KOPPEN = {1: "Af", 2: "Am", 3: "Aw", 4: "BWh", 5: "BWk", 6: "BSh", 7: "BSk",
          8: "Csa", 9: "Csb", 10: "Csc", 11: "Cwa", 12: "Cwb", 13: "Cwc",
          14: "Cfa", 15: "Cfb", 16: "Cfc", 17: "Dsa", 18: "Dsb", 19: "Dsc",
          20: "Dsd", 21: "Dwa", 22: "Dwb", 23: "Dwc", 24: "Dwd", 25: "Dfa",
          26: "Dfb", 27: "Dfc", 28: "Dfd", 29: "ET", 30: "EF"}

KOPPEN_NAAR_ZONE = {
    "Af": "Tropen", "Am": "Tropen", "Aw": "Tropen",
    "Cfa": "Subtropen", "Cwa": "Subtropen",
    "Csa": "Mediterraan", "Csb": "Mediterraan", "Csc": "Mediterraan",
    "BWh": "Droog", "BWk": "Droog", "BSh": "Droog", "BSk": "Droog",
    "Cfb": "Gematigd", "Cfc": "Gematigd", "Cwb": "Gematigd", "Cwc": "Gematigd",
    "Dfa": "Gematigd", "Dfb": "Gematigd", "Dwa": "Gematigd", "Dwb": "Gematigd",
    "Dsa": "Gematigd", "Dsb": "Gematigd",
    "Dfc": "Arctisch", "Dfd": "Arctisch", "Dwc": "Arctisch", "Dwd": "Arctisch",
    "Dsc": "Arctisch", "Dsd": "Arctisch", "ET": "Arctisch", "EF": "Arctisch",
}

# Eastern-boundary upwelling coasts: lat_min, lat_max, lon_min, lon_max.
KOUDE_KUST_GEBIEDEN = {
    "California": (28.0, 42.0, -126.0, -116.0),
    "Humboldt (Peru-Chili)": (-36.0, -4.0, -82.0, -70.0),
    "Benguela": (-35.0, -15.0, 10.0, 20.0),
    "Canarias (NW-Afrika)": (19.0, 33.0, -19.0, -8.0),
}

# Zones that THALASSA tested. 'Arctisch' was not part of the study.
ONDERZOCHTE_ZONES = ("Tropen", "Subtropen", "Mediterraan", "Droog", "Koude kust", "Gematigd")


@lru_cache(maxsize=1)
def _kaart() -> Optional[np.ndarray]:
    """The Koppen map as an array (1800 x 3600), or None."""
    try:
        data = KAART.read_bytes()
    except OSError:
        logger.warning("Koppen map %s not found; no climate zone", KAART)
        return None
    if hashlib.sha256(data).hexdigest() != CHECKSUM_KAART:
        logger.warning("Koppen map %s has a different checksum; no climate zone", KAART)
        return None
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        return np.array(Image.open(KAART))
    except Exception as e:                       # Pillow missing or unreadable
        logger.warning("Koppen map could not be read (%s); no climate zone", e)
        return None


def koppen(lat: float, lon: float) -> Optional[str]:
    """Koppen-Geiger class at (lat, lon); on water the nearest land pixel
    within 3 pixels (as THALASSA). None without the map or land nearby."""
    a = _kaart()
    if a is None or not (np.isfinite(lat) and np.isfinite(lon)):
        return None
    h, w = a.shape[:2]
    r, c = int((90 - lat) / 180 * h), int((lon + 180) / 360 * w)
    rr = np.clip(np.arange(r - 3, r + 4), 0, h - 1)
    v = a[np.ix_(rr, np.arange(c - 3, c + 4) % w)]
    if v[3, 3] > 0:
        return KOPPEN.get(int(v[3, 3]))
    ii, jj = np.nonzero(v)
    if len(ii) == 0:
        return None
    k = np.argmin((ii - 3) ** 2 + (jj - 3) ** 2)
    return KOPPEN.get(int(v[ii[k], jj[k]]))


def zee_binnen(lat: float, lon: float, km: float = KUST_MAX_KM) -> Optional[bool]:
    """Is there ocean within `km` of the site (global-land-mask, 36 directions,
    1 km steps)? None without the mask."""
    try:
        from global_land_mask import globe
    except ImportError:
        return None
    ks = np.arange(0.0, km + 0.5, 1.0)
    b = np.radians(np.arange(0, 360, 10))
    la = lat + np.outer(np.cos(b), ks) / 111.2
    lo = lon + np.outer(np.sin(b), ks) / (111.2 * max(math.cos(math.radians(lat)), 0.01))
    lo = ((lo + 180.0) % 360.0) - 180.0
    la = np.clip(la, -89.99, 89.99)
    return bool(globe.is_ocean(la, lo).any())


def zone_van(koppen_klasse: Optional[str], lat: float, lon: float, kust: bool) -> Optional[str]:
    """THALASSA zone: a coastal site inside a cold-coast box is 'Koude kust';
    otherwise the zone follows the Koppen class (same as thalassa.geo.zone_van)."""
    if kust:
        for a, b, c, d in KOUDE_KUST_GEBIEDEN.values():
            if a <= lat <= b and c <= lon <= d:
                return "Koude kust"
    return KOPPEN_NAAR_ZONE.get(koppen_klasse) if koppen_klasse else None


def zone(lat: float, lon: float) -> dict:
    """Climate zone of a location: dict(zone, koppen, kust, onderzocht).
    zone None when it cannot be determined (no map, no land nearby)."""
    try:
        kl = koppen(lat, lon)
        kust = zee_binnen(lat, lon)
        z = zone_van(kl, lat, lon, bool(kust))
    except Exception as e:                       # never break a caller
        logger.warning("climate zone failed: %s", e)
        kl, kust, z = None, None, None
    return dict(zone=z, koppen=kl, kust=kust, onderzocht=z in ONDERZOCHTE_ZONES)
