"""UTCI validity must cover vapour pressure, not wind alone. [2026-12-24]

Locks README issue 30. The flag used to read wind only, so every hour above
50 hPa water-vapour pressure -- the hot, humid hours of a warming climate --
was NaN in the UTCI column and left the annual maximum without a trace.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import thermal_env as te
from pythermalcomfort.models import utci

ok = 0
fail = []


def check(naam, voorwaarde):
    global ok
    if voorwaarde:
        ok += 1
        print(f"  [OK ] {naam}")
    else:
        fail.append(naam)
        print(f"  [FAIL] {naam}")


def _utci(ta, rh, v):
    r = utci(tdb=ta, tr=ta, v=np.clip(v, 0.5, 17.0), rh=rh)
    return np.asarray(r.utci if hasattr(r, 'utci') else r, float)


print(__doc__)

# 1. vapour pressure matches the library's own quantity (it bounds pa at 5 kPa)
ta = np.array([25.0, 30.0, 35.0, 40.0, 45.0])
rh = np.array([50.0, 90.0, 90.0, 70.0, 90.0])
v = np.full(5, 4.0)
pa = te.utci_dampdruk_hpa(ta, rh)
check("vapour pressure rises with temperature and humidity", bool(np.all(np.diff(pa) > 0)))
check("35 degC / RH 90 % is just over the 50 hPa limit", 50.0 < pa[2] < 51.0)
check("25 degC / RH 50 % is well inside", pa[0] < 20.0)

# 2. the flag agrees with the library EXACTLY -- the whole point of reading
#    validity off the library's own answer instead of a duplicated formula
u = _utci(ta, rh, v)
g = te.utci_geldigheid(ta, ta, v, rh, utci_standaard=u)
check("flag matches the library's NaN pattern exactly",
      bool(np.array_equal(g['geldig'], ~np.isnan(u))))
check("hot humid hours are flagged invalid, not valid",
      bool(not g['geldig'][2] and not g['geldig'][3] and not g['geldig'][4]))
check("vapour pressure is the named reason", bool(not g['damp_ok'][2] and g['wind_ok'][2]))

# 3. wind still counts -- the old behaviour is kept, not replaced
w = np.array([0.1, 4.0, 25.0, 4.0, 4.0])
rh_koel = np.full(5, 50.0)
ta_koel = np.full(5, 20.0)
g2 = te.utci_geldigheid(ta_koel, ta_koel, w, rh_koel,
                        utci_standaard=_utci(ta_koel, rh_koel, w))
check("wind below 0.5 m/s is still invalid", bool(not g2['geldig'][0]))
check("wind above 17 m/s is still invalid", bool(not g2['geldig'][2]))
check("ordinary wind stays valid", bool(g2['geldig'][1] and g2['geldig'][3]))

# 4. without the library's answer the breakdown alone must give the same verdict
g3 = te.utci_geldigheid(ta, ta, v, rh)
check("breakdown alone agrees with the library's verdict",
      bool(np.array_equal(g3['geldig'], ~np.isnan(u))))

# 5. the reason line names the vapour pressure and counts the hours
reden = te.utci_reden(g)
check("reason line names vapour pressure", 'vapour pressure' in reden)
check("reason line counts the invalid hours", '3 of 5' in reden)
check("a fully valid set says so", 'all 5 hours' in te.utci_reden(g2) or
      'within the applicability limits' in te.utci_reden(
          te.utci_geldigheid(ta_koel, ta_koel, np.full(5, 4.0), rh_koel)))

# 6. the limit constants are the library's, not invented
check("vapour-pressure limit is 50 hPa (= 5 kPa)", te.UTCI_PA_LIMIET_HPA == 50.0)
check("wind limits are 0.5 to 17 m/s", te.UTCI_WIND_LIMIET == (0.5, 17.0))

# 7. wind and vapour pressure must be reported APART: a wind-clipped hour keeps
#    a value, a vapour hour is NaN and vanishes from the maximum. The suite's own
#    36-year Dutch record is entirely wind, so conflating them overstates it.
import pandas as pd
import Klimatos_ClimateShift as kc
import io as _io
import contextlib

def _melding(damp, wind):
    a = pd.DataFrame({"UTCI_uren_ongeldig": [damp + wind], "UTCI_uren_damp": [damp],
                      "UTCI_uren_wind": [wind], "n_hours": [8760],
                      "UTCI_max": [43.0], "UTCI_max_extrap": [43.0 if damp == 0 else 49.0]},
                     index=[2020])
    buf = _io.StringIO()
    with contextlib.redirect_stdout(buf):
        kc.utci_censuur_melden(a)
    return buf.getvalue()

alleen_wind = _melding(0, 400)
met_damp = _melding(40, 400)
check("wind-only record is not called censored",
      'LOWER' not in alleen_wind and 'maxima are complete' in alleen_wind)
check("wind-only record does not trigger the do-not-read warning",
      'DO NOT read' not in alleen_wind)
check("wind-only record still reports the clipping", 'wind outside' in alleen_wind)
check("vapour hours do trigger the warning", 'DO NOT read' in met_damp
      and 'LOWER' in met_damp)
check("a clean record says so", 'inside the applicability limits' in _melding(0, 0))

print()
if fail:
    print(f"{len(fail)} CHECK(S) FAILED: " + "; ".join(fail))
    sys.exit(1)
print(f"ALL {ok} CHECKS PASSED")
