# -*- coding: utf-8 -*-
"""
fit_route.py -- een aangeleverde loop (FIT met GPS) narekenen met het weer langs de route
=========================================================================================
[2026-12-10, verzoek van de auteur] Voor lange lopen over een route, zoals de
driedaagse Sahara-loop van een Thermo Clinic-deelnemer: het horloge levert
positie, snelheid, hoogte, hartslag en de temperatuur van het horloge; de
suite haalt per minuut het ERA5-weer op de plek waar de loper was
(route_weer.py) en rekent de loop na met HESTIA (hestia_reconstructie, modus
B: de gemeten inspanning, geen pacingwet).

Anders dan fit_loop.py (één weerbestand, alleen het langste loopstuk, voor
clinics met CORE-sensor):
  * de hele registratie, inclusief wandelen, stilstaan en pauzes;
  * het weer van de roostercel waar de loper op dat moment was;
  * inspanning uit de afgelegde afstand per minuut, met (keuze) een
    hellingterm en een factor voor de ondergrond;
  * de vergelijking met de meting is de hartslag (en, als er een CORE-
    sensor was, de kerntemperatuur); de horlogetemperatuur wordt naast de
    lucht- en bolthermometertemperatuur gezet, ter uitleg, niet als meting
    van de luchttemperatuur.

Inspanning (MODELKEUZES, voor de auteur ter beoordeling):
  * vlak: inspanning_uit_fit.met_uit_snelheid (Daniels & Gilbert boven
    1,8 m/s, ACSM-loopformule 0,3-1,8 m/s, 1,5 MET bij stilstaan);
  * helling (aan/uit, standaard aan): ACSM-hellingterm, alleen bergop:
    + 1,8 x v x helling (wandelen) of + 0,9 x v x helling (hardlopen),
    v in m/min, VO2 in mL/kg/min; hoogte uit het horloge, gladgestreken over
    5 min, helling begrensd op 15 %;
  * ondergrond: de inspanning boven 1,5 MET maal een factor (verhard 1,0;
    pad 1,1; zand 1,2 zoals de clinic in Soestduinen liet zien; mul zand
    1,5). In de literatuur kost zand 1,2 tot ruim 2 keer zoveel (Lejeune
    1998; Zamparo 1992); het weer laat dat niet zien, de hartslag wel.

Gebruik: via de grafische UI (fit_analyse_ui.py, kaart "FIT · ROUTE" op het
startscherm) of
    import fit_route; g = fit_route.analyseer("loop.fit", persoon, "uitmap")
"""
from __future__ import annotations

import math
import warnings
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd

ONDERGROND = {"verhard": 1.0, "pad": 1.1, "zand": 1.2, "mul zand": 1.5}
HELLING_MAX = 0.15
HELLING_VENSTER_MIN = 5
WANDEL_MS, LOOP_MS, MET_STIL = 0.3, 1.8, 1.5
GRENZEN_KERN = (38.5, 39.5, 40.5)

# [2026-12-11] zones voor de staafjes "tijd in hitte"
# WBGT: vlaggen van ACSM voor wegwedstrijden (Armstrong e.a. 2007), zoals elders in de suite (zwart vanaf 28)
WBGT_ZONES = ((-99, 18, "groen: onder 18 °C", "#1baf7a"), (18, 23, "geel: 18–23 °C", "#e6a700"),
              (23, 28, "rood: 23–28 °C", "#d03b3b"), (28, 99, "zwart: 28 °C en hoger", "#2c2c2a"))
# kern (model, centrale run)
KERN_ZONES = ((-99, 38.0, "onder 38,0 °C", "#9fd4c0"), (38.0, 38.5, "38,0–38,5 °C", "#e6a700"),
              (38.5, 39.5, "38,5–39,5 °C", "#eb6834"), (39.5, 99, "39,5 °C en hoger", "#d03b3b"))


def zone_minuten(reeks: pd.Series, zones) -> list:
    """Minuten per zone (onder- en bovengrens: ondergrens telt mee)."""
    v = pd.Series(reeks, dtype=float)
    return [int(((v >= lo) & (v < hi)).sum()) for lo, hi, _, _ in zones]


def vocht_per_uur(g: dict) -> pd.DataFrame:
    """[2026-12-11] Zweetverlies (model) en drinken per klokuur, in liter; netto tekort cumulatief in %.
    Drinken wordt gelijk over de etappe verdeeld, zoals de CVR-module het rekent."""
    t = g["tijdreeks"]
    kg = float(g["persoon"]["gewicht_kg"])
    zweet_l = np.clip(np.diff(np.r_[0.0, t["model_vocht_pct"].to_numpy()]), 0, None) * kg / 100.0
    drank_l = float(g["persoon"].get("drank_ml") or 0.0) / 1000.0
    per_min_drink = drank_l / max(len(t), 1)
    d = pd.DataFrame({"zweet_l": zweet_l, "drink_l": per_min_drink},
                     index=pd.DatetimeIndex(t["tijd_lokaal"]))
    uur = d.resample("1h").sum()
    uur["minuten"] = d["zweet_l"].resample("1h").count()
    cum = (d["zweet_l"] - d["drink_l"]).cumsum() / kg * 100.0
    uur["netto_pct_eind"] = cum.resample("1h").last().clip(lower=0.0)   # een overschot telt niet als tekort
    return uur



@dataclass
class Opties:
    z0: float = 0.03                 # ruwheid voor de wind op 1,5 m (open terrein, zand)
    ondergrond: str = "verhard"
    helling: bool = True
    n_ensemble: int = 30
    seed: int = 42
    varianten: tuple = ("B3",)
    cache: Optional[str] = None      # cachemap voor het weer per cel
    kaart: bool = True               # [2026-12-11] echte kaart onder de route (tegels van internet, bewaard)
    kaartbron: str = "osm"           # "osm" of "opentopomap"


# -----------------------------------------------------------------------------
# Inspanning
# -----------------------------------------------------------------------------
def inspanning(route: pd.DataFrame, ondergrond: str = "verhard", helling: bool = True) -> pd.DataFrame:
    """MET per minuut uit snelheid (afgelegde afstand) en, als gekozen, helling."""
    import inspanning_uit_fit as iuf
    v = route["snelheid_ms"].fillna(0.0).to_numpy(dtype=float)
    met = np.array([iuf.met_uit_snelheid(x) for x in v])
    hel = np.zeros(len(v))
    if helling and "hoogte_abs_m" in route and route["hoogte_abs_m"].notna().sum() > 5:
        h = route["hoogte_abs_m"].interpolate(limit_direction="both").rolling(
            HELLING_VENSTER_MIN, center=True, min_periods=1).mean().to_numpy()
        dh = np.gradient(h)
        dx = np.maximum(v * 60.0, 1e-9)
        hel = np.where(v * 60.0 > 20.0, np.clip(dh / dx, -HELLING_MAX, HELLING_MAX), 0.0)
        vm = v * 60.0
        extra = np.where(v >= LOOP_MS, 0.9, np.where(v >= WANDEL_MS, 1.8, 0.0)) * vm * np.maximum(hel, 0)
        met = met + extra / 3.5
    f = ONDERGROND.get(ondergrond, 1.0)
    met = np.where(v >= WANDEL_MS, MET_STIL + f * (met - MET_STIL), met)
    return pd.DataFrame({"snelheid_ms": v, "met": met, "helling": hel}, index=route.index)


def vo2max_uit_route(route: pd.DataFrame, met: np.ndarray, leeftijd: float,
                     hr_max: Optional[float], hr_rust: Optional[float]) -> tuple:
    """VO2max uit hartslag en inspanning (Swain 1994: %HRR ~ %VO2R) over de
    minuten waarin stabiel hardgelopen werd, minuut 10-90 van de registratie.
    Geeft (waarde of None, toelichting)."""
    hmax = float(hr_max) if hr_max else 208.0 - 0.7 * leeftijd
    hr = route["hartslag"] if "hartslag" in route else pd.Series(np.nan, index=route.index)
    if hr_rust:
        hrust = float(hr_rust)
    else:
        hrust = float(hr.rolling(3, min_periods=2).mean().min()) if hr.notna().sum() > 3 else 60.0
    v = route["snelheid_ms"].to_numpy()
    stabiel = pd.Series(v).rolling(5, center=True, min_periods=3).std().to_numpy()
    sel = (np.arange(len(v)) >= 10) & (np.arange(len(v)) < 90) & (v >= LOOP_MS) & \
          (stabiel < 0.3) & hr.notna().to_numpy()
    if sel.sum() < 10:
        return None, "te weinig minuten stabiel hardlopen met hartslag (minuut 10-90)"
    pct = (hr.to_numpy()[sel] - hrust) / (hmax - hrust)
    vo2 = met[sel] * 3.5
    ok = (pct > 0.3) & (pct < 0.95)
    if ok.sum() < 10:
        return None, "hartslagreserve buiten 30-95 % in de geschikte minuten"
    est = 3.5 + (vo2[ok] - 3.5) / pct[ok]
    return float(np.median(est)), (f"mediaan over {int(ok.sum())} minuten; HRmax {hmax:.0f}, "
                                   f"rust {hrust:.0f} /min; de inspanning bevat de keuzes voor "
                                   "helling en ondergrond, en hitte drijft de hartslag op, "
                                   "dus eerder een onderschatting")


# -----------------------------------------------------------------------------
# Analyse
# -----------------------------------------------------------------------------
def _clo(persoon: dict) -> float:
    from hestia_reconstructie import KLEDING_CLO
    if persoon.get("clo") not in (None, ""):
        return float(persoon["clo"])
    return KLEDING_CLO.get(persoon.get("kleding", "licht"), 0.2)


def analyseer(fit_pad, persoon: dict, uitmap, opties: Optional[Opties] = None,
              haal: Optional[Callable] = None, verwerk: Optional[Callable] = None,
              voortgang: Optional[Callable] = None) -> dict:
    """Analyseer één FIT-bestand. persoon: code, geslacht, leeftijd, lengte_cm,
    gewicht_kg, kleding of clo, hitte_gewend; optioneel vo2max, hr_max,
    hr_rust, drank_ml. Geeft een dict met alles voor figuren, Excel en rapport."""
    import fit_lezer as fl
    import route_weer as rw
    import hestia_reconstructie as hr

    o = opties or Opties()
    uitmap = Path(uitmap)
    uitmap.mkdir(parents=True, exist_ok=True)
    code = "".join(c for c in str(persoon.get("code", "L01")) if c.isalnum() or c in "-_") or "L01"
    zeg = voortgang or (lambda f, t: None)

    zeg(0.02, "FIT-bestand lezen")
    rit = fl.lees_fit(fit_pad, code, met_gps=True)
    if not rit.meta.get("gps_overgenomen"):
        raise ValueError("Dit FIT-bestand bevat geen GPS-positie; gebruik dan fit_loop (één weerbestand).")
    start_utc = pd.Timestamp(rit.meta["start_utc"], tz="UTC")
    route = rw.route_per_minuut(rit.data, start_utc)
    tz = rw.tijdzone(route["lat"].iat[0], route["lon"].iat[0], rit.meta.get("utc_offset_uur"))

    zeg(0.05, "weer langs de route ophalen")
    cache = Path(o.cache) if o.cache else uitmap / "weer_cache"
    weer, cellen = rw.weer_langs_route(route, tz, o.z0, cache, haal, verwerk,
                                       voortgang=lambda f, t: zeg(0.05 + 0.25 * f, t))

    ins = inspanning(route, o.ondergrond, o.helling)
    p = hr.Persoon(geslacht=persoon["geslacht"], leeftijd=float(persoon["leeftijd"]),
                   lengte_cm=float(persoon["lengte_cm"]), gewicht_kg=float(persoon["gewicht_kg"]),
                   clo=_clo(persoon), hitte_gewend=bool(persoon.get("hitte_gewend", False)),
                   drank_ml=float(persoon.get("drank_ml") or 0.0),
                   hr_max=persoon.get("hr_max") or None, hr_rust=persoon.get("hr_rust") or None)
    vo2_route, vo2_toel = vo2max_uit_route(route, ins["met"].to_numpy(), p.leeftijd, p.hr_max, p.hr_rust)
    vo2 = {"ingevoerd": float(persoon["vo2max"]) if persoon.get("vo2max") else None,
           "garmin": rit.meta.get("vo2max_garmin_schatting"),
           "hestia": vo2_route}
    if not any(vo2.values()):
        vo2["populatie"] = 45.0 if p.sex == "male" else 38.0
    vo2 = {k: v for k, v in vo2.items() if v}

    zeg(0.32, "HESTIA rekent de loop na")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rec = hr.reconstrueer_varianten(
            p, ins, None, None, list(o.varianten), vo2, n_ensemble=o.n_ensemble, seed=o.seed,
            progress=lambda f, t: zeg(0.32 + 0.6 * f, f"HESTIA: {t}"), weer_minuut=weer)
    zeg(0.95, "samenvatten")
    g = _samenvatting(rit, route, weer, cellen, ins, rec, vo2, vo2_toel, persoon, p, o, tz, code)
    g["stam"] = str(uitmap / f"FITroute_{code}_{g['datum']}")
    zeg(1.0, "klaar")
    return g


def _vo2_bron(vo2: dict) -> str:
    for k in ("ingevoerd", "hestia", "garmin", "populatie"):
        if vo2.get(k):
            return k
    return next(iter(vo2))


def _samenvatting(rit, route, weer, cellen, ins, rec, vo2, vo2_toel, persoon, p, o, tz, code) -> dict:
    var = o.varianten[0]
    rc = rec[var]
    bron = _vo2_bron(vo2)
    t = pd.DataFrame(index=route.index)
    t["tijd_lokaal"] = weer["tijd_lokaal"]
    for k in ("lat", "lon", "hoogte_abs_m", "afstand_m", "hartslag", "horloge_temp", "n_metingen"):
        if k in route:
            t[k] = route[k]
    t["snelheid_ms"] = ins["snelheid_ms"]
    t["helling"] = ins["helling"]
    t["met"] = ins["met"]
    for k in ("cel_lat", "cel_lon", "T", "RH", "wind_10m", "wind_1_5m", "zon", "bewolking", "T_globe",
              "MRT", "natte_bol", "WBGT", "UTCI", "kustcorrectie"):
        if k in weer:
            t[f"weer_{k}"] = weer[k]
    c = rc.centraal
    t["model_kern"] = c["t_rect"]
    t["model_kern_lo"] = rc.band["t_rect_lo"]
    t["model_kern_hi"] = rc.band["t_rect_hi"]
    t["model_huid_gem"] = c["huid_gem"]
    t["model_vocht_pct"] = c["vocht_pct_cum"]
    for b, h in rc.hr.items():
        t[f"model_hartslag_{b}"] = h["hr"]
        t[f"model_co_reserve_{b}"] = h["co_reserve"]
        if "co_vraag" in h:
            t[f"model_co_vraag_{b}"] = h["co_vraag"]
            t[f"model_co_max_{b}"] = h["co_max"]

    beweegt = t["snelheid_ms"] >= WANDEL_MS
    hr_m = t["hartslag"] if "hartslag" in t else pd.Series(np.nan, index=t.index)
    hr_mod = t[f"model_hartslag_{bron}"]
    sel = beweegt & hr_m.notna()
    verschil = (hr_mod - hr_m)[sel]
    zon = t.get("weer_zon", pd.Series(0, index=t.index)) > 300
    horloge = {}
    if "horloge_temp" in t and t["horloge_temp"].notna().any():
        d_lucht = (t["horloge_temp"] - t["weer_T"])
        horloge = {
            "max": float(t["horloge_temp"].max()),
            "lucht_max": float(t["weer_T"].max()),
            "bol_max": float(t["weer_T_globe"].max()) if "weer_T_globe" in t else float("nan"),
            "verschil_lucht_zon": float(d_lucht[zon].mean()) if zon.any() else float("nan"),
            "verschil_lucht_geenzon": float(d_lucht[~zon].mean()) if (~zon).any() else float("nan"),
            "verschil_bol_zon": float((t["horloge_temp"] - t["weer_T_globe"])[zon].mean())
            if zon.any() and "weer_T_globe" in t else float("nan"),
        }
    lok = pd.DatetimeIndex(t["tijd_lokaal"])
    duur = len(t)
    stil = int((~beweegt).sum())
    kern = t["model_kern"]
    meta = rit.meta
    return {
        "code": code, "datum": lok[0].strftime("%Y-%m-%d"), "tz": tz,
        "start": lok[0].strftime("%H:%M"), "eind": lok[-1].strftime("%H:%M"),
        "persoon": persoon, "opties": asdict(o), "variant": var,
        "vo2max": vo2, "vo2max_bron": bron, "vo2max_route_toelichting": vo2_toel,
        "meta": {k: v for k, v in meta.items() if k not in ("gps_let_op",)},
        "etappe": {
            "duur_min": duur, "afstand_km": float(np.nanmax(t["afstand_m"]) / 1000) if "afstand_m" in t else float("nan"),
            "stilstand_min": stil,
            "snelheid_gecorrigeerd_min": int(route["snelheid_gecorrigeerd"].sum())
            if "snelheid_gecorrigeerd" in route else 0,
            "bewegend_tempo_min_km": (1000 / 60 / float(t.loc[beweegt, "snelheid_ms"].mean())) if beweegt.any() else float("nan"),
            "hoogte_min": float(t["hoogte_abs_m"].min()) if "hoogte_abs_m" in t else float("nan"),
            "hoogte_max": float(t["hoogte_abs_m"].max()) if "hoogte_abs_m" in t else float("nan"),
            "stijging_m": float(np.clip(np.diff(t["hoogte_abs_m"].rolling(5, center=True, min_periods=1).mean()), 0, None).sum())
            if "hoogte_abs_m" in t else float("nan"),
            "met_gem_bewegend": float(t.loc[beweegt, "met"].mean()) if beweegt.any() else float("nan"),
            "gemeten_rechte_lijn_km": float(_km(t["lat"].iat[0], t["lon"].iat[0], t["lat"].iat[-1], t["lon"].iat[-1])),
        },
        "weer": {
            "T_min": float(t["weer_T"].min()), "T_max": float(t["weer_T"].max()),
            "RH_min": float(t["weer_RH"].min()), "RH_max": float(t["weer_RH"].max()),
            "WBGT_max": float(t["weer_WBGT"].max()), "MRT_max": float(t["weer_MRT"].max()),
            "bol_max": float(t["weer_T_globe"].max()), "UTCI_max": float(t["weer_UTCI"].max()),
            "wind_gem": float(t["weer_wind_1_5m"].mean()),
            "cellen": [{"lat": c.lat, "lon": c.lon, "minuten": c.minuten, "kustcorrectie": c.kustcorrectie,
                        "uit_cache": c.uit_cache} for c in cellen],
        },
        "model": {
            "kern_max": float(kern.max()), "kern_max_lo": float(t["model_kern_lo"].max()),
            "kern_max_hi": float(t["model_kern_hi"].max()),
            "minuten_boven": {g: int((kern >= g).sum()) for g in GRENZEN_KERN},
            "vocht_pct": float(t["model_vocht_pct"].iat[-1]),
            # [2026-12-11] vocht_pct is het zweetverlies (zoals bij de clinic: gewichtsverlies + drinken).
            # Het netto tekort trekt het gedronken volume eraf (gelijk verdeeld, zoals de CVR het rekent).
            "drank_pct": float(persoon.get("drank_ml") or 0.0) / 1000.0 / float(persoon["gewicht_kg"]) * 100.0,
            "netto_pct": max(0.0, float(t["model_vocht_pct"].iat[-1])
                             - float(persoon.get("drank_ml") or 0.0) / 1000.0 / float(persoon["gewicht_kg"]) * 100.0),
            "vocht_pct_runs": [float(x) for x in rc.vocht_pct_runs],
            "co_reserve_min": float(t[f"model_co_reserve_{bron}"].min()),
        },
        "hartslag": {
            "gemeten_gem": float(hr_m[sel].mean()) if sel.any() else float("nan"),
            "gemeten_max": float(hr_m.max()) if hr_m.notna().any() else float("nan"),
            "model_gem": float(hr_mod[sel].mean()) if sel.any() else float("nan"),
            "model_max": float(hr_mod.max()),
            "bias": float(verschil.mean()) if len(verschil) else float("nan"),
            "mae": float(verschil.abs().mean()) if len(verschil) else float("nan"),
            "minuten": int(sel.sum()),
            # [2026-12-10] minuten waarin het model op de maximale hartslag zit, en de meting
            "model_op_max_min": int((hr_mod[sel] >= 0.98 * float(hr_mod.max())).sum()) if sel.any() else 0,
            "gemeten_boven_90pct_max_min": int((hr_m[sel] >= 0.9 * float(hr_mod.max())).sum()) if sel.any() else 0,
        },
        "horloge": horloge,
        "tijdreeks": t,
    }


def _km(la1, lo1, la2, lo2) -> float:
    r = math.pi / 180
    a = (math.sin((la2 - la1) * r / 2) ** 2 + math.cos(la1 * r) * math.cos(la2 * r)
         * math.sin((lo2 - lo1) * r / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(a))


# -----------------------------------------------------------------------------
# Uitvoer: figuren, Excel, Word
# -----------------------------------------------------------------------------
def _stijl():
    import matplotlib
    matplotlib.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                                "axes.grid": True, "grid.color": "#e4e3df", "legend.frameon": False})


def _figuur(breed, hoog):
    """Figuur zonder pyplot (veilig buiten de hoofdthread van een Tk-scherm)."""
    from matplotlib.figure import Figure
    _stijl()
    return Figure(figsize=(breed, hoog))


def figuur_route(g: dict, fig=None):
    """Route, gekleurd naar WBGT, met de roostercellen van het weer."""
    from matplotlib.patches import Rectangle
    t = g["tijdreeks"]
    if fig is None:
        cos0 = math.cos(math.radians(float(t["lat"].mean())))
        bx = (t["lon"].max() - t["lon"].min() + 0.1) * cos0
        by = t["lat"].max() - t["lat"].min() + 0.1
        fig = _figuur(10, float(np.clip(10 * by / max(bx, 1e-6) + 1.6, 3.6, 9.0)))
    ax = fig.add_subplot(111)
    cos = math.cos(math.radians(float(t["lat"].mean())))
    for c in g["weer"]["cellen"]:
        h = 0.05
        ax.add_patch(Rectangle((c["lon"] - h, c["lat"] - h), 2 * h, 2 * h, fill=False,
                               ec="#b4b2a9", lw=1, ls="--"))
    sc = ax.scatter(t["lon"], t["lat"], c=t["weer_WBGT"], cmap="YlOrRd", s=8, zorder=3)
    ax.plot(t["lon"].iat[0], t["lat"].iat[0], "o", ms=10, mfc="white", mec="black", zorder=4)
    ax.plot(t["lon"].iat[-1], t["lat"].iat[-1], "s", ms=10, mfc="black", mec="black", zorder=4)
    # labels naar binnen: start rechts op de kaart -> tekst links van de stip
    oost_start = t["lon"].iat[0] >= t["lon"].iat[-1]
    ax.annotate(f"start {g['start']}", (t["lon"].iat[0], t["lat"].iat[0]), xytext=(-10 if oost_start else 10, 10),
                textcoords="offset points", fontsize=11, ha="right" if oost_start else "left")
    ax.annotate(f"eind {g['eind']}", (t["lon"].iat[-1], t["lat"].iat[-1]), xytext=(10 if oost_start else -10, -16),
                textcoords="offset points", fontsize=11, ha="left" if oost_start else "right")
    ax.set_aspect(1 / cos)
    ax.set_xlabel("lengtegraad")
    ax.set_ylabel("breedtegraad")
    ax.set_title(f"Route {g['datum']}: kleur = WBGT (°C); stippellijn = roostercel van het weer",
                 fontsize=12)
    from mpl_toolkits.axes_grid1 import make_axes_locatable
    cax = make_axes_locatable(ax).append_axes("right", size="2.5%", pad=0.12)   # zo hoog als de kaart
    fig.colorbar(sc, cax=cax, label="WBGT (°C)")
    fig.set_layout_engine("tight")   # blijft passen als het venster van grootte verandert
    return fig


def figuur_verloop(g: dict, fig=None):
    """Vier panelen: temperaturen, inspanning, hartslag, kerntemperatuur model."""
    import matplotlib.dates as mdates
    t = g["tijdreeks"]
    x = pd.DatetimeIndex(t["tijd_lokaal"])
    fig = fig if fig is not None else _figuur(11, 12)
    axs = fig.subplots(4, 1, sharex=True)
    a = axs[0]
    a.plot(x, t["weer_T"], color="#2a78d6", lw=2, label="lucht (ERA5, schaduw 2 m)")
    a.plot(x, t["weer_T_globe"], color="#eb6834", lw=2, label="bolthermometer (zon)")
    a.plot(x, t["weer_WBGT"], color="#d03b3b", lw=1.6, ls="--", label="WBGT")
    if "horloge_temp" in t and t["horloge_temp"].notna().any():
        a.plot(x, t["horloge_temp"].rolling(5, center=True, min_periods=1).mean(), color="#2c2c2a",
               lw=1.4, label="horloge (pols)")
    a.set_ylabel("°C")
    a.legend(fontsize=10, ncol=2, loc="upper left")
    a.set_title("Temperaturen: het horloge meet niet de lucht")
    a = axs[1]
    a.plot(x, t["met"], color="#1baf7a", lw=1.2)
    a.set_ylabel("inspanning (MET)")
    a2 = a.twinx()
    a2.plot(x, t["snelheid_ms"] * 3.6, color="#888780", lw=0.8, alpha=0.6)
    a2.set_ylabel("km/h", color="#888780")
    a2.grid(False)
    a = axs[2]
    bron = g["vo2max_bron"]
    if "hartslag" in t:
        a.plot(x, t["hartslag"], color="#2c2c2a", lw=1.2, label="gemeten (horloge)")
    a.plot(x, t[f"model_hartslag_{bron}"], color="#2a78d6", lw=1.8,
           label=f"model (VO2max {bron}: {g['vo2max'][bron]:.1f})")
    a.set_ylabel("hartslag (/min)")
    a.legend(fontsize=10, loc="lower right")
    a = axs[3]
    a.fill_between(x, t["model_kern_lo"], t["model_kern_hi"], color="#2a78d6", alpha=0.18, lw=0,
                   label="95 % van de runs")
    a.plot(x, t["model_kern"], color="#2a78d6", lw=2, label="model, centrale run")
    for gr, kl in zip(GRENZEN_KERN, ("#e6a700", "#eb6834", "#d03b3b")):
        a.axhline(gr, color=kl, lw=1, ls=":")
    a.set_ylabel("kern model (°C)")
    a.legend(fontsize=10, loc="upper left")
    a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    a.set_xlabel(f"lokale tijd ({g['tz']})")
    fig.set_layout_engine("tight")   # blijft passen als het venster van grootte verandert
    return fig


def figuur_hartreserve(g: dict, fig=None):
    """[2026-12-11] Twee panelen: wat het hart moet pompen tegen wat het in de hitte kan, en de
    reserve daartussen (CO_reserve = plafond - vraag). Alles model; niets hiervan is gemeten.
    Getoond als lopend gemiddelde over 5 minuten (wisselen tussen lopen en wandelen maakt de
    minuutwaarden onrustig); het laagste minuutpunt staat als stip."""
    import matplotlib.dates as mdates
    t = g["tijdreeks"]
    bron = g["vo2max_bron"]
    x = pd.DatetimeIndex(t["tijd_lokaal"])
    glad = lambda k: t[k].rolling(5, center=True, min_periods=1).mean()
    fig = fig if fig is not None else _figuur(11, 8)
    axs = fig.subplots(2, 1, sharex=True, gridspec_kw={"height_ratios": [1.2, 1]})
    a = axs[0]
    if f"model_co_max_{bron}" in t:
        mx, vr = glad(f"model_co_max_{bron}"), glad(f"model_co_vraag_{bron}")
        a.fill_between(x, vr, mx, where=mx >= vr, color="#1baf7a", alpha=0.18, lw=0, label="reserve")
        a.plot(x, mx, color="#d03b3b", lw=2.2, label="plafond: wat het hart maximaal kan")
        a.plot(x, vr, color="#2a78d6", lw=1.8, label="vraag: spieren + huid + rest")
        a.set_ylim(0, float(np.nanmax(mx)) * 1.08)
    a.set_ylabel("hartminuutvolume (L/min)")
    a.set_title("Hartreserve (model): hoeveel ruimte het hart nog heeft", pad=34)
    a.legend(fontsize=10, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    a = axs[1]
    r = glad(f"model_co_reserve_{bron}")
    a.fill_between(x, r, 0, where=r >= 0, color="#1baf7a", alpha=0.3, lw=0, label="ruimte over")
    a.fill_between(x, r, 0, where=r < 0, color="#d03b3b", alpha=0.4, lw=0, label="vraag groter dan plafond")
    a.plot(x, r, color="#2c2c2a", lw=1.6)
    a.axhline(0, color="#d03b3b", lw=1.2)
    rm = t[f"model_co_reserve_{bron}"]
    i = int(np.nanargmin(rm.to_numpy()))
    a.plot([x[i]], [rm.iat[i]], "o", color="#d03b3b", ms=6, label=f"laagste minuut: {rm.iat[i]:.1f}".replace(".", ","))
    a.set_ylim(min(-1.0, float(rm.min()) - 0.5), None)
    a.set_ylabel("hartreserve (L/min)")
    a.legend(fontsize=10, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    a.set_xlabel(f"lokale tijd ({g['tz']}); lopend gemiddelde over 5 minuten")
    fig.set_layout_engine("tight")
    return fig


def figuur_zones(g: dict, fig=None):
    """[2026-12-11] Tijd in hitte: minuten per WBGT-vlag en per kernzone (model), als liggende staven."""
    t = g["tijdreeks"]
    fig = fig if fig is not None else _figuur(11, 4.6)
    axs = fig.subplots(2, 1)
    for a, reeks, zones, titel in ((axs[0], t["weer_WBGT"], WBGT_ZONES, "WBGT langs de route (vlaggen ACSM)"),
                                   (axs[1], t["model_kern"], KERN_ZONES, "Kerntemperatuur (model, centrale run)")):
        mins = zone_minuten(reeks, zones)
        links = 0
        for (lo, hi, lab, kl), mn in zip(zones, mins):
            if mn:
                a.barh(0, mn, left=links, color=kl, height=0.6, label=lab)
                if mn >= 25:
                    a.text(links + mn / 2, 0, f"{mn // 60}:{mn % 60:02d}", ha="center", va="center", fontsize=11,
                           color="white" if kl in ("#d03b3b", "#2c2c2a", "#eb6834") else "#2c2c2a")
            links += mn
        a.set_yticks([]); a.set_xlim(0, max(links, 1))
        a.set_title(titel, fontsize=12, loc="left")
        a.legend(fontsize=10, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)
        a.grid(False)
        a.set_xticks([])
        for sp in ("top", "right", "left", "bottom"):
            a.spines[sp].set_visible(False)
    fig.set_layout_engine("tight")
    return fig


def figuur_vocht(g: dict, fig=None):
    """[2026-12-11] Zweten tegenover drinken per uur, met het netto tekort."""
    uur = vocht_per_uur(g)
    fig = fig if fig is not None else _figuur(11, 5)
    a = fig.subplots(1, 1)
    x = np.arange(len(uur))
    # deels gevulde uren omrekenen naar liter per uur
    schaal = 60.0 / uur["minuten"].clip(lower=1)
    a.bar(x - 0.2, uur["zweet_l"] * schaal, width=0.4, color="#2a78d6", label="zweten (model)")
    a.bar(x + 0.2, uur["drink_l"] * schaal, width=0.4, color="#1baf7a",
          label="drinken (opgegeven, gelijk verdeeld)" if g["persoon"].get("drank_ml") else "drinken (niet opgegeven)")
    a.set_xticks(x); a.set_xticklabels([i.strftime("%H") + "u" for i in uur.index])
    a.set_ylabel("liter per uur")
    a2 = a.twinx()
    a2.plot(x, uur["netto_pct_eind"], color="#d03b3b", lw=2, marker="o", label="netto tekort (rechts)")
    a2.set_ylabel("netto tekort (% lichaamsgewicht)", color="#d03b3b")
    a2.set_ylim(min(0, float(uur["netto_pct_eind"].min()) - 0.5), max(2.5, float(uur["netto_pct_eind"].max()) * 1.2))
    a2.axhline(2, color="#d03b3b", lw=0.8, ls=":")
    a2.grid(False)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, fontsize=10, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    a.set_title("Zweten tegenover drinken, per uur", pad=30)
    fig.set_layout_engine("tight")
    return fig


# -----------------------------------------------------------------------------
# [2026-12-11] Echte kaart onder de route
# -----------------------------------------------------------------------------
KAART_HAAL = None      # testen: een functie url -> bytes; None = internet


def _kaart_cache(g: dict) -> Path:
    return Path(g["stam"]).parent / "kaart_cache"


def _kaart_voor(lat, lon, g: dict) -> Optional[dict]:
    import kaart_tegels as kt
    o = g.get("opties", {})
    if not o.get("kaart", True):
        return None
    try:
        return kt.kaart_beeld(float(np.nanmin(lat)), float(np.nanmax(lat)), float(np.nanmin(lon)),
                              float(np.nanmax(lon)), cache=_kaart_cache(g), bron=o.get("kaartbron", "osm"),
                              haal=KAART_HAAL)
    except Exception:
        return None


def _assen_kaart(ax, xs, ys, kaart):
    """Zelfde uitsnede met en zonder kaart; zonder kaart een lichte achtergrond met een melding."""
    import kaart_tegels as kt
    dx = (np.nanmax(xs) - np.nanmin(xs)) or 1000.0
    dy = (np.nanmax(ys) - np.nanmin(ys)) or 1000.0
    m = 0.08 * max(dx, dy)
    xlim = (np.nanmin(xs) - m, np.nanmax(xs) + m)
    ylim = (np.nanmin(ys) - m, np.nanmax(ys) + m)
    if kaart is not None:
        kt.teken_achtergrond(ax, kaart, xlim, ylim)
    else:
        ax.set_facecolor("#f4f3ee"); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal")
        ax.text(0.5, 0.01, "kaart niet beschikbaar (geen internetverbinding of kaartdienst weigerde)",
                transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#888")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    # schaalstreep (mercator-meters zijn op deze breedte cos(lat) keer te groot)
    lat_mid = math.degrees(2 * math.atan(math.exp(np.nanmean(ys) / kt.R)) - math.pi / 2)
    schaal = math.cos(math.radians(lat_mid))
    echt = (xlim[1] - xlim[0]) * schaal
    stap = next(v for v in (100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000) if v >= echt / 6)
    x0, y0 = xlim[0] + 0.04 * (xlim[1] - xlim[0]), ylim[0] + 0.05 * (ylim[1] - ylim[0])
    ax.plot([x0, x0 + stap / schaal], [y0, y0], color="#2c2c2a", lw=4, solid_capstyle="butt", zorder=11)
    ax.text(x0 + stap / schaal / 2, y0 + 0.015 * (ylim[1] - ylim[0]),
            f"{stap // 1000} km" if stap >= 1000 else f"{stap} m", ha="center", va="bottom", fontsize=10,
            zorder=11, bbox=dict(facecolor="white", alpha=0.7, lw=0, pad=1))


def _coord(lat: float, lon: float) -> str:
    """52,123° N 4,567° O / 29,800° N 6,150° W."""
    return (f"{abs(lat):.3f}° {'N' if lat >= 0 else 'Z'}, {abs(lon):.3f}° {'O' if lon >= 0 else 'W'}"
            .replace(".", ","))


def figuur_kaart(g: dict, fig=None):
    """Route van één dag op een echte kaart, gekleurd naar WBGT, met start, einde en de hele uren."""
    import kaart_tegels as kt
    t = g["tijdreeks"].dropna(subset=["lat", "lon"])
    xs, ys = kt.naar_mercator(t["lat"].to_numpy(), t["lon"].to_numpy())
    kaart = _kaart_voor(t["lat"], t["lon"], g)
    dx, dy = (np.ptp(xs) or 1.0), (np.ptp(ys) or 1.0)
    fig = fig if fig is not None else _figuur(10, float(np.clip(10 * dy / dx + 0.8, 4.0, 10.0)))
    ax = fig.subplots(1, 1)
    _assen_kaart(ax, xs, ys, kaart)
    ax.plot(xs, ys, color="white", lw=5.5, zorder=4, solid_capstyle="round")
    sc = ax.scatter(xs, ys, c=t["weer_WBGT"], cmap="YlOrRd", s=9, zorder=5, vmin=15, vmax=30)
    from mpl_toolkits.axes_grid1 import make_axes_locatable
    cax = make_axes_locatable(ax).append_axes("right", size="2.5%", pad=0.1)
    fig.colorbar(sc, cax=cax, label="WBGT (°C)")
    lok = pd.DatetimeIndex(t["tijd_lokaal"])
    heel = np.where((lok.minute == 0) & (np.arange(len(lok)) > 5) & (np.arange(len(lok)) < len(lok) - 5))[0]
    for i in heel:
        ax.annotate(lok[i].strftime("%H"), (xs[i], ys[i]), xytext=(0, 9), textcoords="offset points",
                    ha="center", fontsize=9, zorder=7,
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="white", alpha=0.8, lw=0))
        ax.plot(xs[i], ys[i], "o", ms=4, color="#2c2c2a", zorder=6)
    ax.plot(xs[0], ys[0], "o", ms=11, color="#1baf7a", mec="white", mew=2, zorder=8)
    ax.plot(xs[-1], ys[-1], "s", ms=10, color="#d03b3b", mec="white", mew=2, zorder=8)
    ax.set_title(f"Route {g['datum']}: start {g['start']} (groen), einde {g['eind']} (rood); "
                 f"getallen = hele uren", fontsize=12)
    fig.set_layout_engine("tight")
    return fig


def figuur_kaart_overzicht(gs: list, fig=None):
    """Het hele parcours van alle dagen op één kaart, met de etappepunten."""
    import kaart_tegels as kt
    gs = sorted(gs, key=lambda g: g["datum"])
    kleuren = ["#2a78d6", "#eb6834", "#1baf7a", "#8e44ad", "#d03b3b", "#2c2c2a", "#e6a700"]
    lat = np.concatenate([g["tijdreeks"]["lat"].dropna().to_numpy() for g in gs])
    lon = np.concatenate([g["tijdreeks"]["lon"].dropna().to_numpy() for g in gs])
    xs_all, ys_all = kt.naar_mercator(lat, lon)
    kaart = _kaart_voor(lat, lon, gs[0])
    dx, dy = (np.ptp(xs_all) or 1.0), (np.ptp(ys_all) or 1.0)
    fig = fig if fig is not None else _figuur(10, float(np.clip(10 * dy / dx + 1.2, 4.5, 10.0)))
    ax = fig.subplots(1, 1)
    _assen_kaart(ax, xs_all, ys_all, kaart)
    punten = []          # (x, y, label)
    for k, g in enumerate(gs):
        t = g["tijdreeks"].dropna(subset=["lat", "lon"])
        xs, ys = kt.naar_mercator(t["lat"].to_numpy(), t["lon"].to_numpy())
        kl = kleuren[k % len(kleuren)]
        ax.plot(xs, ys, color="white", lw=6, zorder=4, solid_capstyle="round")
        ax.plot(xs, ys, color=kl, lw=3, zorder=5, solid_capstyle="round",
                label=f"etappe {k + 1}: {int(g['datum'][8:10])}-{int(g['datum'][5:7])}, "
                      f"{_k(g['etappe']['afstand_km'], 1)} km")
        punten.append((xs[0], ys[0], "start", k))
        punten.append((xs[-1], ys[-1], "eind", k))
    # etappepunten: einde van etappe k en start van k+1 samen als ze binnen 2 km liggen
    getekend = []
    for x, y, soort, k in punten:
        lab = f"S{k + 1}" if soort == "start" else f"F{k + 1}"
        samen = [i for i, (gx, gy, gl) in enumerate(getekend) if math.hypot(gx - x, gy - y) * math.cos(
            math.radians(np.nanmean(lat))) < 2000]
        if samen:
            i = samen[0]
            gx, gy, gl = getekend[i]
            getekend[i] = (gx, gy, gl + "/" + lab)
        else:
            getekend.append((x, y, lab))
    for x, y, lab in getekend:
        ax.plot(x, y, "o", ms=12, color="#2c2c2a", mec="white", mew=2, zorder=8)
        ax.annotate(lab, (x, y), xytext=(10, 8), textcoords="offset points", fontsize=11, fontweight="bold",
                    zorder=9, bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.85, lw=0))
    totaal = sum(g["etappe"]["afstand_km"] for g in gs)
    ax.set_title(f"Parcours: {len(gs)} etappes, samen {_k(totaal, 1)} km. S = start, F = finish van een etappe",
                 fontsize=12)
    ax.legend(fontsize=10, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=min(len(gs), 3), frameon=False)
    fig.set_layout_engine("tight")
    return fig


def schrijf_figuren(g: dict) -> dict:
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    uit = {}
    for naam, maak in (("route", figuur_route), ("verloop", figuur_verloop),
                       ("hartreserve", figuur_hartreserve), ("zones", figuur_zones), ("vocht", figuur_vocht),
                       ("kaart", figuur_kaart)):
        fig = maak(g)
        FigureCanvasAgg(fig)
        pad = Path(g["stam"] + f"_{naam}.png")
        fig.savefig(pad, dpi=130)
        uit[naam] = str(pad)
    g["figuren"] = uit
    return uit


def schrijf_excel(g: dict, pad=None) -> Path:
    pad = Path(pad or g["stam"] + ".xlsx")
    rijen = []
    for blok in ("etappe", "weer", "model", "hartslag", "horloge"):
        for k, v in g.get(blok, {}).items():
            if not isinstance(v, (list, dict)):
                rijen.append({"onderdeel": blok, "grootheid": k, "waarde": v})
    with pd.ExcelWriter(pad, engine="openpyxl") as xw:
        pd.DataFrame([{k: v for k, v in g["persoon"].items()}]).to_excel(xw, sheet_name="Loper", index=False)
        pd.DataFrame(rijen).to_excel(xw, sheet_name="Samenvatting", index=False)
        pd.DataFrame(g["weer"]["cellen"]).to_excel(xw, sheet_name="Weercellen", index=False)
        pd.DataFrame([{"bron": k, "vo2max": v} for k, v in g["vo2max"].items()]).to_excel(
            xw, sheet_name="VO2max", index=False)
        t = g["tijdreeks"].copy()
        num = t.select_dtypes("number").columns
        t[num] = t[num].round(4)
        t.to_excel(xw, sheet_name="Per_minuut")
    return pad


def _k(x, n=1, teken=False):
    if x is None or not np.isfinite(x):
        return "–"
    return (f"{x:+.{n}f}" if teken else f"{x:.{n}f}").replace(".", ",")


def samenvatting_regels(g: dict) -> list:
    """[2026-12-11] Vijf à zes regels voor de eerste pagina: feiten, geen oordeel."""
    e, w, m, h = g["etappe"], g["weer"], g["model"], g["hartslag"]
    t = g["tijdreeks"]
    wz = zone_minuten(t["weer_WBGT"], WBGT_ZONES)
    rood = wz[2] + wz[3]
    kz = zone_minuten(t["model_kern"], KERN_ZONES)
    res = t[f"model_co_reserve_{g['vo2max_bron']}"]
    krap = int((res < 2.0).sum())
    uur = vocht_per_uur(g)
    sch = 60.0 / uur["minuten"].clip(lower=1)
    zweet_max = float((uur["zweet_l"] * sch).max())
    drank = g["persoon"].get("drank_ml")
    u = lambda mn: f"{mn // 60} u {mn % 60:02d} min"
    r = [
        f"Etappe: {_k(e['afstand_km'], 1)} km in {u(e['duur_min'])}, waarvan {u(e['stilstand_min'])} stil.",
        f"Hitte: lucht tot {_k(w['T_max'])} °C in de schaduw, in de zon (bolthermometer) tot {_k(w['bol_max'])} °C, "
        f"WBGT tot {_k(w['WBGT_max'])} °C. {u(rood)} met WBGT 23 of hoger (rode of zwarte vlag voor wedstrijden).",
        f"Lichaam (model, {g['opties']['n_ensemble']} runs met wisselende aannames, zie hoofdstuk 4): "
        f"kerntemperatuur tot {_k(m['kern_max'], 1)} °C (95 % van de runs tot "
        f"{_k(m['kern_max_hi'], 1)} °C), {u(kz[2] + kz[3])} boven 38,5 °C. Laagste hartreserve "
        f"{_k(m['co_reserve_min'], 1)} L/min; {u(krap)} onder 2 L/min.",
        (f"Vocht (model): zweten tot ongeveer {_k(zweet_max, 1)} liter per uur; gedronken {_k(drank / 1000, 1)} liter "
         f"(opgegeven). Netto tekort aan het eind {_k(m.get('netto_pct', m['vocht_pct']), 1)} % van het lichaamsgewicht."
         if drank else
         f"Vocht (model): zweten tot ongeveer {_k(zweet_max, 1)} liter per uur; drinken niet opgegeven, dus het "
         f"tekort van {_k(m['vocht_pct'], 1)} % is een bovengrens."),
        (f"Hartslag: het model ligt gemiddeld {_k(abs(h['bias']), 0)} slagen per minuut "
         f"{'onder' if h['bias'] < 0 else 'boven'} het horloge; per minuut wijkt het gemiddeld {_k(h['mae'], 0)} slagen af "
         "(meer na pauzes en vertragen, waar het model te snel herstelt)."),
        "Gemeten: route, snelheid, hoogte, hartslag en de temperatuur van het horloge. Berekend: het weer (ERA5), "
        "de kerntemperatuur, de hartreserve en het vochtverlies.",
    ]
    return r


def maak_rapport(g: dict, pad=None) -> Path:
    from docx import Document
    from docx.shared import Pt, Cm
    pad = Path(pad or g["stam"] + ".docx")
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Cm(2.0)

    def P(t, i=False):
        p = doc.add_paragraph(); r = p.add_run(t); r.italic = i; return p

    def T(rows, head=("", "")):
        tb = doc.add_table(rows=1, cols=len(head)); tb.style = "Light Grid Accent 1"
        for i, h in enumerate(head):
            tb.rows[0].cells[i].text = h
        for row in rows:
            cs = tb.add_row().cells
            for i, v in enumerate(row):
                cs[i].text = str(v)
        doc.add_paragraph()

    e, w, m, h, ho, ps = g["etappe"], g["weer"], g["model"], g["hartslag"], g.get("horloge", {}), g["persoon"]
    o = g["opties"]
    doc.add_heading(f"Loop {g['code']} van {g['datum']}: weer langs de route en HESTIA", 0)
    P(f"Gemaakt met de HESTIA-PYROX-Klimatos-suite op {datetime.now():%d-%m-%Y}. Weer: ERA5-hindcast "
      "(Open-Meteo, era5_seamless) per roostercel langs de GPS-route. De loper staat onder een code.", i=True)
    P("Dit rapport is een modelberekening, geen medisch advies.", i=True)

    # [2026-12-11] samenvatting op de eerste pagina
    doc.add_heading("In het kort", 1)
    for regel in samenvatting_regels(g):
        doc.add_paragraph(regel, style="List Bullet")
    for naam, kop in (("kaart", "De route op de kaart, gekleurd naar de WBGT van het moment; de getallen zijn de hele "
                                "uren (lokale tijd)."),
                      ("zones", "Tijd in hitte: hoeveel van de dag in welke zone zat (WBGT boven, model-kern onder)."),):
        f = g.get("figuren", {}).get(naam)
        if f and Path(f).exists():
            doc.add_picture(f, width=Cm(16.5))
            P(kop, i=True)

    doc.add_heading("1. De etappe", 1)
    T([["Start – eind (lokale tijd)", f"{g['start']} – {g['eind']} ({g['tz']})"],
       ["Duur, waarvan stilstand", f"{e['duur_min'] // 60} u {e['duur_min'] % 60:02d} min, "
                                   f"{e['stilstand_min']} min stil (< 0,3 m/s)"],
       ["Afstand", f"{_k(e['afstand_km'], 1)} km"
                   + (f" ({e['snelheid_gecorrigeerd_min']} minuut/minuten met een sprong in de afstand "
                      "vervangen door de snelheid van de minuten eromheen)" if e.get("snelheid_gecorrigeerd_min") else "")],
       ["Gemiddeld tempo in beweging", f"{_k(e['bewegend_tempo_min_km'], 1)} min/km"],
       ["Hoogte", f"{_k(e['hoogte_min'], 0)} – {_k(e['hoogte_max'], 0)} m, stijging ~{_k(e['stijging_m'], 0)} m"],
       ["Gemiddelde inspanning in beweging", f"{_k(e['met_gem_bewegend'], 1)} MET "
                                             f"(ondergrond: {o['ondergrond']}, helling {'aan' if o['helling'] else 'uit'})"],
       ["Loper", f"{ps['geslacht']}, {ps['leeftijd']} jaar, {ps['lengte_cm']} cm, {ps['gewicht_kg']} kg, "
                 f"{'aan warmte gewend' if ps.get('hitte_gewend') else 'niet aan warmte gewend'}"]])

    doc.add_heading("2. Het weer langs de route", 1)
    P(f"Luchttemperatuur {_k(w['T_min'])} tot {_k(w['T_max'])} °C, luchtvochtigheid {_k(w['RH_min'], 0)}–"
      f"{_k(w['RH_max'], 0)} %, gemiddelde wind op 1,5 m {_k(w['wind_gem'])} m/s. In de zon: "
      f"bolthermometer tot {_k(w['bol_max'])} °C, stralingstemperatuur tot {_k(w['MRT_max'])} °C, "
      f"WBGT tot {_k(w['WBGT_max'])} °C, UTCI tot {_k(w['UTCI_max'])} °C.")
    T([[f"{c['lat']:.2f}, {c['lon']:.2f}", c["minuten"], c["kustcorrectie"]] for c in w["cellen"]],
      ("Roostercel (0,1°)", "Minuten van de loop", "Kustcorrectie"))
    P("Elke minuut krijgt het weer van de roostercel waar de loper op dat moment was. Het hoogteverschil "
      "tussen de loper en het roosterpunt, schaduw en de warmte van de grond zelf zitten er niet in.", i=True)

    if ho:
        doc.add_heading("3. Horlogetemperatuur en het weer", 1)
        P(f"Het horloge gaf tot {_k(ho['max'])} °C; de luchttemperatuur volgens ERA5 was hoogstens "
          f"{_k(ho['lucht_max'])} °C en de bolthermometer in de zon hoogstens {_k(ho['bol_max'])} °C. "
          f"Met zon (straling boven 300 W/m²) lag het horloge gemiddeld {_k(ho['verschil_lucht_zon'], 1, True)} °C "
          f"boven de lucht en {_k(ho['verschil_bol_zon'], 1, True)} °C ten opzichte van de bolthermometer; zonder "
          f"zon {_k(ho['verschil_lucht_geenzon'], 1, True)} °C boven de lucht.")
        P("De sensor zit in het horloge tegen de pols. Hij wordt opgewarmd door de huid en door de zon en meet "
          "dus niet de luchttemperatuur. Wat het horloge laat zien, ligt dichter bij wat de loper in de zon "
          "ervaart; dat zit in het model in de straling (bolthermometer, MRT), niet in de luchttemperatuur.")

    doc.add_heading("4. HESTIA: de loop nagerekend", 1)
    P(f"HESTIA kreeg per minuut de gemeten snelheid (ook wandelen en stilstaan) en het weer van de plek "
      f"(variant {g['variant']}).")
    # [2026-12-11] uitleg van de herhaalde runs voor de lezer
    vr = np.array(m.get("vocht_pct_runs") or [np.nan])
    P(f"Dezelfde loper, dezelfde route en hetzelfde tempo zijn {o['n_ensemble']} keer doorgerekend. Bij elke run "
      "verschuiven de dingen die we niet precies weten een beetje, door toeval gekozen binnen een redelijke marge: "
      "de luchttemperatuur ter plekke (gemiddeld ±1 °C), de luchtvochtigheid (±5 procentpunt), hoeveel van de tijd "
      "de loper in de zon of in de schaduw liep, uit welke richting de wind kwam ten opzichte van de looprichting, "
      "wat extra kleding tijdens stilstand, en hoeveel deze persoon zweet. Zo voorkomt het rapport dat één "
      "toevallige aanname de uitkomst bepaalt. De centrale run gebruikt de waarden zonder afwijkingen; de band "
      "'95 % van de runs' laat zien waar de uitkomst ligt als die onzekerheden meetellen. Een smalle band betekent "
      "dat de uitkomst weinig van die aannames afhangt; een brede band dat hij er gevoelig voor is.")
    P(f"Wat níet varieert: de loper zelf (lengte, gewicht, leeftijd, VO2max), de gemeten snelheid en de opgegeven "
      f"hoeveelheid drinken. Hartslag, hartreserve en het netto vochttekort komen uit de centrale run. Het "
      f"zweetverlies loopt over de runs van {_k(np.nanpercentile(vr, 2.5), 1)} tot {_k(np.nanpercentile(vr, 97.5), 1)} % "
      "van het lichaamsgewicht (95 %).", i=True)
    T([["Hoogste kerntemperatuur", f"{_k(m['kern_max'], 2)} °C (95 %: {_k(m['kern_max_lo'], 2)} – {_k(m['kern_max_hi'], 2)})"],
       *[[f"Minuten ≥ {_k(gr, 1)} °C (centrale run)", str(n)] for gr, n in m["minuten_boven"].items()],
       ["Zweetverlies (model)", f"{_k(m['vocht_pct'], 1)} % van het lichaamsgewicht"],
       ["Netto vochttekort (model)", (f"{_k(m.get('netto_pct', m['vocht_pct']), 1)} % (gedronken "
                                      f"{ps.get('drank_ml'):.0f} ml = {_k(m.get('drank_pct', 0), 1)} %)")
        if ps.get("drank_ml") else f"{_k(m['vocht_pct'], 1)} %, zonder drinken (niet opgegeven)"],
       ["Laagste hartreserve (model)", f"{_k(m['co_reserve_min'], 2)} L/min"]])
    doc.add_heading("Hartslag: model en meting", 2)
    vo, bron = g["vo2max"], g["vo2max_bron"]
    T([["Gemeten gemiddeld / hoogste (in beweging)", f"{_k(h['gemeten_gem'], 0)} / {_k(h['gemeten_max'], 0)} /min"],
       ["Model gemiddeld / hoogste", f"{_k(h['model_gem'], 0)} / {_k(h['model_max'], 0)} /min"],
       ["Model min meting, gemiddeld", f"{_k(h['bias'], 0, True)} /min (gemiddelde afwijking {_k(h['mae'], 0)}; "
                                       f"{h['minuten']} minuten)"],
       ["VO2max gebruikt", f"{_k(vo[bron], 1)} mL/kg/min ({bron})"]])
    P("VO2max-bronnen: " + "; ".join(f"{k} {_k(v, 1)}" for k, v in vo.items()) +
      f". Uit de route: {g['vo2max_route_toelichting']}.", i=True)
    if ps.get("toelichting"):          # [2026-12-11] vrije toelichting op de invoer (gebruiker)
        P("Toelichting op de invoer: " + str(ps["toelichting"]))
    if h.get("model_op_max_min"):
        P(f"Het model zet de hartslag {h['model_op_max_min']} minuten (bijna) op het maximum van "
          f"{_k(h['model_max'], 0)} /min; het horloge kwam {h.get('gemeten_boven_90pct_max_min', 0)} minuten boven "
          f"90 % daarvan. Waar het model op het maximum zit en de meting niet, rekent het model meer "
          "belasting van hart en bloedsomloop dan de loper liet zien: te veel inspanning (ondergrondfactor), "
          "een te lage VO2max, of een overschatting van de huiddoorbloeding in de hitte. De hartreserve onder "
          "nul is dan een uitkomst van het model, geen meting.")
    P("Een model-hartslag die steeds lager ligt dan de meting wijst op meer inspanning dan het model "
      "rekent (zand, rugzak, helling) of op een lagere fitheid; steeds hoger: het omgekeerde. De hartslag "
      "is hier de enige meting om het model aan te toetsen; de kerntemperatuur is niet gemeten.")
    import hestia_reconstructie as _hr   # [2026-12-12] herstel met twee tijdconstanten
    if _hr.HR_HERSTEL.get("aan"):
        c = _hr.HR_HERSTEL
        P(f"De model-hartslag volgt de inspanning tijdens lopen en wandelen met een tijdconstante van "
          f"{_k(c['tau_stijg_min'], 1)} min. Na een stop herstelt hij in twee fasen: "
          f"{_k(100 * (1 - c['aandeel_traag']), 0)} % van het verschil zakt met {_k(c['tau_snel_min'], 0)} min, "
          f"{_k(100 * c['aandeel_traag'], 0)} % langzaam ({_k(c['tau_traag_min'], 0)} min), zoals na lange inspanning "
          "in de warmte. Deze instelling is verkennend en geschat op één loper; ze wordt gecontroleerd met meer "
          "deelnemers. Ze werkt alleen op de hartslag; de hartreserve ""volgt de werkelijke inspanning.", i=True)

    for naam, kop in (("route", "Figuur 1. Route en roostercellen"), ("verloop", "Figuur 2. Verloop")):
        f = g.get("figuren", {}).get(naam)
        if f and Path(f).exists():
            doc.add_picture(f, width=Cm(16.5))
            P(kop, i=True)

    # [2026-12-11] hartreserve met uitleg voor de lezer
    f = g.get("figuren", {}).get("hartreserve")
    if f and Path(f).exists():
        doc.add_heading("Hartreserve: hoeveel ruimte het hart nog heeft", 2)
        P("Bij inspanning in de hitte moet het hart twee dingen tegelijk doen: bloed naar de werkende spieren "
          "pompen, en bloed naar de huid om warmte kwijt te raken. Wat het hart per minuut rondpompt heet het "
          "hartminuutvolume. Het model rekent uit hoeveel daarvan nodig is (de vraag) en hoeveel het hart op dat "
          "moment maximaal kan (het plafond). Het verschil is de hartreserve.")
        P("Het plafond is niet vast. Het zakt naarmate het lichaam warmer wordt en naarmate iemand meer vocht "
          "verliest: bij uitdroging is er minder bloed, het hart vult zich minder goed en pompt per slag minder. "
          "De vraag stijgt bij zwaardere inspanning en bij meer huiddoorbloeding in de hitte.")
        P("Zo lees je de figuur. Groen: er is ruimte over; het lichaam kan de inspanning en de warmteafgifte "
          "allebei aan. Dicht bij nul: het hart zit aan zijn grens; meer inspanning of meer warmte kan niet meer "
          "allebei bediend worden. Rood (onder nul): het model rekent meer vraag dan het hart kan leveren. Een "
          "echt lichaam kan dat niet volhouden: het gaat vertragen, of de doorbloeding van huid of spieren schiet "
          "tekort, met risico op uitputting of flauwvallen, vooral bij een stilstand direct na de inspanning.")
        P(f"Laagste hartreserve deze etappe: {_k(m['co_reserve_min'], 2)} L/min. Ter vergelijking: in rust heeft "
          "een volwassene meestal 10 à 20 L/min reserve.")
        doc.add_picture(f, width=Cm(16.5))
        P("Figuur 3. Hartreserve volgens het model, als lopend gemiddelde over 5 minuten; de stip is de laagste "
          "minuut. Dit is geen meting: het is berekend uit de inspanning, "
          "het weer, de lichaamskenmerken, de VO2max en het netto vochttekort. Hoe goed het klopt hangt vooral af "
          "van de VO2max en van hoeveel er gedronken is.", i=True)

    # [2026-12-11] zweten tegenover drinken
    f = g.get("figuren", {}).get("vocht")
    if f and Path(f).exists():
        doc.add_heading("Zweten en drinken", 2)
        P("Het model rekent per minuut hoeveel vocht het lichaam door zweten verliest. De blauwe staven tonen dat "
          "per uur, de groene wat er gedronken is (als één totaal opgegeven en gelijk over de dag verdeeld). De rode "
          "lijn is het netto tekort: wat er sinds de start meer gezweet dan gedronken is, als percentage van het "
          "lichaamsgewicht. Boven ongeveer 2 % (stippellijn) gaan bij korte inspanning in de hitte hartslag en "
          "kerntemperatuur merkbaar omhoog. Bij urenlange inspanning ligt dat minder scherp: het lichaam maakt "
          "zelf water vrij uit brandstof en glycogeen, en dat zit niet in deze berekening, zodat het echte tekort "
          "kleiner is dan de rode lijn.")
        doc.add_picture(f, width=Cm(16.5))
        P("Figuur 4. Zweten (model) tegenover drinken per uur, en het netto tekort.", i=True)

    doc.add_heading("5. Wat deze berekening niet meeneemt", 1)
    for t in ["Een rugzak of extra bepakking (verhoogt de inspanning; kies dan een hogere ondergrondfactor of "
              "geef het gewicht inclusief bepakking op).",
              "Vermoeidheid en vochttekort van de dagen ervoor: elke dag wordt los gerekend, met een uitgeruste "
              "en goed gehydrateerde loper aan de start.",
              "Schaduw, de hitte van de grond boven wat de zon via de bolthermometer meeneemt, en het verschil "
              "tussen de hoogte van de loper en die van het roosterpunt.",
              "ERA5 is in droge gebieden overdag vaak 1 à 2 °C te koel en 's nachts te warm (Nelli e.a. 2024, "
              "Liwa-woestijn); voor deze plek is dat niet getoetst.",
              "HESTIA is onderzoekssoftware en niet gevalideerd voor beslissingen over iemands veiligheid."]:
        doc.add_paragraph(t, style="List Bullet")
    doc.save(pad)
    return pad


# -----------------------------------------------------------------------------
# [2026-12-11] Overzicht van meerdere dagen (etappeloop)
# -----------------------------------------------------------------------------
def figuur_overzicht(gs: list, fig=None):
    """Vier panelen per dag: tijd per WBGT-vlag, kern (model) met band, laagste hartreserve, netto tekort."""
    gs = sorted(gs, key=lambda g: g["datum"])
    lab = [f"{int(g['datum'][8:10])}-{int(g['datum'][5:7])}" for g in gs]
    x = np.arange(len(gs))
    fig = fig if fig is not None else _figuur(11, 9)
    axs = fig.subplots(2, 2)
    a = axs[0, 0]
    onder = np.zeros(len(gs))
    for i, (lo, hi, l, kl) in enumerate(WBGT_ZONES):
        v = np.array([zone_minuten(g["tijdreeks"]["weer_WBGT"], WBGT_ZONES)[i] for g in gs]) / 60.0
        a.bar(x, v, bottom=onder, color=kl, label=l, width=0.6)
        onder += v
    a.set_xticks(x); a.set_xticklabels(lab); a.set_ylabel("uren"); a.set_title("Tijd per WBGT-vlag", loc="left", pad=40)
    a.set_xlim(-0.6, len(gs) - 0.4)
    a.legend(fontsize=9, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    a = axs[0, 1]
    km = [g["model"]["kern_max"] for g in gs]
    lo = [g["model"]["kern_max_lo"] for g in gs]
    hi = [g["model"]["kern_max_hi"] for g in gs]
    a.errorbar(x, km, yerr=[np.array(km) - np.array(lo), np.array(hi) - np.array(km)], fmt="o", color="#2a78d6",
               capsize=6, ms=8, lw=2)
    for gr, kl in zip(GRENZEN_KERN, ("#e6a700", "#eb6834", "#d03b3b")):
        a.axhline(gr, color=kl, lw=1, ls=":")
    a.set_xticks(x); a.set_xticklabels(lab); a.set_ylabel("°C")
    a.set_title("Hoogste kern (model) en 95 %-band", loc="left", pad=40)
    a.set_xlim(-0.5, len(gs) - 0.5)
    a = axs[1, 0]
    r = [g["model"]["co_reserve_min"] for g in gs]
    a.bar(x, r, color=["#d03b3b" if v < 0 else "#1baf7a" for v in r], width=0.6)
    a.axhline(0, color="#d03b3b", lw=1.2)
    a.set_xticks(x); a.set_xticklabels(lab); a.set_ylabel("L/min"); a.set_title("Laagste hartreserve (model)", loc="left")
    a = axs[1, 1]
    nt = [g["model"].get("netto_pct", g["model"]["vocht_pct"]) for g in gs]
    zw = [g["model"]["vocht_pct"] for g in gs]
    a.bar(x - 0.18, zw, width=0.36, color="#2a78d6", label="zweetverlies")
    a.bar(x + 0.18, nt, width=0.36, color="#d03b3b", label="netto tekort")
    a.axhline(2, color="#d03b3b", lw=0.8, ls=":")
    a.set_xticks(x); a.set_xticklabels(lab); a.set_ylabel("% lichaamsgewicht")
    a.set_title("Vocht (model)", loc="left"); a.legend(fontsize=9)
    fig.set_layout_engine("tight")
    return fig


def maak_overzicht(gs: list, uitmap, code: Optional[str] = None) -> dict:
    """Overzichtsrapport (Word + figuur + Excel) voor meerdere dagen van één loper."""
    from docx import Document
    from docx.shared import Pt, Cm
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    gs = sorted(gs, key=lambda g: g["datum"])
    code = code or gs[0]["code"]
    uitmap = Path(uitmap); uitmap.mkdir(parents=True, exist_ok=True)
    stam = uitmap / f"FITroute_{code}_overzicht_{gs[0]['datum']}_{gs[-1]['datum']}"
    fig = figuur_overzicht(gs); FigureCanvasAgg(fig)
    fpad = Path(str(stam) + ".png"); fig.savefig(fpad, dpi=130)
    kpad = None
    if all("lat" in g["tijdreeks"] for g in gs):
        kf = figuur_kaart_overzicht(gs); FigureCanvasAgg(kf)
        kpad = Path(str(stam) + "_kaart.png"); kf.savefig(kpad, dpi=130)

    rijen = []
    for g in gs:
        e, w, m, h = g["etappe"], g["weer"], g["model"], g["hartslag"]
        wz = zone_minuten(g["tijdreeks"]["weer_WBGT"], WBGT_ZONES)
        rijen.append({
            "datum": g["datum"], "start": g["start"], "eind": g["eind"],
            "afstand_km": round(e["afstand_km"], 1), "duur_min": e["duur_min"], "stil_min": e["stilstand_min"],
            "lucht_max": round(w["T_max"], 1), "bol_max": round(w["bol_max"], 1), "WBGT_max": round(w["WBGT_max"], 1),
            "WBGT_23plus_min": wz[2] + wz[3], "kern_max": round(m["kern_max"], 2),
            "kern_max_hi": round(m["kern_max_hi"], 2), "kern_38_5plus_min": int((g["tijdreeks"]["model_kern"] >= 38.5).sum()),
            "co_reserve_min": round(m["co_reserve_min"], 2), "zweet_pct": round(m["vocht_pct"], 1),
            "netto_pct": round(m.get("netto_pct", m["vocht_pct"]), 1),
            "hr_gemeten_gem": round(h["gemeten_gem"]), "hr_bias": round(h["bias"], 1), "hr_mae": round(h["mae"], 1),
        })
    df = pd.DataFrame(rijen)
    xpad = Path(str(stam) + ".xlsx"); df.to_excel(xpad, index=False)

    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Cm(2.0)
    P = lambda t, i=False: doc.add_paragraph().add_run(t).__setattr__("italic", i)
    doc.add_heading(f"Loper {code}: {len(gs)} dagen van {gs[0]['datum']} tot {gs[-1]['datum']}", 0)
    P(f"Overzicht gemaakt met de HESTIA-PYROX-Klimatos-suite op {datetime.now():%d-%m-%Y}. Per dag staat er een "
      "apart rapport met de details. Dit is een modelberekening, geen medisch advies.", True)
    doc.add_heading("In het kort", 1)
    tot_km = df["afstand_km"].sum(); tot_min = int(df["duur_min"].sum())
    i_kern = int(df["kern_max"].idxmax()); i_res = int(df["co_reserve_min"].idxmin()); i_nt = int(df["netto_pct"].idxmax())
    for regel in [
        f"Samen {_k(tot_km, 1)} km in {tot_min // 60} u {tot_min % 60:02d} min.",
        f"Heetste dag: {df.loc[df['WBGT_max'].idxmax(), 'datum']} (WBGT tot {_k(df['WBGT_max'].max())} °C); "
        f"in totaal {int(df['WBGT_23plus_min'].sum()) // 60} u {int(df['WBGT_23plus_min'].sum()) % 60:02d} min met "
        "WBGT 23 of hoger.",
        f"Hoogste kerntemperatuur (model): {_k(df.loc[i_kern, 'kern_max'], 1)} °C op {df.loc[i_kern, 'datum']}.",
        f"Laagste hartreserve (model): {_k(df.loc[i_res, 'co_reserve_min'], 1)} L/min op {df.loc[i_res, 'datum']}.",
        f"Grootste netto vochttekort (model): {_k(df.loc[i_nt, 'netto_pct'], 1)} % op {df.loc[i_nt, 'datum']}.",
        f"Elke dag is {gs[0]['opties']['n_ensemble']} keer doorgerekend met kleine, toevallige verschuivingen in "
        "weer ter plekke, zon of schaduw, wind en zweten; de band bij de kerntemperatuur laat die spreiding zien "
        "(uitleg in de dagrapporten, hoofdstuk 4).",
        "Let op: elke dag is los gerekend, met een uitgeruste loper met een normale vochtbalans aan de start. "
        "Vermoeidheid, slecht slapen en een vochttekort dat van de ene dag naar de volgende meegaat zitten er "
        "niet in. Bij een etappeloop is de werkelijke belasting op dag 2 en 3 daardoor eerder hoger dan hier staat.",
    ]:
        doc.add_paragraph(regel, style="List Bullet")
    if kpad is not None:
        doc.add_picture(str(kpad), width=Cm(16.5))
        etappes = []
        for k, g in enumerate(gs):
            t = g["tijdreeks"].dropna(subset=["lat", "lon"])
            etappes.append(f"etappe {k + 1} ({g['datum']}): {_k(g['etappe']['afstand_km'], 1)} km, start "
                           f"{g['start']} bij {_coord(t['lat'].iat[0], t['lon'].iat[0])}, finish {g['eind']} bij "
                           f"{_coord(t['lat'].iat[-1], t['lon'].iat[-1])}")
        P("Het parcours. S1, S2 … zijn de starts, F1, F2 … de finishes van de etappes; een finish en de volgende "
          "start binnen 2 km van elkaar staan als één punt (bijvoorbeeld F1/S2). " + "; ".join(etappes) + ".", True)
    doc.add_picture(str(fpad), width=Cm(16.5))
    P("Figuur. Per dag: tijd per WBGT-vlag (ACSM, wegwedstrijden), hoogste kerntemperatuur (model, met 95 % van "
      "de runs), laagste hartreserve (model) en het vochtverlies (model). Gestippeld: kern 38,5 / 39,5 / 40,5 °C en "
      "een netto tekort van 2 %.", True)
    doc.add_heading("Per dag", 1)
    kop = ["Datum", "Km", "Duur", "Lucht max", "WBGT max", "Kern max", "Reserve min", "Netto vocht", "HR model−horloge"]
    tb = doc.add_table(rows=1, cols=len(kop)); tb.style = "Light Grid Accent 1"
    for i, k in enumerate(kop):
        tb.rows[0].cells[i].text = k
    for r in rijen:
        c = tb.add_row().cells
        for i, v in enumerate([r["datum"][5:], _k(r["afstand_km"], 1), f"{r['duur_min'] // 60}:{r['duur_min'] % 60:02d}",
                               _k(r["lucht_max"]), _k(r["WBGT_max"]), _k(r["kern_max"], 1), _k(r["co_reserve_min"], 1),
                               _k(r["netto_pct"], 1) + " %", f"{_k(r['hr_bias'], 0, True)} (±{_k(r['hr_mae'], 0)})"]):
            c[i].text = v
    doc.add_paragraph()
    ps = gs[0]["persoon"]
    P(f"Invoer: {ps.get('geslacht')}, {ps.get('leeftijd')} jaar, {ps.get('lengte_cm')} cm, {ps.get('gewicht_kg')} kg; "
      f"VO2max {_k(gs[0]['vo2max'][gs[0]['vo2max_bron']], 1)} ({gs[0]['vo2max_bron']}); ondergrond "
      f"{gs[0]['opties'].get('ondergrond')}; drinken "
      + (f"{_k(ps['drank_ml'] / 1000, 1)} liter per etappe." if ps.get("drank_ml") else "niet opgegeven."), True)
    dpad = Path(str(stam) + ".docx"); doc.save(dpad)
    return {"rapport": str(dpad), "figuur": str(fpad), "kaart": str(kpad) if kpad else None, "excel": str(xpad)}


def maak_uitvoer(g: dict) -> dict:
    """Figuren, Excel, Word en een rapportpakket."""
    import rapportpakket
    fig = schrijf_figuren(g)
    xlsx = schrijf_excel(g)
    docx = maak_rapport(g)
    pk = rapportpakket.bewaar("fitroute", g, g["stam"])
    return {"figuren": fig, "excel": str(xlsx), "rapport": str(docx), "pakket": str(pk) if pk else None}
