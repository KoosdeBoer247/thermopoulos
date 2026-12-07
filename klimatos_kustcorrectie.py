# -*- coding: utf-8 -*-
"""
klimatos_kustcorrectie.py -- ERA5 land-sea correction for Klimatos: calibrate and transfer
=========================================================================================

[2026-12-07] Klimatos fetches ~75 years of hourly ERA5 per site. The full
land-sea correction of the Data Engine (era5_kustcorrectie.py) needs, per
hour, the temperatures of all ERA5 cells within 30 km; for 75 years that is
10,000-30,000 Open-Meteo units per site. This module computes the full
correction only for five seasons (the THALASSA calibration years 2018-2022)
and lays it over all years as a table. Design: "Ontwerp: ERA5-kustcorrectie
in Klimatos" (7 December 2026).

  1. Calibrate. For 2018-2022 the full correction is computed with
     era5_kustcorrectie.corrigeer_dataframe, including the rule of the
     climate zone (era5_zoneregels.json). Season: May-September in the
     north, November-March in the south (as calendar months of the same
     years), the whole year in the tropics (Koppen A).
  2. Table. The hourly correction is summarised (median) per combination of
     the causes of the coastal error:
       local hour        UTC + round(lon / 15), 0-23 (sun phase)
       wind              'zee' when the air crossed less than 2 km of land
                         (era5_kustcorrectie.land_tabel against the ERA5 wind
                         direction), 'land' otherwise, 'onbekend' without a
                         wind direction
       stable night      night (GHI <= 10 W/m2), cloud <= 30 % and wind
                         <= 2 m/s
       heat class        class of the local-day maximum of raw ERA5 against
                         fixed limits: the 50, 75, 90 and 97.5 % points of the
                         day maxima of the calibration seasons (5 classes)
     A cell with fewer than N_MIN hours falls back to a coarser key: first
     without stability, then without wind, then the heat class alone. Above
     the top limit the correction of the top class is used: no
     extrapolation.
  3. Transfer. Every hour of every year gets the correction of its cell.
     The heat classes have fixed limits in degrees, so a cooler past year
     falls more often in the lower classes, where the correction is small.
  4. Humidity. Water vapour is held fixed; relative humidity is recomputed
     at the corrected temperature (Magnus, as Klimatos' adjust_rh_for_uhi).

Target. The calibration steers ERA5 towards the land reference (land cells
within 30 km plus f_land), not towards a station: the land reference itself
can be off per zone (THALASSA run 1.14). The result reports the target and
the residual error of the zone on the warmest day (era5_zoneregels.json).

Cost: one calibration per site, about as much as one hindcast of five
seasons plus the one-off land-cell reference (cached). The table is cached
per site and rebuilt when the frozen model or the zone rules change.

Never raises from bouw_tabel_veilig(); without a table Klimatos keeps
uncorrected ERA5 and says so.
"""
from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import Callable, Dict, Optional

import numpy as np
import pandas as pd

import era5_kustcorrectie as ek

logger = logging.getLogger(__name__)

VERSIE = "2026-12-07"
KALIBRATIE_JAREN = (2018, 2019, 2020, 2021, 2022)
KWANTIELEN = (0.50, 0.75, 0.90, 0.975)
N_MIN = 15                     # hours per cell before falling back to a coarser key
ZEE_KM = 2.0                   # less land than this against the wind: sea air
STABIEL_BEWOLKING = 30.0       # %
STABIEL_WIND = 2.0             # m/s
NIVEAUS = (("uur", "wind", "stabiel", "klasse"), ("uur", "wind", "klasse"),
           ("uur", "klasse"), ("klasse",))


# ------------------------------------------------------------------ helpers
def seizoensmaanden(lat: float, lon: float) -> tuple:
    """Months of the calibration season: tropics (Koppen A) all year, north
    May-September, south November-March."""
    try:
        kl = ek._klimaatzone().koppen(lat, lon)
    except Exception:
        kl = None
    if kl and kl.startswith("A"):
        return tuple(range(1, 13))
    return (5, 6, 7, 8, 9) if lat >= 0 else (11, 12, 1, 2, 3)


def _utc(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return index.tz_convert("UTC") if index.tz is not None else index


def _vingerafdruk() -> str:
    """Changes when the frozen model, the zone rules or this method change."""
    h = hashlib.sha256()
    for p in (ek.PARAMS_FILE, ek.ZONEREGELS_FILE):
        h.update(Path(p).read_bytes())
    h.update(VERSIE.encode())
    h.update(json.dumps([KALIBRATIE_JAREN, KWANTIELEN, N_MIN, ZEE_KM]).encode())
    return h.hexdigest()[:16]


def omstandigheden(df: pd.DataFrame, lat: float, lon: float,
                   tabel_F: Optional[np.ndarray]) -> pd.DataFrame:
    """Causes of the coastal error per hour (see the module docstring), plus
    the local-day maximum of raw ERA5 (dagmax)."""
    idx = _utc(df.index)
    sv = int(np.round(lon / 15.0))
    lokaal = idx + pd.Timedelta(hours=sv)
    T = pd.Series(df["T_air_rural"].to_numpy(dtype=float), index=idx)
    dagmax = T.groupby(lokaal.date).transform("max").to_numpy()
    if "wind_direction_10m" in df.columns and tabel_F is not None:
        dd = df["wind_direction_10m"].to_numpy(dtype=float)
        i = np.nan_to_num(np.round(dd), nan=0.0).astype(int) % 360
        F = tabel_F[i]
        wind = np.where(~np.isfinite(dd), "onbekend", np.where(F < ZEE_KM, "zee", "land"))
    else:
        wind = np.full(len(df), "onbekend")
    zon = df["solar_radiation"].to_numpy(dtype=float)
    bew = df["cloud_cover"].to_numpy(dtype=float)
    w10 = df["wind_10m"].to_numpy(dtype=float)
    stabiel = (np.nan_to_num(zon, nan=0.0) <= ek.S["day_ghi_Wm2"]) & (bew <= STABIEL_BEWOLKING) \
        & (w10 <= STABIEL_WIND)
    return pd.DataFrame({"uur": lokaal.hour.to_numpy(), "wind": wind,
                         "stabiel": stabiel.astype(int), "dagmax": dagmax}, index=df.index)


def _klasse(dagmax: np.ndarray, grenzen) -> np.ndarray:
    return np.searchsorted(np.asarray(grenzen, dtype=float), dagmax, side="right")


def _blokken(maanden: pd.Index, mnd: tuple) -> list:
    """Masks of contiguous runs of season months (south: Jan-Mar and Nov-Dec
    of one calendar year are two runs)."""
    m = np.isin(maanden, mnd)
    uit, start = [], None
    for i, v in enumerate(m):
        if v and start is None:
            start = i
        if not v and start is not None:
            uit.append((start, i))
            start = None
    if start is not None:
        uit.append((start, len(m)))
    return uit


# ------------------------------------------------------------------ calibration
def kalibreer(lat: float, lon: float, ruw_per_jaar: Dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Full correction (era5_kustcorrectie.corrigeer_dataframe, with the zone
    rule) on the calibration seasons, with the causes per hour. Raises
    ek.ArchiefFout when the archive does not deliver."""
    mnd = seizoensmaanden(lat, lon)
    tabel_F = ek.land_tabel(lat, lon) if ek._globe() is not None else None
    delen = []
    for jaar in KALIBRATIE_JAREN:
        df = ruw_per_jaar.get(jaar)
        if df is None or df.empty:
            continue
        for a, b in _blokken(df.index.month, mnd):
            stuk = df.iloc[a:b]
            corr, info = ek.corrigeer_dataframe(stuk, lat, lon)
            m = str(info.get("melding", ""))
            if m.startswith("ERA5 land-sea correction not applied") and \
                    not (info.get("regel") or {}).get("geen_correctie"):
                raise ek.ArchiefFout(m)
            o = omstandigheden(stuk, lat, lon, tabel_F)
            o["correctie"] = corr.to_numpy()
            delen.append(o)
    if not delen:
        raise ek.ArchiefFout("no calibration year available")
    return pd.concat(delen)


def maak_tabel(kal: pd.DataFrame) -> dict:
    """Correction table (median per cell, with hour counts) from kalibreer()."""
    dm = kal.groupby(pd.Index(kal.index.date))["dagmax"].max()
    grenzen = [float(np.nanquantile(dm, q)) for q in KWANTIELEN]
    k = kal.assign(klasse=_klasse(kal["dagmax"].to_numpy(), grenzen))
    niveaus = []
    for sleutels in NIVEAUS:
        g = k.groupby(list(sleutels))["correctie"].agg(["median", "count"]).reset_index()
        niveaus.append(dict(sleutels=list(sleutels),
                            cellen=[[*(r[s] if s == "wind" else int(r[s]) for s in sleutels),
                                     float(r["median"]), int(r["count"])] for _, r in g.iterrows()]))
    return dict(grenzen=grenzen, niveaus=niveaus, n_uren=int(len(kal)),
                gemiddeld=float(kal["correctie"].mean()),
                hoogste_klasse=float(k.loc[k.klasse == len(grenzen), "correctie"].mean())
                if (k.klasse == len(grenzen)).any() else float("nan"))


def correctie_uit_tabel(df: pd.DataFrame, tabel: dict, lat: float, lon: float) -> pd.Series:
    """Correction (C) per hour of a raw ERA5 frame from the table."""
    if tabel is None or tabel.get("geen_correctie"):
        return pd.Series(0.0, index=df.index)
    tabel_F = ek.land_tabel(lat, lon) if (ek._globe() is not None
                                         and "wind_direction_10m" in df.columns) else None
    o = omstandigheden(df, lat, lon, tabel_F)
    o["klasse"] = _klasse(o["dagmax"].to_numpy(), tabel["grenzen"])
    waarde = np.full(len(o), np.nan)
    for niv in tabel["niveaus"]:
        sl = niv["sleutels"]
        opzoek = {tuple(c[:len(sl)]): c[len(sl)] for c in niv["cellen"] if c[len(sl) + 1] >= N_MIN}
        if not opzoek:
            continue
        kol = [o[s].to_numpy() for s in sl]
        sleutels = [tuple(x if s == "wind" else int(x) for s, x in zip(sl, rij)) for rij in zip(*kol)]
        v = np.array([opzoek.get(s, np.nan) for s in sleutels], dtype=float)
        leeg = ~np.isfinite(waarde)
        waarde[leeg] = v[leeg]
    T_ok = np.isfinite(df["T_air_rural"].to_numpy(dtype=float))
    return pd.Series(np.where(np.isfinite(waarde) & T_ok, waarde, 0.0), index=df.index)


def _es(t):
    t = np.asarray(t, dtype=float)
    return 6.112 * np.exp(17.67 * t / (t + 243.5))


def pas_toe(df: pd.DataFrame, corr: pd.Series, rh_floor: float = 1.0) -> pd.DataFrame:
    """T_air_rural + correction; RH recomputed with the water vapour held fixed."""
    uit = df.copy()
    c = corr.reindex(df.index).fillna(0.0).to_numpy()
    if not np.any(c != 0.0):
        return uit
    t0 = df["T_air_rural"].to_numpy(dtype=float)
    t1 = t0 + c
    uit["T_air_rural"] = t1
    if "RH" in df.columns:
        e = np.clip(df["RH"].to_numpy(dtype=float), 0, 100) / 100 * _es(t0)
        uit["RH"] = np.clip(100 * e / _es(t1), rh_floor, 100.0)
    return uit


# ------------------------------------------------------------------ table with cache
def _cache_pad(lat: float, lon: float) -> Path:
    return ek.cache_map() / f"klimatos_tabel_{lat:.3f}_{lon:.3f}.json"


def bouw_tabel(lat: float, lon: float, haal_jaar: Callable[[int], pd.DataFrame],
               ververs: bool = False) -> dict:
    """Table for a site, from the cache when the model and rules are
    unchanged; otherwise calibrated (haal_jaar(year) -> raw Klimatos frame).
    Raises ek.ArchiefFout when the archive does not deliver."""
    pad = _cache_pad(lat, lon)
    vinger = _vingerafdruk()
    if pad.exists() and not ververs:
        try:
            t = json.loads(pad.read_text(encoding="utf-8"))
            if t.get("vingerafdruk") == vinger:
                t["uit_cache"] = True
                return t
        except Exception:
            pass
    zi = ek._klimaatzone().zone(lat, lon)
    regel = ek.zoneregel_plek(zi.get("zone"), lat, lon)
    basis = dict(versie=VERSIE, vingerafdruk=vinger, lat=lat, lon=lon, zone=zi.get("zone"),
                 koppen=zi.get("koppen"), regel=regel, doel="landreferentie",
                 kalibratie_jaren=list(KALIBRATIE_JAREN),
                 seizoen=list(seizoensmaanden(lat, lon)),
                 gemaakt=pd.Timestamp.now().isoformat(timespec="seconds"))
    if regel.get("geen_correctie"):
        t = dict(basis, geen_correctie=True, grenzen=[], niveaus=[], n_uren=0)
    else:
        kal = kalibreer(lat, lon, {j: haal_jaar(j) for j in KALIBRATIE_JAREN})
        t = dict(basis, geen_correctie=False, **maak_tabel(kal))
    pad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pad.with_suffix(".tmp")
    tmp.write_text(json.dumps(t), encoding="utf-8")
    tmp.replace(pad)
    t["uit_cache"] = False
    return t


def beschrijving(tabel: Optional[dict], taal: str = "en") -> str:
    """One-paragraph description for the console, the metadata and reports."""
    if tabel is None:
        return ("ERA5 land-sea correction: not available for this run (no calibration); "
                "results use uncorrected ERA5.")
    r = tabel.get("regel") or {}
    zone = tabel.get("zone") or "unknown"
    rest = r.get("restfout_txx_C")
    if tabel.get("geen_correctie"):
        tekst = (f"ERA5 land-sea correction: climate zone {zone}: no correction (THALASSA found none "
                 "that helps).")
        if r.get("waarschuwing"):
            tekst += (f" WARNING: ERA5 is unreliable on the warmest day here (mean error about "
                      f"{rest:.1f} C on the THALASSA test stations).")
        return tekst
    tekst = (f"ERA5 land-sea correction (scenario): calibrated on {KALIBRATIE_JAREN[0]}-"
             f"{KALIBRATIE_JAREN[-1]} ({tabel.get('n_uren', 0)} hours) and transferred to all years "
             f"by sun phase, wind, night stability and heat class. Target: land reference (ERA5 land "
             f"cells within 30 km), not a station. Climate zone {zone}")
    if r.get("buiten_getoetst_bereik"):
        tekst += (f"; more than {r.get('alleen_kust_km', 10):g} km from the sea, outside the range "
                  "THALASSA tested: frozen model by day, no correction at night, untested here")
    elif rest is not None:
        tekst += (f"; residual error on the warmest day about {rest:.1f} C on the THALASSA test "
                  "stations (provisional)")
    else:
        tekst += "; zone not studied by THALASSA, correction untested here"
    return tekst + "."


def bouw_tabel_veilig(lat: float, lon: float, haal_jaar: Callable[[int], pd.DataFrame]) -> tuple:
    """bouw_tabel() that never raises: (table or None, message)."""
    try:
        t = bouw_tabel(lat, lon, haal_jaar)
        return t, beschrijving(t)
    except ek.ArchiefFout as e:
        return None, f"ERA5 land-sea correction not available: {e}. Results use uncorrected ERA5."
    except Exception as e:
        logger.exception("Klimatos land-sea calibration failed")
        return None, (f"ERA5 land-sea correction not available (error: {e}). "
                      "Results use uncorrected ERA5.")
