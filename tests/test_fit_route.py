"""FIT met GPS en het weer langs de route (2026-12-10): fit_lezer met_gps,
route_weer, de uitbreiding van hestia_reconstructie (weer per minuut) en
fit_route van begin tot eind. Het weer komt uit een nepbron (geen internet);
de verwerking is de echte Data Engine-verwerking."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import pytest

import route_weer as rw
import fit_route as fr
import hestia_reconstructie as hr


def nep_haal(lat, lon, tz, d0, d1, teller=None):
    if teller is not None:
        teller.append((lat, lon))
    idx = pd.date_range(pd.Timestamp(d0) - pd.Timedelta(days=1), pd.Timestamp(d1) + pd.Timedelta(days=2),
                        freq="h", tz="UTC")
    uur = (idx.hour + lon / 15) % 24
    dag = np.clip(np.sin((uur - 6.5) / 12 * np.pi), 0, None)
    df = pd.DataFrame({"T_air_rural": 15 + 15 * np.clip(np.sin((uur - 8) / 12 * np.pi), -0.3, 1) + (lat - 29.9),
                       "RH": 45 - 25 * dag, "pressure": 955.0, "wind_10m": 2.0 + dag,
                       "solar_radiation": 700 * dag, "cloud_cover": 0.0}, index=idx)
    df.index = df.index.tz_convert(tz)
    return df, True


def synthetische_rit(n_s=3 * 3600, pauze=(3600, 4800)):
    """Per seconde (stap 5 s): oostwaarts 2,5 m/s, met een pauze zonder registratie."""
    t = np.arange(0, n_s, 5.0)
    t = t[(t < pauze[0]) | (t >= pauze[1])]
    v = 2.5
    bewogen = np.where(t < pauze[0], t, t - (pauze[1] - pauze[0]))
    afstand = v * bewogen
    lat0, lon0 = 29.82, -6.19
    lon = lon0 - afstand / (111000 * np.cos(np.radians(lat0)))
    return pd.DataFrame({"t_s": t, "lat": lat0 + 0 * t, "lon": lon, "afstand_m": afstand,
                         "hoogte_abs_m": 480 + 0.01 * afstand, "hartslag": 130.0,
                         "horloge_temp": 35.0, "snelheid_ms": v})


def test_cel_en_tijdzone():
    assert rw.cel_van(29.87, -6.34) == (29.9, -6.3)
    assert rw.tijdzone(29.9, -6.3) == "Africa/Casablanca"
    assert rw.tijdzone(float("nan"), float("nan"), 2) in ("Etc/GMT-2",)


def test_water_binnen():
    pytest.importorskip("global_land_mask")
    assert rw.water_binnen(29.9, -6.3) is False          # Drâa-vlakte, ver van zee
    assert rw.water_binnen(52.96, 4.76) is True           # Den Helder


def test_route_per_minuut_pauze():
    d = synthetische_rit()
    r = rw.route_per_minuut(d, pd.Timestamp("2026-11-17 07:00", tz="UTC"))
    assert len(r) == int(d.t_s.max() // 60) + 1
    # tijdens de pauze (minuut 61-79) staat de loper stil op dezelfde plek
    p = r.loc[61:78]
    assert (p["snelheid_ms"] < 0.05).all()
    assert p["lon"].nunique() == 1
    assert r.loc[10:50, "snelheid_ms"].between(2.4, 2.6).all()


def test_weer_langs_route_en_cache(tmp_path):
    d = synthetische_rit()
    r = rw.route_per_minuut(d, pd.Timestamp("2026-11-17 07:00", tz="UTC"))
    teller = []
    haal = lambda *a: nep_haal(*a, teller=teller)
    w, cellen = rw.weer_langs_route(r, "Africa/Casablanca", cache=tmp_path, haal=haal)
    assert len(cellen) >= 2 and len(teller) == len(cellen)
    for k in ("T", "RH", "MRT", "wind_1_5m", "WBGT", "T_globe"):
        assert w[k].notna().all(), k
    assert all(c.kustcorrectie.startswith("overgeslagen") for c in cellen)
    assert sum(c.minuten for c in cellen) == len(r)
    # tweede keer: alles uit de cache, geen aanvragen, zelfde weer
    w2, c2 = rw.weer_langs_route(r, "Africa/Casablanca", cache=tmp_path, haal=haal)
    assert len(teller) == len(cellen)
    assert all(c.uit_cache for c in c2)
    np.testing.assert_allclose(w["WBGT"], w2["WBGT"], atol=1e-6)


def test_inspanning_helling_en_ondergrond():
    r = pd.DataFrame({"snelheid_ms": [1.2] * 20, "hoogte_abs_m": np.arange(20) * 3.6})  # 5 % bergop
    vlak = fr.inspanning(r, "verhard", helling=False)["met"]
    berg = fr.inspanning(r, "verhard", helling=True)["met"]
    zand = fr.inspanning(r, "zand", helling=False)["met"]
    assert (berg.iloc[3:-3] > vlak.iloc[3:-3] + 1.0).all()       # ACSM: +1,8*72*0,05/3,5 = 1,85 MET
    np.testing.assert_allclose(zand - 1.5, 1.2 * (vlak - 1.5))
    stil = fr.inspanning(pd.DataFrame({"snelheid_ms": [0.0] * 5}), "zand")["met"]
    assert (stil == 1.5).all()


def test_weer_minuut_zelfde_als_uurweer():
    """De nieuwe ingang (weer per minuut) geeft hetzelfde als het bestaande pad."""
    start = pd.Timestamp("2026-07-01 09:00")
    idx = pd.date_range(start - pd.Timedelta(hours=2), start + pd.Timedelta(hours=3), freq="h")
    weer = pd.DataFrame({"T_air_urban": np.linspace(20, 26, len(idx)), "RH": 50.0,
                         "MRT": np.linspace(30, 45, len(idx)), "wind_10m": 3.0}, index=idx)
    n = 40
    min_ = pd.DataFrame({"snelheid_ms": [2.8] * n, "met": [9.0] * n})
    p = hr.Persoon("man", 40, 180, 75, 0.2)
    a = hr.reconstrueer_varianten(p, min_, weer, start, ["B3"], {"populatie": 45.0}, n_ensemble=2)
    wm = hr.weer_per_minuut(weer, start, n)
    b = hr.reconstrueer_varianten(p, min_, None, None, ["B3"], {"populatie": 45.0}, n_ensemble=2,
                                  weer_minuut=wm)
    np.testing.assert_allclose(a["B3"].centraal["t_rect"], b["B3"].centraal["t_rect"])
    with pytest.raises(ValueError):
        hr.reconstrueer_varianten(p, min_, None, None, ["B3"], {"populatie": 45.0}, n_ensemble=1,
                                  weer_minuut=wm.iloc[:10])


def test_analyse_van_begin_tot_eind(tmp_path, monkeypatch):
    import fit_lezer as fl
    d = synthetische_rit(n_s=2 * 3600, pauze=(2400, 3000))
    d["t_min"] = d["t_s"] / 60

    def nep_lees(pad, code, met_gps=False):
        assert met_gps
        return fl.FitRit(code=code, data=d, meta={"gps_overgenomen": True, "start_utc": "2026-11-17 07:00:00",
                                                    "utc_offset_uur": 0.0, "vo2max_garmin_schatting": None},
                         verslag=pd.DataFrame(), delen=pd.DataFrame())
    monkeypatch.setattr(fl, "lees_fit", nep_lees)
    persoon = dict(code="T01", geslacht="man", leeftijd=33, lengte_cm=186, gewicht_kg=83, vo2max=45,
                   drank_ml=1000)
    g = fr.analyseer("nep.fit", persoon, tmp_path, fr.Opties(n_ensemble=3), haal=nep_haal)
    t = g["tijdreeks"]
    assert len(t) == int(d.t_s.max() // 60) + 1
    assert t["model_kern"].between(36.5, 41).all()
    assert g["vo2max_bron"] == "ingevoerd"
    assert g["horloge"]["max"] == 35.0
    assert g["etappe"]["stilstand_min"] >= 9
    uit = fr.maak_uitvoer(g)
    for k in ("excel", "rapport"):
        assert Path(uit[k]).exists()
    assert Path(uit["figuren"]["route"]).exists() and Path(uit["figuren"]["verloop"]).exists()


@pytest.mark.skipif(not os.environ.get("FIT_TEST_BESTAND"), reason="FIT_TEST_BESTAND niet gezet")
def test_lees_fit_gps_alleen_op_verzoek():
    import fit_lezer as fl
    pad = os.environ["FIT_TEST_BESTAND"]
    zonder = fl.lees_fit(pad, "X")
    assert not {"lat", "lon", "hoogte_abs_m"} & set(zonder.data.columns)
    assert not zonder.meta["gps_overgenomen"]
    met = fl.lees_fit(pad, "X", met_gps=True)
    if met.meta["gps_overgenomen"]:
        assert met.data["lat"].between(-90, 90).all()
        assert "position_lat" in met.verslag.set_index("bericht").loc["record", "overgenomen"]
