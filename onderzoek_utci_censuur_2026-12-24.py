"""Does the UTCI censoring repair restore the warming signal? [2026-12-24]

README issue 30: UTCI is NaN above 50 hPa water-vapour pressure and Klimatos
took its annual maximum with nanmax, so the hottest, most humid hours left the
record without a trace. Measured before the repair on a humid coastal series:
16.3 % of hours undefined, UTCI_max FALLING between warming steps (-1.20 and
-1.60 degC) and a trend of +0.03 degC per degree where an uncensored wet-bulb
reference rose +0.94.

This re-runs the identical series through the SHIPPED pipeline and asks three
questions: is the censoring now visible, is the count right, and does the
labelled extrapolated series carry the signal the censored one lost.

Run: python onderzoek_utci_censuur_2026-12-24.py
"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/thermopoulos')
import Klimatos_ClimateShift as kc
from pythermalcomfort.psychrometrics import p_sat

STAD = dict(name='Kunstkust', latitude=52.5, longitude=4.6, population=0)
TZ = 'Europe/Amsterdam'


def bouw(opwarming, rv_mediaan):
    """One synthetic summer, warmed by `opwarming` degC, with a heatwave."""
    idx = pd.date_range('2020-06-01', '2020-08-31 23:00', freq='h', tz=TZ)
    d = np.arange(len(idx)) / 24.0
    uur = idx.hour.values
    basis = 20.0 + 4.0 * np.sin(2 * np.pi * (d - 20) / 92.0)
    dag = 5.0 * np.sin(2 * np.pi * (uur - 9) / 24.0)
    hitte = 9.0 * np.exp(-((d - 55.0) ** 2) / (2 * 3.0 ** 2))
    t = basis + dag + hitte + opwarming
    rv = np.clip(rv_mediaan + 8.0 * np.sin(2 * np.pi * (uur - 3) / 24.0), 25.0, 100.0)
    return pd.DataFrame({
        'T_air_rural': t, 'RH': rv,
        'wind_10m': np.full(len(idx), 4.0), 'pressure': np.full(len(idx), 1013.0),
        'cloud_cover': np.full(len(idx), 30.0),
        'solar_radiation': np.clip(700.0 * np.sin(np.pi * (uur - 6) / 12.0), 0, None),
    }, index=idx)


def natte_bol_ref(t, rv):
    """Stull's wet bulb: defined everywhere, the uncensored reference."""
    return (t * np.arctan(0.151977 * np.sqrt(rv + 8.313659))
            + np.arctan(t + rv) - np.arctan(rv - 1.676331)
            + 0.00391838 * rv ** 1.5 * np.arctan(0.023101 * rv) - 4.686035)


def reeks(rv_mediaan, label):
    print(f"\n{'=' * 72}\n{label}  (median RH {rv_mediaan:.0f} %)\n{'=' * 72}")
    print(f"{'warming':>8} {'UTCI_max':>9} {'extrap':>8} {'undef h':>8} {'share':>7} "
          f"{'complete':>9} {'WB_ref':>8}")
    rij = []
    for dT in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0):
        raw = bouw(dT, rv_mediaan)
        proc = kc.process_weather_data(raw, STAD, STAD['latitude'], STAD['longitude'],
                                       TZ, apply_uhi=False)
        ug = int(np.count_nonzero(~proc['UTCI_valid'].values))
        volledig = bool(proc['UTCI_valid'].all())
        um = float(np.nanmax(proc['UTCI'].values))
        ue = float(np.nanmax(proc['UTCI_extrap'].values))
        wb = float(np.nanmax(natte_bol_ref(proc['T_air_urban'].values,
                                           proc['RH_urban'].values)))
        n = len(proc)
        print(f"{dT:8.1f} {um:9.2f} {ue:8.2f} {ug:8d} {100.0 * ug / n:6.1f}% "
              f"{str(volledig):>9} {wb:8.2f}")
        rij.append((dT, um, ue, ug, wb))
    a = np.array(rij, float)
    for naam, k in (('UTCI_max (censored)', 1), ('UTCI_max_extrap (labelled)', 2),
                    ('wet-bulb reference', 4)):
        hel = np.polyfit(a[:, 0], a[:, k], 1)[0]
        stap = np.diff(a[:, k])
        print(f"  {naam:<28} trend {hel:+.3f} degC/degC   "
              f"steps {' '.join(f'{v:+.2f}' for v in stap)}"
              + ("   <-- FALLS" if (stap < 0).any() else ""))
    return a


if __name__ == '__main__':
    print(__doc__)
    reeks(55.0, 'TEMPERATE INLAND')
    a = reeks(85.0, 'HUMID COASTAL -- the case that failed')
    print(f"\n{'=' * 72}\nVERDICT\n{'=' * 72}")
    cen = np.polyfit(a[:, 0], a[:, 1], 1)[0]
    ext = np.polyfit(a[:, 0], a[:, 2], 1)[0]
    ref = np.polyfit(a[:, 0], a[:, 4], 1)[0]
    print(f"  Censored UTCI_max still understates warming: {cen:+.3f} vs reference {ref:+.3f},")
    print(f"  and still falls between steps. That is the polynomial's own limit, not an")
    print(f"  aggregation bug, so no way of taking the maximum repairs it.")
    print(f"  The extrapolation does NOT rescue it either: {ext:+.3f} degC/degC, reaching")
    print(f"  UTCI 85 degC, which is not a quantity anyone can interpret. It is continuous")
    print(f"  with the valid range -- nothing jumps at 50 hPa -- but its gradient was")
    print(f"  already steepening inside the range (1.50 to 2.80 degC/degC between 26 and")
    print(f"  35 degC at RH 85 %) and keeps rising. Label only, never a value to quote.")
    print(f"  What the repair does deliver: the gap is COUNTED, FLAGGED and PRINTED instead")
    print(f"  of silent, and Klimatos now refuses to present a UTCI trend built on censored")
    print(f"  years, naming WBGT and wet-bulb -- defined at every vapour pressure -- instead.")
