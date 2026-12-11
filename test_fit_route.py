# -*- coding: utf-8 -*-
"""
test_fit_route.py -- controles voor route_weer.py en fit_route.py [2026-12-10].

Zonder internet en zonder FIT-bestand van een deelnemer: de route en het weer
zijn kunstmatig, het weer komt van een nep-ophaalfunctie. Met de omgevings-
variabele FIT_TEST_BESTAND (een eigen FIT-bestand met GPS) wordt ook gecontroleerd
dat de GPS-route alleen met met_gps=True wordt overgenomen.

    PYTHONPATH=. python3 test_fit_route.py
"""
import os
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import route_weer as rw
import fit_route as fr

FOUT = []


def check(naam, ok, info=""):
    print(f"[{'OK ' if ok else 'FOUT'}] {naam}" + (f"  ({info})" if info else ""))
    if not ok:
        FOUT.append(naam)


# ---- kunstmatige loop: 90 min oostwaarts, 3 m/s, met pauze en een afstandssprong aan het eind
n_s = 90 * 60
t = np.arange(0, n_s, 5.0)
v = np.where((t > 30 * 60) & (t < 40 * 60), 0.0, 3.0)
afst = np.cumsum(v * 5.0)
afst[-3:] += 300.0                                   # horloge schrijft bij stoppen afstand bij
lon0, lat0 = -6.00, 29.80
data = pd.DataFrame({"t_s": t, "afstand_m": afst, "lat": lat0 + 0 * t,
                     "lon": lon0 + afst / (111000 * np.cos(np.radians(lat0))),
                     "hoogte_abs_m": 500 + 10 * np.sin(t / 900), "hartslag": 120 + 20 * (v > 0),
                     "horloge_temp": 30.0})
start = pd.Timestamp("2026-11-16 10:00", tz="UTC")
route = rw.route_per_minuut(data, start)

check("één rij per minuut", len(route) == 90, str(len(route)))
check("pauze geeft snelheid 0", float(route.loc[32:38, "snelheid_ms"].max()) < 0.05)
check("loopsnelheid ~3 m/s", abs(float(route.loc[5:25, "snelheid_ms"].median()) - 3.0) < 0.05)
check("sprong in de afstand aan het eind vervangen",
      bool(route["snelheid_gecorrigeerd"].iat[-1]) and float(route["snelheid_ms"].iat[-1]) < 3.5,
      f"{route['snelheid_ms'].iat[-1]:.2f} m/s")
check("normale minuten niet als sprong gemarkeerd", int(route["snelheid_gecorrigeerd"].sum()) == 1)
s, vl = rw._sprongen_weg(pd.Series([1.0, 1.1, 4.5, 1.0, 1.2, 1.1]))
check("losse sprong herkend", bool(vl.iat[2]) and abs(s.iat[2] - 1.1) < 0.11)
s, vl = rw._sprongen_weg(pd.Series([3.6, 3.8, 4.0, 3.9, 3.7]))
check("snel maar gelijkmatig lopen is geen sprong", not vl.any())

check("cel_van rondt op 0,1 graad", rw.cel_van(29.834, -6.149) == (29.8, -6.1))
check("tijdzone uit GPS (Marokko)", rw.tijdzone(29.8, -6.0, 1) in ("Africa/Casablanca", "Etc/GMT-1"))


# ---- nep-weer per cel: temperatuur hangt af van de lengtegraad, zodat de celkeuze zichtbaar is
def nep_haal(lat, lon, tz, d0, d1):
    idx = pd.date_range(f"{d0} 00:00", f"{d1} 23:00", freq="h", tz=tz)
    return pd.DataFrame({"x": 0.0}, index=idx), None


def nep_verwerk(df, lat, lon, tz, kust, z0):
    uur = df.index.hour.to_numpy()
    T = 20 + 0.5 * uur + 10 * (lon + 6.0)
    return pd.DataFrame({"T_air_urban": T, "RH_urban": 20.0, "MRT": T + 30, "wind_10m": 3.0, "wind_1.5m": 1.5,
                         "T_globe": T + 12, "WBGT": T - 5, "UTCI": T + 5, "solar_radiation": 600.0,
                         "cloud_cover": 0.0, "T_wetbulb_natural": 12.0, "coastal_correction_degrees": 0.0},
                        index=df.index)


tz = "Africa/Casablanca"
with tempfile.TemporaryDirectory() as d:
    w, cellen = rw.weer_langs_route(route, tz, cache=Path(d), haal=nep_haal, verwerk=nep_verwerk)
    check("weer voor elke minuut", w["T"].notna().all() and len(w) == len(route))
    check("meer dan één cel langs een route van ~15 km", len(cellen) >= 2, str(len(cellen)))
    check("minuten per cel tellen op", sum(c.minuten for c in cellen) == len(route))
    lok = pd.Timestamp(route["tijd_utc"].iat[0]).tz_convert(tz)
    uur = lok.hour + lok.minute / 60 + lok.second / 3600
    verw = 20 + 0.5 * uur + 10 * (rw.cel_van(route.lat.iat[0], route.lon.iat[0])[1] + 6.0)
    check("weer van de eigen cel, op de minuut", abs(float(w["T"].iat[0]) - verw) < 0.05,
          f"{w['T'].iat[0]:.2f} vs {verw:.2f}")
    check("binnenland: kustcorrectie overgeslagen of aangeboden",
          all(c.kustcorrectie for c in cellen))
    w2, cellen2 = rw.weer_langs_route(route, tz, cache=Path(d), haal=lambda *a: 1 / 0, verwerk=nep_verwerk)
    check("tweede keer uit de cache, geen aanvraag", all(c.uit_cache for c in cellen2)
          and np.allclose(w2["T"], w["T"]))

# ---- inspanning
ins = fr.inspanning(route, "verhard", helling=False)
ins_z = fr.inspanning(route, "zand", helling=False)
loop = route["snelheid_ms"] >= fr.LOOP_MS
check("zand kost meer dan verhard", bool((ins_z.met[loop] > ins.met[loop]).all()))
check("stilstaan 1,5 MET, ook in zand", float(ins_z.loc[32:38, "met"].max()) == fr.MET_STIL)
ins_h = fr.inspanning(route, "verhard", helling=True)
check("helling alleen bergop extra", bool((ins_h.met >= ins.met - 1e-9).all()))

# ---- HESTIA met weer per minuut (kort, 5 runs)
import hestia_reconstructie as hr
p = hr.Persoon(geslacht="man", leeftijd=33, lengte_cm=186, gewicht_kg=83, clo=0.2, hitte_gewend=False)
wm = pd.DataFrame({"T": 28.0, "RH": 20.0, "MRT": 60.0, "wind_1_5m": 1.5}, index=ins.index)
rec = hr.reconstrueer_varianten(p, ins, None, None, ["B3"], {"ingevoerd": 40.0}, n_ensemble=5,
                                weer_minuut=wm)
kern = rec["B3"].centraal["t_rect"]
check("HESTIA rekent met weer per minuut", len(kern) == len(ins) and 37.0 < float(kern.max()) < 40.5,
      f"kern max {float(kern.max()):.2f}")
try:
    hr.reconstrueer_varianten(p, ins, None, None, ["B3"], {"ingevoerd": 40.0}, n_ensemble=5,
                              weer_minuut=wm.iloc[:-1])
    check("te kort weer wordt geweigerd", False)
except ValueError:
    check("te kort weer wordt geweigerd", True)

# ---- [2026-12-11] zones, vocht per uur, samenvatting, overzicht
wz = fr.zone_minuten(pd.Series([10, 17.9, 18, 22.9, 23, 27.9, 28, 35]), fr.WBGT_ZONES)
check("WBGT-zones: ondergrens telt mee", wz == [2, 2, 2, 2], str(wz))
t_ = pd.DataFrame({"tijd_lokaal": pd.date_range("2026-11-17 07:30", periods=150, freq="min", tz=tz),
                   "model_vocht_pct": np.linspace(0, 3.0, 150)})
g_ = {"tijdreeks": t_, "persoon": {"gewicht_kg": 80, "drank_ml": 1500}}
vu = fr.vocht_per_uur(g_)
check("zweet per uur telt op tot het totaal", abs(vu["zweet_l"].sum() - 3.0 * 80 / 100) < 1e-6)
check("drinken per uur telt op tot het opgegeven volume", abs(vu["drink_l"].sum() - 1.5) < 1e-6)
check("netto tekort nooit negatief", bool((vu["netto_pct_eind"] >= 0).all()))
check("netto tekort aan het eind klopt", abs(vu["netto_pct_eind"].iat[-1] - (3.0 - 150 / 80) ) < 0.01)

# ---- [2026-12-11] kaart: tegelrekening en terugval zonder internet
import kaart_tegels as kt
xt_, yt_ = kt.tegel_van(29.8, -6.0, 12)
x0_, x1_, y0_, y1_ = kt.tegel_rand_mercator(int(xt_), int(yt_), 12)
mx_, my_ = kt.naar_mercator(29.8, -6.0)
check("punt valt op de juiste plek in zijn tegel",
      abs((mx_ - x0_) / (x1_ - x0_) - xt_ % 1) < 1e-6 and abs((y1_ - my_) / (y1_ - y0_) - yt_ % 1) < 1e-6)
check("zoom past het gebied in het beeld", kt.kies_zoom(29.7, 29.9, -6.3, -5.7, 1400) >= 9)
check("geen tegels: geen kaart (terugval)", kt.kaart_beeld(29.7, 29.9, -6.3, -5.7, haal=lambda u: 1 / 0) is None)
import io as _io
from PIL import Image as _Im
def _nep(u):
    b = _io.BytesIO(); _Im.new("RGB", (256, 256), (200, 190, 160)).save(b, "PNG"); return b.getvalue()
with tempfile.TemporaryDirectory() as d:
    k_ = kt.kaart_beeld(29.7, 29.9, -6.3, -5.7, cache=Path(d), haal=_nep)
    check("kaart met nep-tegels", k_ is not None and k_["beeld"].shape[2] == 3 and k_["volledig"])
    k2 = kt.kaart_beeld(29.7, 29.9, -6.3, -5.7, cache=Path(d), haal=lambda u: 1 / 0)
    check("tweede keer uit de kaart-cache", k2 is not None and k2["volledig"])
check("coördinaten west/zuid", fr._coord(-33.9, -6.15) == "33,900° Z, 6,150° W")

# ---- echt bestand (optioneel)
pad = os.environ.get("FIT_TEST_BESTAND")
if pad and Path(pad).is_file():
    import fit_lezer as fl
    zonder = fl.lees_fit(pad, "T01")
    met = fl.lees_fit(pad, "T01", met_gps=True)
    check("zonder met_gps geen positie", "lat" not in zonder.data and not zonder.meta.get("gps_overgenomen"))
    check("met met_gps wel positie in graden", met.meta.get("gps_overgenomen")
          and -90 <= float(met.data["lat"].median()) <= 90)
    check("export met GPS draagt een waarschuwing", "gps_let_op" in met.meta)
    r = rw.route_per_minuut(met.data, pd.Timestamp(met.meta["start_utc"], tz="UTC"))
    check("route van het echte bestand", len(r) > 10 and r["lat"].notna().all())
else:
    print("(FIT_TEST_BESTAND niet gezet: bestandscontroles overgeslagen)")

print(f"\n{'ALLES OK' if not FOUT else f'{len(FOUT)} FOUT: ' + ', '.join(FOUT)}")


def test_fit_route():
    assert not FOUT, FOUT


if __name__ == "__main__":
    raise SystemExit(1 if FOUT else 0)
