"""[2026-12-07] Klimatos land-sea correction: calibrate and transfer
(klimatos_kustcorrectie.py, Klimatos_ClimateShift.KUSTCORRECTIE).

No network: the full correction (era5_kustcorrectie.corrigeer_dataframe) and
the Klimatos archive fetch are replaced by fakes.
Checked:
  1. a known correction pattern (by hour, wind and heat class) is recovered
     by the table and transferred to another year;
  2. heat classes have fixed limits: a cooler year gets less correction, and
     above the top limit the correction stays that of the top class;
  3. fallback to a coarser key when a cell has too few hours, and without a
     wind direction;
  4. humidity: water vapour unchanged, RH recomputed;
  5. a cold coast gives no correction and no calibration fetch;
  6. the table is cached and rebuilt when the zone rules change;
  7. build_annual_maxima: 'uit' as before, 'scenario' adds *_kc columns and
     leaves the main columns unchanged, 'aan' corrects the main columns;
     calibration years are fetched once.
"""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["ERA5_KUST_CACHE"] = tempfile.mkdtemp(prefix="klimkust_")
import era5_kustcorrectie as ek
import klimatos_kustcorrectie as kk

fails = []


def check(naam, ok, info=""):
    print(("  ok    " if ok else "  FOUT  ") + naam + (f"  ({info})" if info else ""))
    if not ok:
        fails.append(naam)


LAT, LON, TZ = 52.96, 4.76, "Europe/Amsterdam"     # Den Helder: Gematigd, coast


def jaar_frame(jaar, warmte=0.0, richting=180.0, tz=TZ):
    """Synthetic Klimatos raw year (local time), summer heat waves every 10 days."""
    idx = pd.date_range(f"{jaar}-01-01", f"{jaar}-12-31 23:00", freq="h", tz="UTC")
    doy = idx.dayofyear.to_numpy()
    u = idx.hour.to_numpy()
    seizoen = 10 * np.sin((doy - 110) / 365 * 2 * np.pi)
    golf = np.where((doy % 10) < 3, 6.0, 0.0) * (seizoen > 5)
    T = 12 + seizoen + golf + warmte + 5 * np.sin((u - 8) / 24 * 2 * np.pi)
    zon = np.clip(800 * np.sin((u - 4) / 16 * np.pi), 0, None) * (0.5 + 0.5 * (seizoen > 0))
    rng = np.random.default_rng(jaar)
    dd = np.where(rng.random(len(idx)) < 0.5, richting, (richting + 180) % 360)
    df = pd.DataFrame({"T_air_rural": T, "RH": np.full(len(idx), 60.0), "pressure": 1013.0,
                       "wind_10m": 3.0 + rng.random(len(idx)), "solar_radiation": zon,
                       "cloud_cover": 40.0, "wind_direction_10m": dd}, index=idx)
    df.index = df.index.tz_convert(tz)
    return df


TAB_F = ek.land_tabel(LAT, LON)


def nep_corr(df, lat, lon, overslaan=None, zoneregels=True):
    """Known pattern: +2 C from 11-16 h local solar time with land air on days
    with a day maximum >= 26 C, +1 C with sea air, 0 otherwise."""
    o = kk.omstandigheden(df, lat, lon, ek.land_tabel(lat, lon))
    heet = o.dagmax.to_numpy() >= 26
    middag = (o.uur.to_numpy() >= 11) & (o.uur.to_numpy() <= 16)
    c = np.where(heet & middag, np.where(o.wind.to_numpy() == "land", 2.0, 1.0), 0.0)
    regel = ek.zoneregel("Gematigd")
    return pd.Series(c, index=df.index), dict(melding="ERA5 land-sea correction: fake", regel=regel)


echt_corr = ek.corrigeer_dataframe
ek.corrigeer_dataframe = nep_corr
try:
    # 1. recover and transfer -------------------------------------------------
    kal_frames = {j: jaar_frame(j) for j in kk.KALIBRATIE_JAREN}
    kal = kk.kalibreer(LAT, LON, kal_frames)
    check("calibration only in May-September (north)", set(kal.index.month) == {5, 6, 7, 8, 9},
          sorted(set(kal.index.month)))
    tab = kk.maak_tabel(kal)
    check("table: 4 limits, 4 levels", len(tab["grenzen"]) == 4 and len(tab["niveaus"]) == 4, tab["grenzen"])
    ander = jaar_frame(2003)
    c_tab = kk.correctie_uit_tabel(ander, tab, LAT, LON)
    c_echt, _ = nep_corr(ander, LAT, LON)
    zomer = ander.index.month.isin([6, 7, 8])
    o = kk.omstandigheden(ander, LAT, LON, TAB_F)
    heet_mid = zomer & (o.dagmax.to_numpy() >= 27) & (o.uur.between(12, 15)).to_numpy()
    land = heet_mid & (o.wind.to_numpy() == "land")
    zee = heet_mid & (o.wind.to_numpy() == "zee")
    check("transfer: hot afternoon land air about +2 C", land.any() and abs(c_tab[land].mean() - 2.0) < 0.1,
          f"{c_tab[land].mean():.2f}")
    check("transfer: hot afternoon sea air about +1 C", zee.any() and abs(c_tab[zee].mean() - 1.0) < 0.1,
          f"{c_tab[zee].mean():.2f}")
    koel = (o.dagmax.to_numpy() < 20)
    check("transfer: cool days 0", np.allclose(c_tab[koel], 0.0))
    fout = float(np.abs(c_tab[zomer] - c_echt[zomer]).mean())
    check("transfer: mean |table - truth| in summer small", fout < 0.15, f"{fout:.3f} C")

    # 2. fixed heat classes ---------------------------------------------------
    koud = jaar_frame(2003, warmte=-3.0)
    heet = jaar_frame(2003, warmte=+6.0)
    s_koud = kk.correctie_uit_tabel(koud, tab, LAT, LON).sum()
    s_norm = c_tab.sum()
    check("cooler year gets less correction", s_koud < s_norm, f"{s_koud:.0f} < {s_norm:.0f}")
    c_heet = kk.correctie_uit_tabel(heet, tab, LAT, LON)
    o_h = kk.omstandigheden(heet, LAT, LON, TAB_F)
    boven = (o_h.dagmax.to_numpy() > tab["grenzen"][-1] + 3) & o_h.uur.between(12, 15).to_numpy() \
        & (o_h.wind.to_numpy() == "land")
    check("above the top limit: correction of the top class (no extrapolation)",
          boven.any() and float(c_heet[boven].max()) <= 2.0 + 1e-9, f"max {c_heet[boven].max():.2f}")

    # 3. fallback ---------------------------------------------------------------
    zonder = ander.drop(columns=["wind_direction_10m"])
    c_zonder = kk.correctie_uit_tabel(zonder, tab, LAT, LON)
    check("without wind direction: falls back to hour and heat class",
          heet_mid.any() and 1.0 < c_zonder[heet_mid].mean() < 2.0, f"{c_zonder[heet_mid].mean():.2f}")
    alleen_klasse = dict(tab, niveaus=[n for n in tab["niveaus"] if n["sleutels"] == ["klasse"]])
    c_k = kk.correctie_uit_tabel(ander, alleen_klasse, LAT, LON)
    check("only the coarsest level: one value per heat class",
          pd.Series(c_k.to_numpy()).groupby(kk._klasse(o.dagmax.to_numpy(), tab["grenzen"])).nunique().max() == 1)

    # 4. humidity ---------------------------------------------------------------
    gec = kk.pas_toe(ander, c_tab)
    e0 = ander.RH / 100 * kk._es(ander.T_air_rural)
    e1 = gec.RH / 100 * kk._es(gec.T_air_rural)
    check("water vapour unchanged, RH lower where warmer",
          np.allclose(e0, e1) and (gec.RH[c_tab > 0] < ander.RH[c_tab > 0]).all())

    # 5. cold coast -------------------------------------------------------------
    gehaald = []
    t_kk = kk.bouw_tabel(-12.02, -77.11, lambda j: gehaald.append(j) or jaar_frame(j, tz="America/Lima"))
    check("cold coast: no correction, no calibration fetch",
          t_kk["geen_correctie"] and not gehaald and t_kk["zone"] == "Koude kust")
    check("cold coast: description carries the warning", "WARNING" in kk.beschrijving(t_kk))
    check("cold coast: correction 0", (kk.correctie_uit_tabel(jaar_frame(2003), t_kk, -12.02, -77.11) == 0).all())

    # 6. cache ------------------------------------------------------------------
    gehaald = []
    t1 = kk.bouw_tabel(LAT, LON, lambda j: gehaald.append(j) or kal_frames[j])
    check("first build fetches the five calibration years", sorted(gehaald) == list(kk.KALIBRATIE_JAREN))
    gehaald = []
    t2 = kk.bouw_tabel(LAT, LON, lambda j: gehaald.append(j) or kal_frames[j])
    check("second build from the cache", t2["uit_cache"] and not gehaald)
    echt_v = kk._vingerafdruk
    kk._vingerafdruk = lambda: "anders"
    gehaald = []
    kk.bouw_tabel(LAT, LON, lambda j: gehaald.append(j) or kal_frames[j])
    kk._vingerafdruk = echt_v
    check("changed rules: table rebuilt", len(gehaald) == 5)
    check("description names the target and the zone",
          "land reference" in kk.beschrijving(t1) and "Gematigd" in kk.beschrijving(t1))

    # 7. build_annual_maxima ----------------------------------------------------
    import Klimatos_ClimateShift as ks
    ks.REQUEST_PAUSE_S = 0.0
    for naam in ("ENABLE_ADMISSIONS_ERF", "ENABLE_LIVEABILITY", "ENABLE_EVENT_WINDOW"):
        setattr(ks, naam, False)
    opgehaald = []

    def nep_fetch(lat, lon, tz, year):
        opgehaald.append(year)
        return kal_frames[year].copy() if year in kal_frames else jaar_frame(year)
    ks.fetch_hourly_year = nep_fetch
    city = {"name": "Den Helder", "population": 0}
    uit = {}
    for modus in ("uit", "scenario", "aan"):
        ks.KUSTCORRECTIE = modus
        opgehaald.clear()
        uit[modus] = ks.build_annual_maxima(LAT, LON, TZ, city, 2020, 2022)
        uit[modus + "_fetch"] = list(opgehaald)
    check("'uit': no *_kc columns", not any(c.endswith("_kc") for c in uit["uit"].columns))
    check("'scenario': main columns equal to 'uit'",
          np.allclose(uit["scenario"]["T_air_max"], uit["uit"]["T_air_max"]))
    check("'scenario': *_kc columns present and warmer",
          "T_air_max_kc" in uit["scenario"] and (uit["scenario"]["T_air_max_kc"] > uit["uit"]["T_air_max"]).all(),
          uit["scenario"].get("T_air_max_kc", pd.Series()).round(2).tolist())
    check("'aan': main columns equal to the scenario *_kc",
          np.allclose(uit["aan"]["T_air_max"], uit["scenario"]["T_air_max_kc"]))
    check("calibration years fetched once in a run",
          all(uit[m + "_fetch"].count(j) == 1 for m in ("scenario", "aan") for j in (2020, 2021, 2022)),
          uit["scenario_fetch"])
    check("metadata text set", "calibrated on 2018-2022" in ks.KUSTCORRECTIE_INFO, ks.KUSTCORRECTIE_INFO[:60])
finally:
    ek.corrigeer_dataframe = echt_corr

print()
if fails:
    print(f"FOUT: {len(fails)} controle(s) mislukt: {fails}")
    sys.exit(1)
print("Alle controles geslaagd.")
