# -*- coding: utf-8 -*-
"""
drink_advies.py -- drinkadvies vooraf voor één loper [2026-12-12, op verzoek van de auteur]

Invoer: lichaamsmaten, een GPX-bestand van het parcours, de starttijd en de
verwachte loopsnelheid. Het weer komt langs de route uit de Data Engine: de
verwachting voor een komende dag, het archief (ERA5) voor een dag in het
verleden, of een gekozen andere datum ("weer van").

Vraag: hoeveel moet deze loper minimaal drinken, per half uur, zodat volgens
HESTIA de hartreserve (CO_reserve) boven 0 blijft en de kerntemperatuur
(T_rect) onder 40,5 °C? De hartslag boven het maximum is een WAARSCHUWING,
geen eis (het hartmodel herstelt na inspanning te snel en is nog niet goed
getoetst; besluit van de auteur, 2026-12-12).

Werkwijze
- In HESTIA werkt drinken alleen door in het hartmodel (via het netto
  vochttekort), niet in het lichaamsmodel JOS-3. Per run wordt JOS-3 daarom
  één keer doorgerekend; daarna worden drinkschema's snel uitgeprobeerd in het
  hartmodel. Gevolg: drinken kan in het model een te hoge kerntemperatuur
  NIET oplossen. Dan is het advies tempo of starttijd aanpassen.
- 30 runs met wisselende aannames (weer ter plekke, zon/schaduw, wind,
  zweetsnelheid), zoals in de rest van de suite.
- Een drinkschema volgt het zweetverlies per half uur: niveau q betekent "per
  half uur zoveel drinken als een loper op kwantiel q van de runs zweet",
  begrensd op MAX_L_PER_UUR. Gezocht wordt de kleinste q waarbij minstens
  ZEKERHEID van de runs aan beide eisen voldoet.
- Overdrinken: het advies komt nooit boven het zweetverlies van het gekozen
  kwantiel. Ligt het boven wat een loper die weinig zweet (10e percentiel)
  verliest, dan zegt het rapport dat met nadruk (risico op hyponatriëmie).
- Zonder VO2max: de populatiewaarde van de suite (45 man, 38 vrouw), zoals in
  FIT · route. Hartslag-maximum zonder invoer: 208 - 0,7 x leeftijd (Tanaka).
- Constante snelheid (de opgegeven); bergop kost meer inspanning (ACSM).
  MODELKEUZE: in werkelijkheid lopen mensen bergop langzamer.

Dit is een modelschatting, geen medisch advies.
"""
from __future__ import annotations

import dataclasses
import math
import warnings
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd

import route_weer as rw
import fit_route as fr

T_RECT_GRENS = 40.5
CO_GRENS = 0.0
ZEKERHEID = 0.90            # fractie van de runs die aan de eisen moet voldoen
MAX_L_PER_UUR = 1.0         # wat de maag ongeveer kan verwerken (bovengrens advies)
BLOK_MIN = 30               # advies per half uur
NIVEAUS = np.round(np.arange(0.0, 1.0001, 0.05), 2)


@dataclass
class Loper:
    geslacht: str = "man"
    leeftijd: float = 40
    lengte_cm: float = 178
    gewicht_kg: float = 75
    kleding: str = "licht"
    hitte_gewend: bool = False
    vo2max: Optional[float] = None
    hr_rust: Optional[float] = None
    hr_max: Optional[float] = None
    code: str = "L01"


@dataclass
class Plan:
    gpx: str
    start_lokaal: str                     # "JJJJ-MM-DD UU:MM", lokale tijd op de startplek
    snelheid_kmh: float
    ondergrond: str = "verhard"
    weer_datum: Optional[str] = None      # weer van een andere dag (JJJJ-MM-DD), bv. een warme dag vorig jaar
    n_ensemble: int = 30
    seed: int = 42
    zekerheid: float = ZEKERHEID
    max_l_per_uur: float = MAX_L_PER_UUR
    max_tekort_pct: Optional[float] = 2.0  # richtlijn (ACSM): netto vochtverlies onder 2 % van het gewicht; None = uit
    cache: Optional[str] = None
    kaart: bool = True


# =============================================================================
# GPX -> tijdlijn
# =============================================================================
def lees_gpx(pad) -> pd.DataFrame:
    """Punten uit een GPX (track, anders route): lat, lon, hoogte, afstand vanaf de start (m)."""
    wortel = ET.parse(str(pad)).getroot()
    ns = wortel.tag.split("}")[0] + "}" if wortel.tag.startswith("{") else ""
    pt = wortel.findall(f".//{ns}trkpt") or wortel.findall(f".//{ns}rtept")
    if len(pt) < 2:
        raise ValueError("Het GPX-bestand heeft geen track- of routepunten.")
    lat = np.array([float(p.get("lat")) for p in pt])
    lon = np.array([float(p.get("lon")) for p in pt])
    ele = []
    for p in pt:
        e = p.find(f"{ns}ele")
        ele.append(float(e.text) if e is not None and e.text else np.nan)
    d = np.r_[0.0, [_hav(lat[i], lon[i], lat[i + 1], lon[i + 1]) for i in range(len(lat) - 1)]]
    return pd.DataFrame({"lat": lat, "lon": lon, "hoogte_abs_m": ele, "afstand_m": np.cumsum(d)})


def _hav(a1, o1, a2, o2) -> float:
    r = 6371000.0
    p1, p2 = math.radians(a1), math.radians(a2)
    dp, dl = p2 - p1, math.radians(o2 - o1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(min(1.0, h)))


def tijdlijn(gpx: pd.DataFrame, snelheid_kmh: float, stap_s: float = 5.0) -> pd.DataFrame:
    """Per-stapdata (zoals fit_lezer) bij een constante snelheid langs het parcours."""
    v = float(snelheid_kmh) / 3.6
    if v <= 0:
        raise ValueError("De verwachte snelheid moet groter dan 0 zijn.")
    tot = float(gpx["afstand_m"].iat[-1])
    t = np.arange(0.0, tot / v + stap_s, stap_s)
    a = np.minimum(t * v, tot)
    uit = pd.DataFrame({"t_s": t, "afstand_m": a})
    for k in ("lat", "lon", "hoogte_abs_m"):
        if gpx[k].notna().sum() >= 2:
            ok = gpx[k].notna()
            uit[k] = np.interp(a, gpx.loc[ok, "afstand_m"], gpx.loc[ok, k])
    uit["hartslag"] = np.nan
    return uit


# =============================================================================
# Weer: verwachting of archief
# =============================================================================
def _haal_kies(tz: str) -> Callable:
    """haal(lat, lon, tz, d0, d1): archief voor dagen in het verleden, de verwachting vanaf vandaag."""
    import Thermopoulos_Data_Engine as de
    vandaag = pd.Timestamp.now(tz=tz).normalize().tz_localize(None)

    def haal(lat, lon, tz_, d0, d1):
        if pd.Timestamp(d1) < vandaag:
            return rw._standaard_haal(lat, lon, tz_, d0, d1)
        dagen = int((pd.Timestamp(d1) - vandaag).days) + 1
        if dagen > 16:
            raise ValueError("De weersverwachting reikt hooguit 16 dagen vooruit. Kies bij 'weer van' een "
                             "vergelijkbare dag uit het verleden.")
        df = de.fetch_hourly_forecast(lat, lon, tz_, days=max(1, dagen))
        idx = pd.DatetimeIndex(df.index)
        naive = idx.tz_localize(None) if idx.tz is not None else idx
        sel = (naive >= pd.Timestamp(d0)) & (naive < pd.Timestamp(d1) + pd.Timedelta(days=1))
        return df.loc[sel], None
    return haal


# =============================================================================
# Rekenen
# =============================================================================
def _netto_snaps(snaps: list, zweet_g: np.ndarray, drink_g: np.ndarray) -> tuple:
    """Snaps met het netto vochttekort voor dit drinkschema; ook het hoogste tekort (g)."""
    netto, hoogst, uit = 0.0, 0.0, []
    for s, z, d in zip(snaps, zweet_g, drink_g):
        netto = max(0.0, netto + z - d)
        hoogst = max(hoogst, netto)
        uit.append(dataclasses.replace(s, weight_loss_g_s=netto / 1000.0))
    return uit, hoogst


def _blokken(n_min: int) -> np.ndarray:
    return np.arange(n_min) // BLOK_MIN


def drink_per_minuut(schema_l: np.ndarray, n_min: int) -> np.ndarray:
    """Liters per blok -> gram per minuut (gelijk verdeeld binnen het blok)."""
    b = _blokken(n_min)
    lengte = np.bincount(b, minlength=len(schema_l))
    return np.array([schema_l[k] * 1000.0 / lengte[k] for k in b])


def bereken(loper: Loper, plan: Plan, voortgang: Optional[Callable] = None,
            haal: Optional[Callable] = None, verwerk: Optional[Callable] = None) -> dict:
    import hestia_reconstructie as hr
    import jos3_leeftijd as jl
    zeg = voortgang or (lambda f, t: None)

    zeg(0.02, "parcours lezen")
    gpx = lees_gpx(plan.gpx)
    tz = rw.tijdzone(float(gpx["lat"].iat[0]), float(gpx["lon"].iat[0]), None) or "UTC"
    start_label = pd.Timestamp(plan.start_lokaal)
    start_weer = start_label if not plan.weer_datum else pd.Timestamp(
        f"{plan.weer_datum} {start_label.strftime('%H:%M')}")
    start_utc = start_weer.tz_localize(tz).tz_convert("UTC")
    data = tijdlijn(gpx, plan.snelheid_kmh)
    route = rw.route_per_minuut(data, start_utc)

    zeg(0.06, "weer langs de route")
    cache = Path(plan.cache) if plan.cache else None
    # de verwachting niet bewaren (die verandert); het archief wel
    verleden = start_weer.normalize() < pd.Timestamp.now(tz=tz).normalize().tz_localize(None)
    weer, cellen = rw.weer_langs_route(route, tz, fr.Opties().z0, cache if verleden else None,
                                       haal or _haal_kies(tz), verwerk,
                                       voortgang=lambda f, t: zeg(0.06 + 0.14 * f, t))

    ins = fr.inspanning(route, plan.ondergrond, True)
    p = hr.Persoon(geslacht=loper.geslacht, leeftijd=float(loper.leeftijd), lengte_cm=float(loper.lengte_cm),
                   gewicht_kg=float(loper.gewicht_kg), clo=fr._clo({"kleding": loper.kleding}), hitte_gewend=bool(loper.hitte_gewend), drank_ml=0.0,
                   hr_max=loper.hr_max or (208 - 0.7 * float(loper.leeftijd)), hr_rust=loper.hr_rust)
    vo2 = float(loper.vo2max) if loper.vo2max else (45.0 if p.sex == "male" else 38.0)
    vo2_bron = "ingevoerd" if loper.vo2max else "populatie (geen VO2max opgegeven)"

    met = ins["met"].to_numpy(dtype=float)
    v = ins["snelheid_ms"].to_numpy(dtype=float)
    w = weer[["T", "RH", "MRT", "wind_1_5m"]].reset_index(drop=True).astype(float)
    jl.set_person(vo2, p.leeftijd, p.sex, 1.0 if p.hitte_gewend else 0.0)
    trk = hr.trekkingen(plan.n_ensemble, plan.seed, p.hitte_gewend)
    runs = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        df_c, sn_c = hr._jos3_run(p, met, v, w, "B3", hr.Trekking(zweetfactor=0.8))
        for k, tr in enumerate(trk):
            d, sn = hr._jos3_run(p, met, v, w, "B3", tr)
            runs.append((d, sn))
            zeg(0.20 + 0.65 * (k + 1) / len(trk), f"HESTIA: run {k + 1}/{len(trk)}")

    n = len(met)
    nb = int(_blokken(n).max()) + 1
    zweet = np.array([np.diff(np.r_[0.0, d["zweet_g_cum"].to_numpy()]) for d, _ in runs])   # g/min per run
    zweet_c = np.diff(np.r_[0.0, df_c["zweet_g_cum"].to_numpy()])
    zweet_blok = np.array([np.bincount(_blokken(n), weights=z, minlength=nb) for z in zweet]) / 1000.0   # L
    lengte = np.bincount(_blokken(n), minlength=nb)
    cap = plan.max_l_per_uur * lengte / 60.0
    kern_max = np.array([float(d["t_rect"].max()) for d, _ in runs])

    grens_g = (plan.max_tekort_pct / 100.0 * p.gewicht_kg * 1000.0) if plan.max_tekort_pct else None

    def toets_run(r: int, schema_l: np.ndarray) -> tuple:
        """SNELLE toets: CVR over de JOS-3-run zonder drinken, met het netto tekort van dit schema.
        Kijkt niet naar de kern (die verandert sinds 2026-12-12 met het drinken mee)."""
        d, sn = runs[r]
        sn2, hoogst = _netto_snaps(sn, zweet[r], drink_per_minuut(schema_l, n))
        h = hr.hartslag(p, sn2, vo2)
        rm = float(h["co_reserve"].min())
        ok = rm > CO_GRENS and (grens_g is None or hoogst <= grens_g)
        return ok, rm, int((h["hr"] >= 0.98 * p.hr_max).sum()), hoogst / 1000.0 / p.gewicht_kg * 100.0

    # [2026-12-12] Het netto vochttekort werkt nu ook op de JOS-3-temperatuurregeling
    # (jos3_leeftijd, drempelverschuiving). Een drinkschema verandert dus de kern; de
    # echte toets rekent JOS-3 opnieuw door met dat schema. r = -1 is de centrale run.
    _cache = {}

    def herrun(r: int, schema_l: np.ndarray) -> tuple:
        sch = np.asarray(schema_l, dtype=float)
        key = (r, tuple(np.round(sch, 5)))
        if key not in _cache:
            if not sch.any():
                _cache[key] = (df_c, sn_c) if r < 0 else runs[r]
            else:
                tr = hr.Trekking(zweetfactor=0.8) if r < 0 else trk[r]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    _cache[key] = hr._jos3_run(p, met, v, w, "B3", tr,
                                               drink_g_per_min=drink_per_minuut(sch, n))
        return _cache[key]

    def toets_echt(r: int, schema_l: np.ndarray) -> tuple:
        """(voldoet, laagste reserve, minuten hartslag op max, hoogste netto tekort %, hoogste kern)."""
        d, sn = herrun(r, schema_l)
        h = hr.hartslag(p, sn, vo2)
        rm = float(h["co_reserve"].min())
        hoogst = float(d["netto_g_cum"].max())
        kern = float(d["t_rect"].max())
        ok = rm > CO_GRENS and kern < T_RECT_GRENS and (grens_g is None or hoogst <= grens_g)
        return ok, rm, int((h["hr"] >= 0.98 * p.hr_max).sum()), hoogst / 1000.0 / p.gewicht_kg * 100.0, kern

    # Per run: de kleinste fractie f van het eigen zweetverlies per half uur (begrensd op wat de maag kan)
    # waarmee die run aan de eisen voldoet. Nooit meer dan het eigen zweetverlies: geen overdrinken.
    # Eerst snel zoeken (CVR alleen), dan met een herberekening van JOS-3 controleren; faalt die,
    # dan verder halveren tussen die fractie en 1 met herberekeningen. Het snelle zoeken laat het
    # koelende effect van drinken op de kern weg, dus f kan iets aan de ruime kant liggen.
    zeg(0.87, "drinkschema zoeken")
    nr = len(runs)
    f_nodig = np.full(nr, np.nan)
    nul = [toets_echt(r, np.zeros(nb)) for r in range(nr)]
    for r in range(nr):
        if nul[r][0]:
            f_nodig[r] = 0.0
            continue
        vol = np.minimum(zweet_blok[r], cap)
        if not toets_echt(r, vol)[0]:
            continue                                   # ook maximaal drinken is niet genoeg
        lo, hi = 0.0, 1.0
        if toets_run(r, vol)[0]:
            for _ in range(7):                         # halveren: op ~1 % nauwkeurig
                mid = (lo + hi) / 2
                if toets_run(r, np.minimum(mid * zweet_blok[r], cap))[0]:
                    hi = mid
                else:
                    lo = mid
            if not toets_echt(r, np.minimum(hi * zweet_blok[r], cap))[0]:
                lo, hi = hi, 1.0
                for _ in range(5):
                    mid = (lo + hi) / 2
                    if toets_echt(r, np.minimum(mid * zweet_blok[r], cap))[0]:
                        hi = mid
                    else:
                        lo = mid
        else:
            # [2026-12-12, fix review] De snelle toets faalt bij maximaal drinken, de herberekening slaagt
            # (vlak bij de grens van de hartreserve: drinken koelt ook de kern). Voorheen bleef f dan op 1
            # staan (het hele zweetverlies drinken); nu halveren met herberekeningen tussen 0 en 1.
            for _ in range(6):
                mid = (lo + hi) / 2
                if toets_echt(r, np.minimum(mid * zweet_blok[r], cap))[0]:
                    hi = mid
                else:
                    lo = mid
        f_nodig[r] = hi
        zeg(0.87 + 0.1 * (r + 1) / nr, f"drinkschema run {r + 1}/{nr}")
    haalbaar = np.isfinite(f_nodig)
    schemas = np.array([np.minimum((f_nodig[r] if haalbaar[r] else 1.0) * zweet_blok[r], cap) for r in range(nr)])
    liters = schemas.sum(axis=1)
    status = ("niet_haalbaar" if haalbaar.mean() < plan.zekerheid else
              ("geen_drinken" if np.nanquantile(np.where(haalbaar, liters, np.nan), 0.9) < 0.05 else "advies"))
    frac_kern = float((kern_max >= T_RECT_GRENS).mean())          # zonder drinken
    # [2026-12-12] ook met het maximaal toegestane drinken te heet (uit de herberekeningen)
    frac_kern_vol = float(np.mean([toets_echt(r, np.minimum(zweet_blok[r], cap))[4] >= T_RECT_GRENS
                                   for r in range(nr)]))
    # het advies: per half uur de mediaan van de haalbare runs; bandbreedte P10-P90
    hs = schemas[haalbaar] if haalbaar.any() else schemas
    eind = np.median(hs, axis=0)
    band_l = (float(np.quantile(liters[haalbaar], 0.1)) if haalbaar.any() else np.nan,
              float(np.quantile(liters[haalbaar], 0.9)) if haalbaar.any() else np.nan)
    blok_lo, blok_hi = np.quantile(hs, 0.1, axis=0), np.quantile(hs, 0.9, axis=0)
    med_run = int(np.argmin(np.abs(np.where(haalbaar, liters, 1e9) - np.median(liters[haalbaar])))) \
        if haalbaar.any() else 0
    toets_med = toets_echt(med_run, schemas[med_run])
    # [2026-12-12, fix review] Dekking van het ADVIES zelf: elke run opnieuw doorgerekend met het
    # geadviseerde schema (de mediaan per half uur). fractie_haalbaar is iets anders: het aandeel runs dat
    # met een EIGEN schema binnen de grenzen kan blijven.
    advies_ok = np.array([toets_echt(r, eind)[0] for r in range(nr)]) if status == "advies" else np.zeros(nr, bool)
    r0 = np.array([x[1] for x in nul]); tekort0 = np.array([x[3] for x in nul])
    hrh_e = [toets_echt(r, schemas[r])[2] for r in np.where(haalbaar)[0][:10]] or [0]
    ok_e = haalbaar
    ok0 = np.array([x[0] for x in nul])
    tekort_e = np.array([toets_echt(r, schemas[r])[3] for r in np.where(haalbaar)[0][:10]] or [np.nan])
    res_e = np.array([toets_echt(r, schemas[r])[1] for r in np.where(haalbaar)[0][:10]] or [np.nan])
    q_gek = None

    # centrale run met en zonder het advies, voor de figuren
    h0 = hr.hartslag(p, _netto_snaps(sn_c, zweet_c, np.zeros(n))[0], vo2)
    df_c1, sn_c1 = herrun(-1, eind)                     # [2026-12-12] centrale run mét het advies
    h1 = hr.hartslag(p, sn_c1, vo2)
    kern_e = np.array([toets_echt(r, schemas[r])[4] for r in np.where(haalbaar)[0]] or [np.nan])
    band_kern = np.percentile(np.array([d["t_rect"].to_numpy() for d, _ in runs]), [2.5, 97.5], axis=0)

    lok = pd.DatetimeIndex(weer["tijd_lokaal"])
    if plan.weer_datum:   # klok van de geplande dag tonen
        lok = lok + (start_label.normalize() - start_weer.normalize())
    blok_tab = []
    afst = route["afstand_m"].to_numpy()
    for k in range(nb):
        sel = _blokken(n) == k
        i0, i1 = int(np.where(sel)[0][0]), int(np.where(sel)[0][-1])
        blok_tab.append({
            "van": lok[i0].strftime("%H:%M"), "tot": (lok[i1] + pd.Timedelta(minutes=1)).strftime("%H:%M"),
            "km_van": afst[i0] / 1000.0, "km_tot": afst[i1] / 1000.0,
            "WBGT_gem": float(weer["WBGT"].to_numpy()[sel].mean()),
            "zweet_p10": float(np.quantile(zweet_blok[:, k], 0.10)),
            "zweet_p50": float(np.quantile(zweet_blok[:, k], 0.50)),
            "zweet_p90": float(np.quantile(zweet_blok[:, k], 0.90)),
            "advies_l": float(eind[k]), "advies_p10": float(blok_lo[k]), "advies_p90": float(blok_hi[k]),
        })
    tab = pd.DataFrame(blok_tab)
    tot_p10 = float(np.quantile(zweet_blok.sum(axis=1), 0.10))
    g = {
        "soort": "drinkadvies", "code": loper.code, "loper": dataclasses.asdict(loper),
        "plan": dataclasses.asdict(plan), "tz": tz,
        "datum": start_label.strftime("%Y-%m-%d"), "start": start_label.strftime("%H:%M"),
        "eind": (lok[-1] + pd.Timedelta(minutes=1)).strftime("%H:%M"),
        "afstand_km": float(afst[-1]) / 1000.0, "duur_min": n,
        "weer_bron": ("verwachting" if not verleden else "archief (ERA5)")
        + (f", weer van {plan.weer_datum}" if plan.weer_datum else ""),
        "cellen": [{"lat": c.lat, "lon": c.lon, "minuten": c.minuten, "kustcorrectie": c.kustcorrectie}
                   for c in cellen],
        "vo2max": vo2, "vo2_bron": vo2_bron, "hr_max": float(p.hr_max),
        "status": status, "niveau": q_gek, "zekerheid": plan.zekerheid,
        "fractie_ok": float(ok_e.mean()), "fractie_ok_zonder": float(ok0.mean()),
        "fractie_kern_te_hoog": frac_kern,
        "fractie_kern_te_hoog_max_drinken": frac_kern_vol,
        "advies_totaal_l": float(eind.sum()) if status != "niet_haalbaar" else None,
        "advies_band_l": band_l, "fractie_haalbaar": float(haalbaar.mean()),
        "fractie_advies_ok": float(advies_ok.mean()),
        "zweet_totaal": {"p10": tot_p10, "p50": float(np.quantile(zweet_blok.sum(axis=1), 0.5)),
                         "p90": float(np.quantile(zweet_blok.sum(axis=1), 0.9))},
        "overdrink_waarschuwing": bool(status == "advies" and band_l[0] < 0.8 * eind.sum()),
        "hr_waarschuwing_min": int(np.median(hrh_e)),
        "max_tekort_pct": plan.max_tekort_pct,
        "tekort_zonder_mediaan": float(np.median(tekort0)), "tekort_advies_mediaan": float(np.median(tekort_e)),
        "tekort_advies_p90": float(np.quantile(tekort_e, 0.9)), "res_min_mediaan": float(np.median(res_e)),
        "res_min_zonder_mediaan": float(np.median(r0)),
        "kern_max": float(df_c["t_rect"].max()), "kern_max_hi": float(band_kern[1].max()),
        "kern_max_advies": float(df_c1["t_rect"].max()),
        "kern_max_advies_p90": float(np.nanquantile(kern_e, 0.9)) if np.isfinite(kern_e).any() else None,
        "blokken": tab,
        "tijdreeks": pd.DataFrame({
            "tijd_lokaal": lok, "lat": route["lat"].to_numpy(), "lon": route["lon"].to_numpy(),
            "afstand_m": afst, "met": met, "weer_T": weer["T"].to_numpy(), "weer_WBGT": weer["WBGT"].to_numpy(),
            "weer_bol": weer["T_globe"].to_numpy() if "T_globe" in weer else np.nan,
            "kern": df_c["t_rect"].to_numpy(), "kern_lo": band_kern[0], "kern_hi": band_kern[1],
            "kern_advies": df_c1["t_rect"].to_numpy(),
            "res_zonder": h0["co_reserve"].to_numpy(), "res_advies": h1["co_reserve"].to_numpy(),
            "hr_zonder": h0["hr"].to_numpy(), "hr_advies": h1["hr"].to_numpy(),
        }),
        "opties": {"kaart": plan.kaart, "kaartbron": "osm"},
    }
    zeg(1.0, "klaar")
    return g


# =============================================================================
# Figuren en rapport
# =============================================================================
def figuur_schema(g: dict, fig=None):
    tab = g["blokken"]
    fig = fig if fig is not None else fr._figuur(11, 5.2)
    a = fig.subplots(1, 1)
    x = np.arange(len(tab))
    a.fill_between(x, tab["zweet_p10"], tab["zweet_p90"], step="mid", color="#2a78d6", alpha=0.15,
                   label="zweten, 80 % van de runs")
    a.step(x, tab["zweet_p50"], where="mid", color="#2a78d6", lw=1.6, label="zweten, midden")
    if g["status"] != "niet_haalbaar":
        a.bar(x, tab["advies_l"], width=0.6, color="#1baf7a", label="drinkadvies (midden)",
              yerr=[tab["advies_l"] - tab["advies_p10"], tab["advies_p90"] - tab["advies_l"]],
              error_kw=dict(ecolor="#0b6b4a", capsize=3, lw=1))
        for i, vv in enumerate(tab["advies_l"]):
            if vv >= 0.05:
                a.text(i, vv + 0.01, f"{vv:.2f}".replace(".", ","), ha="center", va="bottom", fontsize=9)
    a.set_xticks(x)
    a.set_xticklabels([r["van"] for _, r in tab.iterrows()], rotation=45 if len(tab) > 10 else 0)
    a.set_ylabel("liter per half uur")
    a.set_title("Drinkadvies per half uur tegenover het zweetverlies (model)", pad=30)
    a.legend(fontsize=10, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.set_layout_engine("tight")
    return fig


def figuur_effect(g: dict, fig=None):
    import matplotlib.dates as mdates
    t = g["tijdreeks"]
    x = pd.DatetimeIndex(t["tijd_lokaal"])
    glad = lambda s: pd.Series(s).rolling(5, center=True, min_periods=1).mean().to_numpy()
    fig = fig if fig is not None else fr._figuur(11, 8)
    axs = fig.subplots(3, 1, sharex=True)
    a = axs[0]
    a.fill_between(x, t["kern_lo"], np.minimum(t["kern_hi"], 42.0), color="#eb6834", alpha=0.18,
                   label="95 % van de runs")
    a.plot(x, t["kern"], color="#888780", lw=1.6, label="zonder drinken (centrale run)")
    if "kern_advies" in t:
        a.plot(x, t["kern_advies"], color="#eb6834", lw=2, label="met het advies")
    a.axhline(T_RECT_GRENS, color="#d03b3b", lw=1.2, ls="--", label="grens 40,5 °C")
    a.set_ylabel("°C"); a.legend(fontsize=9, loc="upper left", ncol=4)
    a.set_title("Kerntemperatuur (band: 95 % van de runs zonder drinken)", loc="left", fontsize=12)
    a = axs[1]
    a.plot(x, glad(t["res_zonder"]), color="#888780", lw=1.6, label="zonder drinken")
    a.plot(x, glad(t["res_advies"]), color="#1baf7a", lw=2, label="met het advies")
    a.axhline(0, color="#d03b3b", lw=1.2)
    a.set_ylabel("L/min"); a.legend(fontsize=9, loc="upper right", ncol=2)
    a.set_title("Hartreserve (centrale run, 5 min gemiddeld)", loc="left", fontsize=12)
    a = axs[2]
    a.plot(x, glad(t["hr_zonder"]), color="#888780", lw=1.4, label="zonder drinken")
    a.plot(x, glad(t["hr_advies"]), color="#2a78d6", lw=1.8, label="met het advies")
    a.axhline(g["hr_max"], color="#d03b3b", lw=1, ls=":", label=f"maximum {g['hr_max']:.0f}")
    a.set_ylabel("/min"); a.legend(fontsize=9, loc="lower right", ncol=3)
    a.set_title("Hartslag (model; alleen als waarschuwing)", loc="left", fontsize=12)
    a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    a.set_xlabel(f"lokale tijd ({g['tz']})")
    fig.set_layout_engine("tight")
    return fig


def _kaart_g(g: dict, stam: str) -> dict:
    return {"tijdreeks": g["tijdreeks"], "datum": g["datum"], "start": g["start"], "eind": g["eind"],
            "stam": stam, "opties": g["opties"]}


def maak_rapport(g: dict, uitmap) -> dict:
    from docx import Document
    from docx.shared import Pt, Cm
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    uitmap = Path(uitmap); uitmap.mkdir(parents=True, exist_ok=True)
    stam = str(uitmap / f"Drinkadvies_{g['code']}_{g['datum']}_{g['start'].replace(':', '')}")
    figs = {}
    for naam, maak in (("schema", figuur_schema), ("effect", figuur_effect)):
        f = maak(g); FigureCanvasAgg(f); figs[naam] = stam + f"_{naam}.png"; f.savefig(figs[naam], dpi=130)
    try:
        kf = fr.figuur_kaart(_kaart_g(g, stam)); FigureCanvasAgg(kf)
        figs["kaart"] = stam + "_kaart.png"; kf.savefig(figs["kaart"], dpi=130)
    except Exception:
        pass
    _k = fr._k
    L = g["loper"]; P_ = g["plan"]; tab = g["blokken"]
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Cm(2.0)

    def P(t, i=False, b=False):
        r = doc.add_paragraph().add_run(t); r.italic = i; r.bold = b

    doc.add_heading(f"Drinkadvies {g['code']}: {g['datum']}, start {g['start']}", 0)
    P(f"Gemaakt met de HESTIA-PYROX-Klimatos-suite op {datetime.now():%d-%m-%Y %H:%M}. Dit is een "
      "modelschatting, geen medisch advies.", True)
    doc.add_heading("In het kort", 1)
    u = lambda mn: f"{mn // 60} u {mn % 60:02d} min"
    regels = [f"Parcours {_k(g['afstand_km'], 1)} km op {_k(P_['snelheid_kmh'], 1)} km/u: {u(g['duur_min'])}, "
              f"van {g['start']} tot {g['eind']}. Weer: {g['weer_bron']}."]
    if g["status"] == "geen_drinken":
        regels.append(f"Ook zonder drinken blijven de grenzen in {_k(100 * g['fractie_ok_zonder'], 0)} % van de runs "
                      "gehaald. Drink op dorst; meer is volgens het model niet nodig.")
    elif g["status"] == "advies":
        lo, hi = g["advies_band_l"]
        regels.append(f"Advies: minimaal ongeveer {_k(g['advies_totaal_l'], 1)} liter voor iemand die gemiddeld zweet, "
                      f"verdeeld per half uur zoals in de tabel. Wie weinig zweet heeft genoeg aan ongeveer "
                      f"{_k(lo, 1)} liter, wie veel zweet heeft er ongeveer {_k(hi, 1)} nodig (80 % van de runs). "
                      "Hoeveel jij zweet bepaal je door je voor en na een trainingsloop in vergelijkbaar weer te wegen.")
        grenzen = ("hartreserve (> 0) en kerntemperatuur (< 40,5 °C)"
                   + (f" en het netto vochttekort (≤ {_k(g['max_tekort_pct'], 0)} %)" if g.get("max_tekort_pct") else ""))
        regels.append(f"Met precies dit advies blijven {grenzen} binnen de grenzen in "
                      f"{_k(100 * g.get('fractie_advies_ok', float('nan')), 0)} % van de runs. De andere runs zijn vooral "
                      "die met veel zweten of warmer weer: zij hebben meer nodig, tot de bovenkant van de bandbreedte. "
                      f"Met een eigen, passend schema kan {_k(100 * g['fractie_haalbaar'], 0)} % van de runs binnen de "
                      f"grenzen blijven; zonder drinken {_k(100 * g['fractie_ok_zonder'], 0)} %. Netto vochttekort zonder "
                      f"drinken: {_k(g['tekort_zonder_mediaan'], 1)} % van het lichaamsgewicht.")
    else:
        oorzaak = ("de kerntemperatuur komt in te veel runs boven 40,5 °C, ook met het hoogst toegestane drinken"
                   if g.get("fractie_kern_te_hoog_max_drinken", g["fractie_kern_te_hoog"]) > 1 - g["zekerheid"] else
                   f"zelfs met het hoogst toegestane drinken ({_k(P_['max_l_per_uur'], 1)} liter per uur, nooit meer "
                   "dan er gezweet wordt) zakt de hartreserve in te veel runs onder nul of blijft het vochttekort "
                   "boven de grens")
        regels.append(f"NIET HAALBAAR MET DRINKEN: {oorzaak}. Advies: langzamer lopen, eerder (koeler) starten, "
                      "een korter parcours, of niet lopen.")
    hi_txt = (f"{_k(g['kern_max_hi'], 1)} °C" if g["kern_max_hi"] <= 41.5 else
              "boven 41,5 °C; het model laat de loper dan niet vertragen, dus hoger is geen zinvol getal")
    regels.append(f"Zweetverlies volgens het model: {_k(g['zweet_totaal']['p10'], 1)} tot "
                  f"{_k(g['zweet_totaal']['p90'], 1)} liter (80 % van de runs). Hoogste kerntemperatuur "
                  f"{_k(g['kern_max'], 1)} °C (95 % van de runs tot {hi_txt}); in "
                  f"{_k(100 * g['fractie_kern_te_hoog'], 0)} % van de runs boven 40,5 °C. Dat is zonder drinken"
                  + (f"; met het advies komt de kern in de centrale run tot {_k(g['kern_max_advies'], 1)} °C"
                     if g.get("kern_max_advies") is not None and g["status"] == "advies" else "")
                  + ". Een vochttekort verhoogt in het model de drempel voor zweten en huiddoorbloeding "
                  "(ongeveer 0,06 °C per procent tekort boven 1 %, alleen bij een warme huid), dus drinken "
                  "houdt de kern iets lager.")
    if g["hr_waarschuwing_min"]:
        regels.append(f"Waarschuwing hartslag: ook met het advies zit de model-hartslag ongeveer "
                      f"{g['hr_waarschuwing_min']} minuten op het maximum ({g['hr_max']:.0f}). Het hartmodel is "
                      "hierin nog niet goed getoetst; neem het als signaal om het tempo te matigen.")
    for r in regels:
        doc.add_paragraph(r, style="List Bullet")
    if g["status"] == "advies":
        P("Niet te veel drinken. Het advies is per run nooit meer dan wat die loper zweet. Maar wie weinig zweet en "
          f"toch de middenwaarde drinkt, drinkt meer dan hij verliest. Wie meer drinkt dan hij zweet, loopt risico "
          "op een te laag natriumgehalte in het bloed (hyponatriëmie), en dat kan levensgevaarlijk zijn. Drink dus "
          "niet meer dan nodig, neem bij lange inspanning zout of sportdrank, en stop met drinken als je je "
          "opgeblazen voelt of aankomt in gewicht. Weeg jezelf voor en na een trainingsloop in vergelijkbaar weer: "
          "het gewichtsverlies plus wat je dronk is jouw zweetverlies.", b=True)
    if figs.get("kaart"):
        doc.add_picture(figs["kaart"], width=Cm(16.5))
        P("Het parcours, gekleurd naar de WBGT die het model op dat moment verwacht.", True)

    doc.add_heading("Drinkschema per half uur", 1)
    kop = ["Tijd", "Km", "WBGT", "Zweten (midden)", "Drinken (midden)", "Weinig – veel zweten"]
    tb = doc.add_table(rows=1, cols=len(kop)); tb.style = "Light Grid Accent 1"
    for i, k in enumerate(kop):
        tb.rows[0].cells[i].text = k
    cum = 0.0
    for _, r in tab.iterrows():
        cum += r["advies_l"]
        c = tb.add_row().cells
        for i, vv in enumerate([f"{r['van']}–{r['tot']}", f"{_k(r['km_van'], 1)}–{_k(r['km_tot'], 1)}",
                                _k(r["WBGT_gem"], 1), f"{_k(r['zweet_p50'], 2)} l",
                                (f"{_k(r['advies_l'], 2)} l" if g["status"] != "niet_haalbaar" else "–"),
                                (f"{_k(r['advies_p10'], 2)} – {_k(r['advies_p90'], 2)} l"
                                 if g["status"] != "niet_haalbaar" else "–")]):
            c[i].text = vv
    doc.add_paragraph()
    doc.add_picture(figs["schema"], width=Cm(16.5))
    P("Figuur 1. Groen: het drinkadvies per half uur voor iemand die gemiddeld zweet; de streepjes lopen van weinig "
      "tot veel zweten (80 % van de runs). Blauw: het zweetverlies volgens het model (lijn: midden, vlak: "
      "80 % van de runs). Het advies volgt het zweetverlies: meer op de warme stukken.", True)

    doc.add_heading("Wat het advies doet", 1)
    P("Bij inspanning in de warmte moet het hart tegelijk de spieren en de huid van bloed voorzien. Door zweten "
      "neemt het bloedvolume af, waardoor het hart per slag minder pompt en de hartreserve kleiner wordt. Drinken "
      "vult dat aan. Een vochttekort verhoogt ook de temperatuur waarbij het lichaam gaat zweten en de huid "
      "doorbloedt; in het model is dat ongeveer 0,06 °C per procent tekort boven 1 %, alleen bij een warme huid. "
      "Drinken houdt de kern dus iets lager. Als de huid al zo nat is als ze kan worden (vochtige hitte), helpt "
      "dat in het model nauwelijks.")
    doc.add_picture(figs["effect"], width=Cm(16.5))
    P("Figuur 2. Boven: kerntemperatuur zonder drinken (grijs, met band) en met het advies (oranje). Midden: hartreserve zonder drinken (grijs) en met het advies "
      "(groen). Onder: hartslag, alleen als waarschuwing.", True)

    doc.add_heading("Hoe het berekend is", 1)
    P(f"Het parcours ({Path(P_['gpx']).name}) is bij een constante snelheid van {_k(P_['snelheid_kmh'], 1)} km/u "
      "doorgerekend; bergop kost dat meer inspanning (in werkelijkheid lopen de meeste mensen daar langzamer, dus "
      f"dit is aan de voorzichtige kant). Ondergrond: {P_['ondergrond']}. Het weer komt per minuut uit het "
      f"roostervak waar de loper dan is ({len(g['cellen'])} vakken).")
    P(f"Loper: {L['geslacht']}, {L['leeftijd']} jaar, {L['lengte_cm']} cm, {L['gewicht_kg']} kg, kleding "
      f"{L['kleding']}, {'wel' if L['hitte_gewend'] else 'niet'} aan warmte gewend. VO2max {_k(g['vo2max'], 1)} "
      f"({g['vo2_bron']}); maximale hartslag {g['hr_max']:.0f}.")
    P(f"Dezelfde loper is {P_['n_ensemble']} keer doorgerekend met kleine, toevallige verschuivingen in het weer ter "
      "plekke, zon of schaduw, de wind en de zweetsnelheid. Per run is gezocht hoeveel van het eigen zweetverlies "
      "(per half uur) die loper minimaal moet drinken om aan de eisen te voldoen: hartreserve steeds boven 0 en "
      f"kerntemperatuur steeds onder 40,5 °C (uit het model)"
      + (f", en het netto vochttekort nooit boven {_k(g['max_tekort_pct'], 0)} % van het lichaamsgewicht. Die laatste "
         "grens komt niet uit het model maar uit de richtlijn van de ACSM (voorkom meer dan 2 % gewichtsverlies door "
         "vochtverlies); zonder die grens laat het model soms een groot vochttekort toe, omdat de hartreserve dan nog "
         "net boven nul blijft." if g.get("max_tekort_pct") else ".") + " Het advies is de middelste van die runs, met "
      f"de bandbreedte van 80 % van de runs. Het advies wordt alleen gegeven als minstens {_k(100 * g['zekerheid'], 0)} % "
      f"van de runs met drinken binnen de grenzen kan blijven. Het advies komt nooit boven {_k(P_['max_l_per_uur'], 1)} "
      "liter per uur (wat de maag ongeveer kan verwerken), en per run nooit boven het eigen zweetverlies van die run.")
    P("Zonder opgegeven VO2max rekent het model met een gemiddelde waarde. Bij een fitte loper is het advies dan aan "
      "de ruime kant, bij een ongetrainde loper juist te krap. Een eigen VO2max, en vooral het eigen zweetverlies "
      "(wegen voor en na een trainingsloop), maken het advies veel nauwkeuriger.", True)
    pad = Path(stam + ".docx"); doc.save(pad)
    with pd.ExcelWriter(stam + ".xlsx") as xw:
        tab.to_excel(xw, sheet_name="Per_half_uur", index=False)
        g["tijdreeks"].to_excel(xw, sheet_name="Per_minuut", index=False)
    return {"rapport": str(pad), "excel": stam + ".xlsx", **figs}
