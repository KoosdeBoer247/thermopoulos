"""[2026-12-07] Natural wet bulb (Liljegren et al. 2008) for WBGT, and the 1.5 m
wind after Liljegren / EPA-454/5-99-005 (thermal_env.py).

The implementation follows the equations of Liljegren's C code Twb() (as
distributed with pywbgt 3.0.7, src/liljegren_c.c). That code itself is not run
here; the checks below test physical properties and fixed reference values of
this implementation, so that any later change shows up:
  1. without radiation the model's psychrometric wet bulb agrees with the Stull
     approximation used before (pythermalcomfort) within its known error;
  2. at night the natural wet bulb is close to the psychrometric one (within
     -0.6 .. +0.4 C);
  3. in sun the natural wet bulb is warmer, more so with stronger sun and with
     less wind, and never above the air temperature by more than a few degrees;
  4. WBGT = 0.7 Tnwb + 0.2 Tg + 0.1 Ta, and the Data Engine uses it;
  5. the 1.5 m wind: power law, urban exponent for z0 >= 0.5 m, minimum 0.13
     m/s, no more collapse to 10 % of the 10-m wind in dense urban terrain;
  6. frozen reference values of this implementation (regression check).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import thermal_env as te

fails = []


def check(naam, ok, info=""):
    print(("  ok    " if ok else "  FOUT  ") + naam + (f"  ({info})" if info else ""))
    if not ok:
        fails.append(naam)


from pythermalcomfort.psychrometrics import wet_bulb_tmp

# 1. psychrometric vs Stull --------------------------------------------------------
rng = np.random.default_rng(7)
n = 1500
T, RH = rng.uniform(15, 40, n), rng.uniform(30, 90, n)
ps = np.array([te._twb_liljegren(t, r, 1013, 2.0, 0, 0, straling=False) for t, r in zip(T, RH)])
st = np.array([float(wet_bulb_tmp(tdb=t, rh=r)) for t, r in zip(T, RH)])
# Stull (2011) itself is an approximation with errors of up to about 1 C
check("psychrometric wet bulb vs Stull (15-40 C, 30-90 %): mean |diff| < 0.4 C, max < 1.5 C",
      np.nanmean(np.abs(ps - st)) < 0.4 and np.nanmax(np.abs(ps - st)) < 1.5,
      f"mean {np.nanmean(np.abs(ps - st)):.2f}, max {np.nanmax(np.abs(ps - st)):.2f}")

# 2. night --------------------------------------------------------------------------
nacht = [te._twb_liljegren(t, r, 1013, 2.0, 0, 0) - te._twb_liljegren(t, r, 1013, 2.0, 0, 0, straling=False)
         for t, r in zip(T[:200], RH[:200])]
# at night the wick gains long-wave radiation when it is much cooler than the air (dry air)
check("night: natural - psychrometric within -0.6 .. +0.4 C", -0.6 < min(nacht) and max(nacht) < 0.4,
      f"{min(nacht):.2f} .. {max(nacht):.2f}")

# 3. sun ------------------------------------------------------------------------------
f = lambda g, v: float(te.natuurlijke_natte_bol(30, 50, 1013, v, g, 60))
check("sun warms the natural wet bulb (0 < 300 < 600 < 900 W/m2)", f(0, 1) < f(300, 1) < f(600, 1) < f(900, 1),
      f"{f(0, 1):.2f} {f(300, 1):.2f} {f(600, 1):.2f} {f(900, 1):.2f}")
check("more wind, cooler natural wet bulb in sun (0.5 > 2 > 5 m/s)", f(800, 0.5) > f(800, 2) > f(800, 5),
      f"{f(800, 0.5):.2f} {f(800, 2):.2f} {f(800, 5):.2f}")
check("natural wet bulb stays below air temperature at 30 C / 50 % in strong sun", f(900, 0.5) < 30.0)

# 4. WBGT -----------------------------------------------------------------------------
w = float(te.wbgt_buiten(30, 50, 1013, 1.0, 800, 60, 45.0))
check("WBGT = 0.7 Tnwb + 0.2 Tg + 0.1 Ta", abs(w - (0.7 * f(800, 1.0) + 0.2 * 45 + 3.0)) < 1e-9, f"{w:.2f}")
import pandas as pd
import Thermopoulos_Data_Engine as DE
idx = pd.date_range("2024-07-15 08:00", periods=8, freq="h", tz="Europe/Amsterdam")
df = pd.DataFrame({"T_air_rural": 30.0, "RH": 50.0, "pressure": 1013.0, "wind_10m": 3.0,
                   "solar_radiation": 750.0, "cloud_cover": 10.0}, index=idx)
pr = DE.process_weather_data(df, {"population": 0}, 52.1, 5.2, "Europe/Amsterdam", False, 0.1)
verw = 0.7 * pr["T_wetbulb_natural"] + 0.2 * pr["T_globe"] + 0.1 * pr["T_air_urban"]
check("Data Engine: WBGT from the natural wet bulb", np.allclose(pr["WBGT"], verw)
      and (pr["T_wetbulb_natural"] > pr["T_wetbulb"]).all())

# 5. wind ------------------------------------------------------------------------------
check("wind: rural neutral 3 m/s at 10 m -> 3*(0.15)^0.15 at 1.5 m",
      abs(te.wind_speed_at_height(3.0, 10, 1.5, 0.1) - 3 * 0.15 ** 0.15) < 1e-12)
check("wind: urban (z0 1.2 m) uses exponent 0.25, not 10 % of the 10-m wind",
      abs(te.wind_speed_at_height(3.0, 10, 1.5, 1.2) - 3 * 0.15 ** 0.25) < 1e-12
      and te.wind_speed_at_height(3.0, 10, 1.5, 1.2) > 0.5 * 3.0)
check("wind: minimum 0.13 m/s, NaN stays NaN",
      te.wind_speed_at_height(0.0, 10, 1.5, 0.1) == 0.13
      and np.isnan(te.wind_speed_at_height(np.array([np.nan]), 10, 1.5)[0]))

# 6. frozen reference values of this implementation ----------------------------------------
REF = [((30, 50, 1013, 1.0, 800, 60), 25.14), ((30, 50, 1013, 1.0, 0, 0), 21.97),
       ((25, 80, 1013, 3.0, 500, 40), 23.68), ((35, 30, 1000, 0.5, 900, 70), 26.35)]
for a, v in REF:
    t = float(te.natuurlijke_natte_bol(*a))
    check(f"reference Tnwb {a}", abs(t - v) < 0.01, f"{t:.3f} vs {v}")

print()
if fails:
    print(f"FOUT: {len(fails)} controle(s) mislukt: {fails}")
    sys.exit(1)
print("Alle controles geslaagd.")
