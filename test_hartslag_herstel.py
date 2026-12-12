# -*- coding: utf-8 -*-
"""
test_hartslag_herstel.py -- checks for the two-time-constant heart-rate
recovery in hestia_reconstructie (2026-12-12, exploratory).

    PYTHONPATH=. python3 test_hartslag_herstel.py
"""
import warnings

import numpy as np

warnings.simplefilter("ignore")
import hestia_reconstructie as hr                 # noqa: E402
from HESTIA_CVR_Module_v2 import JOS3Outputs      # noqa: E402

FOUT = []


def check(naam, ok, info=""):
    print(f"[{'OK ' if ok else 'FOUT'}] {naam}" + (f"  ({info})" if info else ""))
    if not ok:
        FOUT.append(naam)


c = hr.HR_HERSTEL
a, tf, ts = c["aandeel_traag"], c["tau_snel_min"], c["tau_traag_min"]

# 1. the MET filter
check("constante MET blijft gelijk", np.allclose(hr.met_hartslag(np.full(30, 7.0)), 7.0))
met = np.r_[np.full(60, 8.0), np.full(60, 1.2)]
m = hr.met_hartslag(met)
na1 = m[60]
verwacht = 1.2 + (1 - a) * 6.8 * np.exp(-1 / tf) + a * 6.8 * np.exp(-1 / ts)
check("eerste minuut na de stop: twee takken", abs(na1 - verwacht) < 1e-9, f"{na1:.3f}")
check("na 10 min: snelle tak weg, trage nog bijna heel",
      abs(m[69] - (1.2 + a * 6.8 * np.exp(-10 / ts))) < 0.01, f"{m[69]:.2f}")
op = hr.met_hartslag(np.r_[np.full(30, 1.2), np.full(30, 8.0)])
check("stijgen gaat met tau_stijg (na 5 min > 90 %)", op[34] > 1.2 + 0.9 * 6.8, f"{op[34]:.2f}")

# 2. heart rate: recovery only on HR, not on the reserve
p = hr.Persoon(geslacht="man", leeftijd=35, lengte_cm=180, gewicht_kg=75, clo=0.3, hitte_gewend=False,
               drank_ml=0.0, hr_max=185, hr_rust=50)
snaps = [JOS3Outputs(t_min=i, cardiac_output=0.0, t_core_mean=38.2, t_cb=38.2, weight_loss_g_s=0.5,
                     bf_skin_total=0.0, bf_ava_hand=0.5, bf_ava_foot=0.5, current_met=float(x),
                     t_skin_mean=34.0) for i, x in enumerate(met)]
h1 = hr.hartslag(p, snaps, 45.0)
h0 = hr.hartslag(p, snaps, 45.0, herstel=False)
check("zonder herstel: hr == hr_direct", np.allclose(h0["hr"], h0["hr_direct"]))
check("met herstel: hartslag hoger in de pauze", float(h1["hr"].iloc[70]) > float(h0["hr"].iloc[70]) + 5,
      f"{h0['hr'].iloc[70]:.0f} -> {h1['hr'].iloc[70]:.0f} /min")
check("hartreserve verandert niet door het herstel", np.allclose(h1["co_reserve"], h0["co_reserve"]))
check("tijdens gelijkmatig lopen geen verschil", abs(float(h1["hr"].iloc[50] - h0["hr"].iloc[50])) < 0.5)

print("\nALLES OK" if not FOUT else f"\n{len(FOUT)} FOUT(EN): {FOUT}")
raise SystemExit(1 if FOUT else 0)
