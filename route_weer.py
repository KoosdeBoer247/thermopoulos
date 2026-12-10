# -*- coding: utf-8 -*-
"""
route_weer.py -- ERA5-weer langs een GPS-route, per minuut
==========================================================
[2026-12-10, verzoek van de auteur] Voor een loop van uren over tientallen
kilometers (bijv. een meerdaagse woestijnloop) is één weerbestand voor één
plek niet genoeg. Deze module haalt het ERA5-weer (hindcast) op voor elke
roostercel die de loper aandeed en geeft per minuut het weer van de cel waar
de loper op dat moment was.

Werkwijze
---------
1. Route per minuut (uit fit_lezer met met_gps=True): tijd (UTC), positie.
2. Roostercellen van 0,1 graad (ERA5-Land, de bron van temperatuur en vocht
   in era5_seamless). Per bezochte cel één aanvraag aan de Data Engine
   (fetch_historical_data, dezelfde bron en instellingen als elk ander
   hindcast-bestand van de suite) en dezelfde verwerking
   (process_weather_data: zonnestand, bolthermometer, MRT, WBGT met de
   natuurlijke natte bol, UTCI). Geen stadsklimaat (bevolking 0).
3. Kustcorrectie: alleen als er binnen 30 km water ligt (global-land-mask).
   Ligt er geen water binnen 30 km, dan is er niets te corrigeren (de
   correctie gaat over zee in de roostercel) en wordt de dure aanvraag van
   de landcellen overgeslagen. MODELKEUZE, vastgelegd in de uitvoer per cel.
4. Per minuut: de cel van de positie (dichtstbijzijnde roosterpunt) en de
   uurwaarden van die cel lineair naar de minuut. Bij een celgrens kan het
   weer dus een kleine sprong maken; er wordt niet tussen cellen gemengd.
   MODELKEUZE.
5. Elke cel wordt bewaard in een cachemap, zodat een tweede analyse van
   dezelfde loop geen nieuwe aanvragen doet.

Niet meegenomen: het hoogteverschil tussen de loper en de roostercel (Open-
Meteo corrigeert zelf naar de hoogte van het opgevraagde roosterpunt, niet
naar die van de loper), schaduw langs de route, de warmte van de grond
boven wat de bolthermometer via de zon al meeneemt.

Tijdzone: uit de GPS-positie (timezonefinder); lukt dat niet, dan de
afwijking die het horloge zelf opslaat.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd

RASTER_DEG = 0.10
WATER_STRAAL_KM = 30.0
Z0_STANDAARD = 0.03          # open terrein, kort gras / zand (Data Engine keuze 2)
CACHE_VERSIE = 1

#: Kolommen die per minuut worden doorgegeven (bron -> naam in de uitvoer)
KOLOMMEN = {
    "T_air_urban": "T", "RH_urban": "RH", "MRT": "MRT", "wind_10m": "wind_10m",
    "wind_1.5m": "wind_1_5m", "T_globe": "T_globe", "WBGT": "WBGT", "UTCI": "UTCI",
    "solar_radiation": "zon", "cloud_cover": "bewolking", "T_wetbulb_natural": "natte_bol",
    "coastal_correction_degrees": "kustcorrectie",
}


def cel_van(lat: float, lon: float, raster: float = RASTER_DEG) -> tuple:
    """Middelpunt van de roostercel (afgerond op `raster` graden)."""
    return (round(round(lat / raster) * raster, 4), round(round(lon / raster) * raster, 4))


def tijdzone(lat: float, lon: float, offset_uur: Optional[float] = None) -> str:
    try:
        from timezonefinder import TimezoneFinder
        tz = TimezoneFinder().timezone_at(lat=float(lat), lng=float(lon))
        if tz:
            return tz
    except Exception:
        pass
    h = int(round(offset_uur or 0))
    # Etc/GMT heeft het omgekeerde teken: Etc/GMT-1 = UTC+1
    return "UTC" if h == 0 else f"Etc/GMT{'-' if h > 0 else '+'}{abs(h)}"


def water_binnen(lat: float, lon: float, straal_km: float = WATER_STRAAL_KM) -> Optional[bool]:
    """True als er binnen straal_km water (zee) ligt volgens global-land-mask;
    None als het pakket ontbreekt (dan wordt de kustcorrectie niet overgeslagen)."""
    try:
        from global_land_mask import globe
    except ImportError:
        return None
    dlat = straal_km / 111.0
    dlon = straal_km / (111.0 * max(0.1, math.cos(math.radians(lat))))
    la, lo = np.meshgrid(np.linspace(lat - dlat, lat + dlat, 41),
                         np.linspace(lon - dlon, lon + dlon, 41), indexing="ij")
    binnen = ((la - lat) * 111.0) ** 2 + ((lo - lon) * 111.0 * math.cos(math.radians(lat))) ** 2 \
        <= straal_km ** 2
    return bool((~globe.is_land(la[binnen], lo[binnen])).any())


# -----------------------------------------------------------------------------
# Route per minuut
# -----------------------------------------------------------------------------
def route_per_minuut(data: pd.DataFrame, start_utc: pd.Timestamp) -> pd.DataFrame:
    """Per-secondedata van fit_lezer (met lat/lon) -> één rij per minuut vanaf
    de start: tijd_utc, lat, lon, hoogte_abs_m, afstand_m, snelheid_ms (uit de
    afgelegde afstand, dus 0 tijdens een pauze), hartslag (gemiddelde, leeg
    als er die minuut geen meting is), horloge_temp, n_metingen.

    Pauzes (horloge stilgezet, gaten in de registratie): positie en afstand
    blijven staan, de loper stond of zat dus stil."""
    if "lat" not in data or data["lat"].notna().sum() < 2:
        raise ValueError("Dit bestand heeft geen GPS-positie (lees met met_gps=True).")
    d = data.sort_values("t_s")
    n = int(d["t_s"].max() // 60) + 1
    rand = np.arange(n + 1) * 60.0                 # minuutgrenzen
    midden = rand[:-1] + 30.0

    def stap(kol):                                 # laatst bekende waarde (pauze = blijven staan)
        s = d[["t_s", kol]].dropna()
        if s.empty:
            return np.full(len(midden), np.nan)
        i = np.searchsorted(s["t_s"].to_numpy(), midden, side="right") - 1
        v = s[kol].to_numpy()[np.clip(i, 0, len(s) - 1)]
        return np.where(i >= 0, v, s[kol].iat[0])

    def lin(kol, x):
        s = d[["t_s", kol]].dropna()
        return np.interp(x, s["t_s"], s[kol]) if len(s) >= 2 else np.full(len(x), np.nan)

    uit = pd.DataFrame(index=pd.RangeIndex(n, name="minuut"))
    uit["tijd_utc"] = pd.Timestamp(start_utc) + pd.to_timedelta(midden, unit="s")
    uit["lat"], uit["lon"] = stap("lat"), stap("lon")
    if "afstand_m" in d and d["afstand_m"].notna().sum() >= 2:
        a = lin("afstand_m", rand)
        uit["afstand_m"] = a[1:]
        uit["snelheid_ms"] = np.clip(np.diff(a) / 60.0, 0, None)
        uit["snelheid_ms"], uit["snelheid_gecorrigeerd"] = _sprongen_weg(uit["snelheid_ms"])
    else:
        uit["afstand_m"] = np.nan
        uit["snelheid_ms"] = np.nan
        uit["snelheid_gecorrigeerd"] = False
    if "hoogte_abs_m" in d:
        uit["hoogte_abs_m"] = lin("hoogte_abs_m", midden)
    g = d.assign(minuut=(d["t_s"] // 60).astype(int)).groupby("minuut")
    for kol in ("hartslag", "horloge_temp", "cadans"):
        if kol in d:
            uit[kol] = g[kol].mean().reindex(uit.index)
    uit["n_metingen"] = g.size().reindex(uit.index).fillna(0).astype(int)
    return uit


SPRONG_MIN_MS = 3.5          # onder deze snelheid nooit een sprong
SPRONG_FACTOR = 2.5          # zoveel keer de mediaan van de omliggende minuten


def _sprongen_weg(v: pd.Series) -> tuple:
    """[2026-12-10] Losse sprongen in de afgelegde afstand (GPS-sprong, of het
    horloge dat bij stoppen een stuk afstand bijschrijft; gezien op de laatste
    minuut van de Sahara-dag 18-11: 316 m in één minuut bij hartslag 81).
    Een minuut boven SPRONG_MIN_MS die meer dan SPRONG_FACTOR keer zo snel is
    als de mediaan van de vijf minuten ervoor en erna (zonder die minuut zelf)
    wordt vervangen door die mediaan. MODELKEUZE. Geeft (snelheid, vlag)."""
    s = pd.Series(v, dtype=float).copy()
    vals = s.to_numpy()
    n = len(vals)
    ref = np.array([np.nanmedian(np.r_[vals[max(0, i - 5):i], vals[i + 1:i + 6]]) if n > 1 else np.nan
                    for i in range(n)])
    vlag = (vals > SPRONG_MIN_MS) & np.isfinite(ref) & (vals > SPRONG_FACTOR * np.maximum(ref, 0.3))
    s[vlag] = ref[vlag]
    return s, pd.Series(vlag, index=s.index)


# -----------------------------------------------------------------------------
# Weer per cel
# -----------------------------------------------------------------------------
@dataclass
class CelWeer:
    lat: float
    lon: float
    uren: pd.DataFrame                   # uurweer, index tz-aware (lokale tijd)
    kustcorrectie: str                   # 'overgeslagen: geen water binnen 30 km' | 'toegepast door de Data Engine' ...
    uit_cache: bool = False
    minuten: int = 0                     # aantal minuten van de route in deze cel


def _cachepad(cache: Path, lat, lon, d0, d1, z0) -> Path:
    return cache / f"cel_{lat:+.2f}_{lon:+.2f}_{d0}_{d1}_z{z0:g}_v{CACHE_VERSIE}.csv"


def _standaard_haal(lat, lon, tz, d0, d1, pogingen: int = 4):
    """Eén cel ophalen; een route doet veel aanvragen achter elkaar, dus een
    weggevallen verbinding krijgt een paar herkansingen (5, 15, 30 s)."""
    import time
    import Thermopoulos_Data_Engine as de
    for k in range(pogingen):
        try:
            return de.fetch_historical_data(lat, lon, tz, d0, d1)
        except Exception as fout:
            tekst = str(fout).lower()
            tijdelijk = any(w in tekst for w in ("connection", "timed out", "timeout", "reset", "429", "502",
                                                  "503", "504"))
            if not tijdelijk or k == pogingen - 1:
                raise
            time.sleep((5, 15, 30)[min(k, 2)])


def _standaard_verwerk(df, lat, lon, tz, kust_actief, z0):
    import Thermopoulos_Data_Engine as de
    return de.process_weather_data(df, {"population": 0}, lat, lon, tz, kust_actief, z0)


def haal_cel(lat: float, lon: float, tz: str, d0: str, d1: str, z0: float = Z0_STANDAARD,
             cache: Optional[Path] = None, haal: Optional[Callable] = None,
             verwerk: Optional[Callable] = None) -> CelWeer:
    haal = haal or _standaard_haal
    verwerk = verwerk or _standaard_verwerk
    pad = _cachepad(Path(cache), lat, lon, d0, d1, z0) if cache else None
    if pad is not None and pad.exists():
        df = pd.read_csv(pad, index_col=0)
        meta = json.loads(pad.with_suffix(".json").read_text(encoding="utf-8")) \
            if pad.with_suffix(".json").exists() else {}
        df.index = pd.to_datetime(df.index, utc=True).tz_convert(tz)
        return CelWeer(lat, lon, df, meta.get("kustcorrectie", "onbekend (cache)"), uit_cache=True)
    water = water_binnen(lat, lon)
    kust_actief = water is not False
    df, _ = haal(lat, lon, tz, d0, d1)
    df = verwerk(df, lat, lon, tz, kust_actief, z0)
    if not kust_actief:
        tekst = f"overgeslagen: geen water binnen {WATER_STRAAL_KM:g} km"
    elif "coastal_correction_applied" in df and bool(pd.Series(df["coastal_correction_applied"]).any()):
        tekst = "toegepast door de Data Engine (water binnen 30 km)"
    else:
        tekst = "aangeboden aan de Data Engine, niet toegepast"
    if pad is not None:
        pad.parent.mkdir(parents=True, exist_ok=True)
        bewaar = df[[c for c in KOLOMMEN if c in df.columns]].copy()
        bewaar.index = bewaar.index.tz_convert("UTC")
        bewaar.to_csv(pad)
        pad.with_suffix(".json").write_text(json.dumps({"kustcorrectie": tekst, "z0": z0,
                                                        "tz": tz}), encoding="utf-8")
    return CelWeer(lat, lon, df, tekst)


def weer_langs_route(route: pd.DataFrame, tz: str, z0: float = Z0_STANDAARD,
                     cache: Optional[Path] = None, haal: Optional[Callable] = None,
                     verwerk: Optional[Callable] = None,
                     voortgang: Optional[Callable] = None) -> tuple:
    """route: uitvoer van route_per_minuut. Geeft (weer per minuut, lijst CelWeer).

    Weer per minuut: kolommen uit KOLOMMEN (T, RH, MRT, wind_1_5m, T_globe,
    WBGT, UTCI, zon, ...), plus cel_lat, cel_lon en tijd_lokaal."""
    lokaal = pd.DatetimeIndex(route["tijd_utc"]).tz_convert(tz)
    d0 = lokaal.min().strftime("%Y-%m-%d")
    d1 = lokaal.max().strftime("%Y-%m-%d")
    cellen_r = [cel_van(a, b) for a, b in zip(route["lat"], route["lon"])]
    uniek = list(dict.fromkeys(cellen_r))
    cellen = {}
    for k, (la, lo) in enumerate(uniek, 1):
        if voortgang:
            voortgang(k / len(uniek), f"weer cel {k}/{len(uniek)} ({la:.2f}, {lo:.2f})")
        cellen[(la, lo)] = haal_cel(la, lo, tz, d0, d1, z0, cache, haal, verwerk)
    x = lokaal.tz_convert("UTC").asi8 / 1e9
    uit = pd.DataFrame(index=route.index)
    uit["tijd_lokaal"] = lokaal.tz_localize(None)
    uit["cel_lat"] = [c[0] for c in cellen_r]
    uit["cel_lon"] = [c[1] for c in cellen_r]
    for bron, naam in KOLOMMEN.items():
        uit[naam] = np.nan
    for (la, lo), cw in cellen.items():
        sel = np.array([c == (la, lo) for c in cellen_r])
        cw.minuten = int(sel.sum())
        u = cw.uren.sort_index()
        xu = u.index.tz_convert("UTC").asi8 / 1e9
        if x[sel].min() < xu.min() or x[sel].max() > xu.max():
            raise ValueError(f"Het weer van cel ({la:.2f}, {lo:.2f}) dekt de loop niet volledig.")
        for bron, naam in KOLOMMEN.items():
            if bron in u.columns:
                uit.loc[sel, naam] = np.interp(x[sel], xu, u[bron].astype(float).to_numpy())
    return uit, list(cellen.values())
