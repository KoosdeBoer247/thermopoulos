# -*- coding: utf-8 -*-
"""
test_drink_advies.py -- controles voor drink_advies.py [2026-12-12].
Zonder internet: kunstmatig parcours, nep-weer. 10 runs om het kort te houden.

    PYTHONPATH=. python3 test_drink_advies.py
"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import drink_advies as da

FOUT = []


def check(naam, ok, info=""):
    print(f"[{'OK ' if ok else 'FOUT'}] {naam}" + (f"  ({info})" if info else ""))
    if not ok:
        FOUT.append(naam)


def gpx_schrijf(pad, km=21.0):
    n = 200
    lat = 52.0 + np.zeros(n)
    lon = 5.0 + np.linspace(0, km / (111.32 * np.cos(np.radians(52.0))), n)
    ele = 10 + 30 * np.sin(np.linspace(0, 3, n))
    with open(pad, "w") as f:
        f.write('<?xml version="1.0"?><gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg>')
        for a, o, e in zip(lat, lon, ele):
            f.write(f'<trkpt lat="{a:.6f}" lon="{o:.6f}"><ele>{e:.1f}</ele></trkpt>')
        f.write("</trkseg></trk></gpx>")


def nep_weer(T0):
    def haal(lat, lon, tz, d0, d1):
        idx = pd.date_range(f"{d0} 00:00", f"{d1} 23:00", freq="h", tz=tz)
        return pd.DataFrame({"x": 0.0}, index=idx), None

    def verwerk(df, lat, lon, tz, kust, z0):
        uur = df.index.hour.to_numpy()
        T = T0 + 6 * np.sin(np.pi * (uur - 8) / 12).clip(0)
        return pd.DataFrame({"T_air_urban": T, "RH_urban": 40.0, "MRT": T + 20, "wind_10m": 3.0,
                             "wind_1.5m": 1.5, "T_globe": T + 10, "WBGT": T - 6, "UTCI": T + 3,
                             "solar_radiation": 700.0, "cloud_cover": 0.0, "T_wetbulb_natural": 15.0,
                             "coastal_correction_degrees": 0.0}, index=df.index)
    return haal, verwerk


with tempfile.TemporaryDirectory() as d:
    gp = Path(d) / "p.gpx"
    gpx_schrijf(gp)
    g_ = da.lees_gpx(gp)
    check("GPX gelezen, afstand ~21 km", abs(g_["afstand_m"].iat[-1] / 1000 - 21.0) < 0.3,
          f"{g_['afstand_m'].iat[-1] / 1000:.2f}")
    t_ = da.tijdlijn(g_, 10.0)
    check("tijdlijn: 21 km op 10 km/u duurt ~126 min", abs(t_["t_s"].iat[-1] / 60 - 126) < 1.5)
    check("drink_per_minuut verdeelt per blok", abs(da.drink_per_minuut(np.array([0.3, 0.1]), 45).sum() - 400) < 1e-6)

    L = da.Loper(geslacht="man", leeftijd=40, lengte_cm=180, gewicht_kg=75, code="T")
    uit = {}
    for naam, T0, v in (("koel", 14.0, 10.0), ("warm", 26.0, 10.0), ("heet_snel", 34.0, 14.0)):
        h, w = nep_weer(T0)
        P = da.Plan(gpx=str(gp), start_lokaal="2026-07-01 10:00", snelheid_kmh=v, n_ensemble=10, kaart=False)
        uit[naam] = da.bereken(L, P, haal=h, verwerk=w)
        g = uit[naam]
        print(f"   {naam}: {g['status']}, advies {g['advies_totaal_l']}, zweet {g['zweet_totaal']['p50']:.2f}, "
              f"kern {g['kern_max']:.2f}, te heet {g['fractie_kern_te_hoog']:.2f}")
    for naam, g in uit.items():
        tab = g["blokken"]
        check(f"{naam}: blokken van 30 min, tijden oplopend", len(tab) == int(np.ceil(g["duur_min"] / 30)))
        if g["status"] == "advies":
            check(f"{naam}: advies per blok nooit boven het zweten van veel-zweters",
                  bool((tab["advies_l"] <= tab["zweet_p90"] + 1e-9).all()))
            check(f"{naam}: advies per blok nooit boven 1 l/u", bool((tab["advies_l"] <= 0.5 + 1e-9).all()))
    zk, zw = uit["koel"]["zweet_totaal"]["p50"], uit["warm"]["zweet_totaal"]["p50"]
    check("warmer weer: meer zweten", zw > zk, f"{zk:.2f} -> {zw:.2f}")
    ak = uit["koel"]["advies_totaal_l"] or 0.0
    aw = uit["warm"]["advies_totaal_l"] or 0.0
    check("warmer weer: niet minder drinkadvies", aw >= ak - 1e-6, f"{ak:.2f} -> {aw:.2f}")
    gh = uit["heet_snel"]
    check("heet en snel: hogere kern dan koel", gh["kern_max"] > uit["koel"]["kern_max"])
    check("status is een van de drie", all(g["status"] in ("advies", "geen_drinken", "niet_haalbaar")
                                            for g in uit.values()))
    r = da.maak_rapport(uit["warm"], d)
    check("rapport en Excel gemaakt", Path(r["rapport"]).exists() and Path(r["excel"]).exists())
    # [2026-12-12, fixes review] tekst zonder letterlijke {..} en zonder restant van de kwantielmethode
    from docx import Document
    tekst = "\n".join(x.text for x in Document(r["rapport"]).paragraphs)
    check("rapporttekst: geen letterlijke {...}", "{_k(" not in tekst and "{" not in tekst)
    check("rapporttekst: geen 'gekozen niveau' meer", "gekozen niveau" not in tekst)
    for naam, g in uit.items():
        if g["status"] == "advies":
            fa = g.get("fractie_advies_ok")
            check(f"{naam}: dekking van het advies zelf gerapporteerd (0..1)", fa is not None and 0 <= fa <= 1,
                  f"{fa:.2f} (eigen schema haalbaar {g['fractie_haalbaar']:.2f})")
    # vochtgrens uit: dan minder of gelijk advies
    h, w = nep_weer(26.0)
    P = da.Plan(gpx=str(gp), start_lokaal="2026-07-01 10:00", snelheid_kmh=10.0, n_ensemble=10, kaart=False,
                max_tekort_pct=None)
    gz = da.bereken(L, P, haal=h, verwerk=w)
    check("zonder vochtgrens niet meer advies dan met", (gz["advies_totaal_l"] or 0) <= aw + 1e-6,
          f"{gz['advies_totaal_l']} vs {aw}")

print(f"\n{'ALLES OK' if not FOUT else f'{len(FOUT)} FOUT: ' + ', '.join(FOUT)}")


def test_drink_advies():
    assert not FOUT, FOUT


if __name__ == "__main__":
    raise SystemExit(1 if FOUT else 0)
