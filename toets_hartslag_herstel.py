# -*- coding: utf-8 -*-
"""
toets_hartslag_herstel.py -- controle van het hartslagherstel met twee
tijdconstanten (hestia_reconstructie.HR_HERSTEL) op FIT-bestanden [2026-12-12].

De huidige instelling is geschat op EEN loper. Dit script rekent voor elke
opgegeven loper de centrale HESTIA-run na en zoekt per loper de instelling
met de kleinste gemiddelde absolute fout (model - horloge) over de stops en de
eerste 5 minuten erna. Het looptekort (lopen na de eerste 5 min) staat apart in
de uitvoer: het herstel hoort dat niet te veranderen. Daarna: de mediaan over de
lopers, en per loper de fout met de huidige instelling en zonder herstel.
De hartreserve wordt niet gebruikt (het herstel werkt alleen op de hartslag).

Gebruik:
    python toets_hartslag_herstel.py lopers.json [uitmap]

lopers.json: een lijst met per loper
    {"fit": "pad/naar/bestand.fit", "ondergrond": "zand",
     "persoon": {"code": "L01", "geslacht": "man", "leeftijd": 33, "lengte_cm": 186,
                 "gewicht_kg": 83, "kleding": "hardloop kort", "hitte_gewend": false,
                 "vo2max": 38.7, "hr_max": 185, "hr_rust": 43, "drank_ml": 4500}}
Uitvoer (zonder GPS): herstel_per_loper.csv en herstel_samenvatting.json.
"""
from __future__ import annotations

import contextlib
import io
import itertools
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOSTER = {
    "tau_stijg_min": [0.5, 1.0, 1.5, 2.0],
    "tau_snel_min": [1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 15.0],
    "tau_traag_min": [30, 60, 90, 120, 180, 240, 360],
    "aandeel_traag": [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
}
STIL_MS = 0.3


def _masker(v: np.ndarray, hr_meting: np.ndarray) -> np.ndarray:
    stil = v < STIL_MS
    loop = np.zeros(len(v), int)
    for i in range(1, len(v)):
        loop[i] = loop[i - 1] + 1 if stil[i] == stil[i - 1] else 0
    return (stil | (~stil & (loop < 5))) & np.isfinite(hr_meting)


def loper_gegevens(item: dict, uitmap: Path) -> dict:
    """Centrale run van een loper: snaps, persoon, gemeten hartslag, snelheid."""
    import fit_route as fr
    import hestia_reconstructie as hr
    vang = {}
    orig = hr.hartslag

    def grijp(p, snaps, vo2, herstel=None):
        vang.setdefault("p", p)
        vang.setdefault("snaps", snaps)
        vang.setdefault("vo2", vo2)
        return orig(p, snaps, vo2, herstel)

    hr.hartslag = grijp
    try:
        o = fr.Opties(ondergrond=item.get("ondergrond", "verhard"), n_ensemble=1, kaart=False,
                      cache=item.get("cache"))
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore")
            g = fr.analyseer(item["fit"], item["persoon"], uitmap, o)
    finally:
        hr.hartslag = orig
    t = g["tijdreeks"].reset_index(drop=True)
    vo2 = float(item["persoon"].get("vo2max") or vang["vo2"])
    return {"code": g["code"] if "code" in g else item["persoon"].get("code", "?"), "datum": g.get("datum"),
            "p": vang["p"], "snaps": vang["snaps"], "vo2": vo2,
            "hr": t["hartslag"].to_numpy(dtype=float), "v": t["snelheid_ms"].fillna(0).to_numpy(dtype=float)}


def fout(d: dict, par: dict | None, alleen_stops: bool = True) -> tuple:
    import hestia_reconstructie as hr
    oud = dict(hr.HR_HERSTEL)
    try:
        if par is None:
            h = hr.hartslag(d["p"], d["snaps"], d["vo2"], herstel=False)
        else:
            hr.HR_HERSTEL.update(par)
            h = hr.hartslag(d["p"], d["snaps"], d["vo2"], herstel=True)
    finally:
        hr.HR_HERSTEL.clear()
        hr.HR_HERSTEL.update(oud)
    e = h["hr"].to_numpy() - d["hr"]
    m = _masker(d["v"], d["hr"]) if alleen_stops else np.isfinite(d["hr"])
    return float(np.abs(e[m]).mean()), float(e[m].mean()), int(m.sum())


def _bias_lopen(d: dict) -> float:
    """Model min horloge tijdens lopen, na de eerste 5 min (zonder herstel; diagnose ondergrond/VO2max)."""
    import hestia_reconstructie as hr
    h = hr.hartslag(d["p"], d["snaps"], d["vo2"], herstel=False)["hr"].to_numpy()
    stil = d["v"] < STIL_MS
    loop = np.zeros(len(stil), int)
    for i in range(1, len(stil)):
        loop[i] = loop[i - 1] + 1 if stil[i] == stil[i - 1] else 0
    m = ~stil & (loop >= 5) & np.isfinite(d["hr"])
    return float((h - d["hr"])[m].mean()) if m.any() else float("nan")


def schat(d: dict) -> dict:
    beste = None
    for combi in itertools.product(*ROOSTER.values()):
        par = dict(zip(ROOSTER.keys(), combi))
        mae = fout(d, par)[0]
        if beste is None or mae < beste[0]:
            beste = (mae, par)
    return {**beste[1], "mae_stops": round(beste[0], 2)}


def main(argv) -> int:
    import hestia_reconstructie as hr
    lijst = json.load(open(argv[1], encoding="utf-8"))
    uitmap = Path(argv[2] if len(argv) > 2 else "herstel_toets")
    uitmap.mkdir(parents=True, exist_ok=True)
    huidig = {k: hr.HR_HERSTEL[k] for k in ROOSTER}
    rijen = []
    for item in lijst:
        d = loper_gegevens(item, uitmap)
        b = schat(d)
        zonder, nu = fout(d, None), fout(d, huidig)
        rijen.append({"code": d["code"], "datum": d["datum"], "minuten_stops": zonder[2],
                      "mae_zonder": round(zonder[0], 2), "bias_zonder": round(zonder[1], 2),
                      "mae_huidig": round(nu[0], 2), "bias_huidig": round(nu[1], 2),
                      "mae_alles_zonder": round(fout(d, None, False)[0], 2),
                      "mae_alles_huidig": round(fout(d, huidig, False)[0], 2),
                      "bias_lopen": round(_bias_lopen(d), 2), **{f"beste_{k}": v for k, v in b.items()}})
        print(rijen[-1], flush=True)
    df = pd.DataFrame(rijen)
    df.to_csv(uitmap / "herstel_per_loper.csv", index=False)
    med = {k: float(df[f"beste_{k}"].median()) for k in ROOSTER}
    samen = {"n_registraties": len(df), "n_lopers": int(df["code"].nunique()), "huidig": huidig,
             "mediaan_beste": med,
             "let_op": "tau_traag is alleen te bepalen als er stops zijn die langer duren dan die tijdconstante; "
                       "ligt de beste waarde op de rand van het rooster, dan is hij niet bepaald."}
    json.dump(samen, open(uitmap / "herstel_samenvatting.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps(samen, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
