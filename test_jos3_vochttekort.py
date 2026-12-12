# -*- coding: utf-8 -*-
"""
test_jos3_vochttekort.py -- checks for the net fluid deficit -> JOS-3
thermoregulation coupling (jos3_leeftijd, 2026-12-12).

    PYTHONPATH=. python3 test_jos3_vochttekort.py
"""
import warnings

import numpy as np

warnings.simplefilter("ignore")
import hestia_model as hm          # noqa: E402
import jos3_leeftijd as jl         # noqa: E402

FOUT = []


def check(naam, ok, info=""):
    print(f"[{'OK ' if ok else 'FOUT'}] {naam}" + (f"  ({info})" if info else ""))
    if not ok:
        FOUT.append(naam)


def run(D, T, met=8.0, mins=60):
    jl.set_person(50, 35, "male", 0)
    m = hm.maak_jos3(height=1.78, weight=72, age=35, sex="male")
    for _ in range(mins):
        m.par = hm.jos3_par(m, met)
        m.tdb, m.tr, m.rh, m.v, m.clo = T, T, 50, 3.0, 0.3
        jl.set_deficit(D)
        m.simulate(times=1, dtime=60)
        jl.drip_take_rate(1)
    return m


# 1. the formula
check("geen effect tot 1 % tekort", jl.deficit_effect(1.0, 36.0) == (0.0, 1.0))
s, g = jl.deficit_effect(3.0, 35.0)
check("3 % bij warme huid: +0,12 degC drempel, zweetgevoeligheid x 0,88",
      abs(s - 0.12) < 1e-12 and abs(g - 0.88) < 1e-12, f"{s:.3f}, {g:.3f}")
check("plafond op 5 %", abs(jl.deficit_effect(9.0, 36.0)[0] - 0.24) < 1e-12)
check("huid 31 degC: half effect", abs(jl.deficit_effect(3.0, 31.0)[0] - 0.06) < 1e-12)
check("koele huid (28 degC): geen effect", jl.deficit_effect(4.0, 28.0) == (0.0, 1.0))
check("positieve balans: geen effect", jl.deficit_effect(-2.0, 36.0) == (0.0, 1.0))

# 2. zero deficit and switched off are bit-identical to the old behaviour
a = run(0.0, 22)
jl.DEHYD_ENABLED = False
b = run(4.0, 22)
jl.DEHYD_ENABLED = True
check("tekort 0 == koppeling uit", np.array_equal(a.t_core, b.t_core) and np.array_equal(a.t_skin, b.t_skin))

# 3. a deficit raises the core with a warm skin
c = run(4.0, 22)
d = float(hm.jos3_t_rect(c) - hm.jos3_t_rect(a))
check("4 % tekort, 22 degC: kern hoger", 0.05 < d < 0.4, f"{d:+.3f} degC")
check("laatste stap: drempelverschuiving gezet", jl.last_effect()[0] > 0, f"{jl.last_effect()[0]:.3f}")

# 4. cold: no effect (skin below 28 degC), and no shivering from the shift
e0, e4 = run(0.0, 0, met=1.5, mins=30), run(4.0, 0, met=1.5, mins=30)
check("koud (huid < 28 degC): geen drempelverschuiving meer", jl.last_effect() == (0.0, 1.0),
      f"huid {float(e4.t_skin_mean):.1f} degC")
check("koud: geen extra rillen of opwarming door het tekort",
      abs(float(hm.jos3_t_rect(e4) - hm.jos3_t_rect(e0))) < 0.05,
      f"{float(hm.jos3_t_rect(e4) - hm.jos3_t_rect(e0)):+.3f} degC (alleen de warme eerste minuten tellen)")

# 5. maak_jos3 resets the deficit
jl.set_deficit(3.0)
hm.maak_jos3(height=1.78, weight=72, age=35, sex="male")
check("maak_jos3 zet het tekort op 0", jl.current_deficit() == 0.0)

# 6. reconstruction: drinking lowers the core
import pandas as pd                # noqa: E402
import hestia_reconstructie as hr  # noqa: E402
n = 150
p = hr.Persoon(geslacht="man", leeftijd=35, lengte_cm=178, gewicht_kg=72, clo=0.3, hitte_gewend=False,
               drank_ml=0.0, hr_max=185, hr_rust=55)
w = pd.DataFrame({"T": np.full(n, 18.0), "RH": 50.0, "MRT": 40.0, "wind_1_5m": 1.5})
met, v = np.full(n, 9.0), np.full(n, 3.0)
d0, _ = hr._jos3_run(p, met, v, w, "B3", hr.Trekking(zweetfactor=0.8))
d1, _ = hr._jos3_run(p, met, v, w, "B3", hr.Trekking(zweetfactor=0.8), drink_g_per_min=np.full(n, 20.0))
check("reconstructie: drinken houdt de kern lager", d1["t_rect"].iat[-1] < d0["t_rect"].iat[-1] - 0.02,
      f"{d0['t_rect'].iat[-1]:.2f} -> {d1['t_rect'].iat[-1]:.2f}, tekort "
      f"{d0['netto_g_cum'].iat[-1] / 720:.1f} -> {d1['netto_g_cum'].iat[-1] / 720:.1f} %")
try:
    hr._jos3_run(p, met, v, w, "B3", hr.Trekking(), drink_g_per_min=np.zeros(5))
    check("drinkreeks met verkeerde lengte geweigerd", False)
except ValueError:
    check("drinkreeks met verkeerde lengte geweigerd", True)

print("\nALLES OK" if not FOUT else f"\n{len(FOUT)} FOUT(EN): {FOUT}")
raise SystemExit(1 if FOUT else 0)
