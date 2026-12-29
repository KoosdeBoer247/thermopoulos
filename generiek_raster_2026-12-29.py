# [2026-12-29] Precomputed grid for the interactive page: a GENERIC 16 km event.
#
# Not a particular race. Representative conditions held fixed (RH 55 %, wind
# 3 m/s at 10 m, mid-latitude, 14:00 start, mid-July sun) and the air
# temperature SOLVED so that each level lands on its target WBGT. That way the
# page's one control is WBGT, which is what an organiser can measure on the day,
# and nothing else moves underneath it.
#
# Everything the page shows comes from here, so the page cannot drift from the
# suite: the calibration values and the commit are written into the JSON and
# displayed in its footer.
import sys, json, subprocess, warnings, numpy as np, pandas as pd
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de
import risicoprofiel as rp

TZ, KM, START, N, SEED = 'Europe/Amsterdam', 16.0, '14:00', 700, 42
LAT, LON, DATUM = 52.0, 5.0, '2024-07-15'
RV, WIND10 = 55.0, 3.0
DOELEN = (18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 32.0, 34.0)
RNG = np.random.default_rng(20261229)


def weerframe(t_air):
    idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h')
    hr = np.asarray(idx.hour, float)
    sw = np.where((hr >= 5) & (hr <= 21), np.clip(820*np.sin(np.pi*(hr-5)/16.0), 0, None), 0.0)
    return pd.DataFrame({'T_air_rural': t_air, 'RH': RV, 'pressure': 1015.0,
                         'wind_10m': WIND10, 'solar_radiation': sw,
                         'cloud_cover': 25.0}, index=idx)


def verwerk(t_air):
    proc = de.process_weather_data(weerframe(t_air), {"population": 0}, LAT, LON, TZ,
                                   coastal_active=False, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ)
    uu = int(START.split(':')[0]); vn = slice(uu, uu + 2)
    return proc, float(np.nanmean(proc['WBGT'].iloc[vn].values)), vn


def los_op(doel):
    lo, hi = -5.0, 55.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        _, w, _ = verwerk(mid)
        if w < doel:
            lo = mid
        else:
            hi = mid
        if abs(w - doel) < 0.01:
            break
    return 0.5 * (lo + hi)


def niveau(doel):
    t_air = los_op(doel)
    proc, wbgt, vn = verwerk(t_air)
    t_lucht = float(np.nanmean(proc['T_air_urban'].iloc[vn].values))
    clo = float(hm.kleding_bij_temperatuur(t_lucht)[0])
    w = lui.Weer(df=proc, city={'name': 'generiek', 'population': 0}, lat=LAT, lon=LON,
                 tz=TZ, label='WBGT %.0f' % doel, aqi=1)
    inv = u.PopInvoer(evenement='generiek16', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo, profiel=1,
                      eindpunt='ehs', datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, w, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    pop = list(t.populatie)

    T = np.array([max([float(x.get('t_rect', -99)) for x in r] +
                      [float(r[-1].get('t_rect_piek_postfinish') or -99)]) for r in res], float)
    R = np.array([min([float(x.get('co_reserve', np.inf)) for x in r
                       if np.isfinite(float(x.get('co_reserve', np.nan)))] or [np.nan]) for r in res], float)
    R = np.where(np.isnan(R), 2.0, R)
    W = np.array([float(r[-1].get('water_loss_pct', 0.0)) for r in res], float)
    cl = lambda x: np.clip(x, 0.0, None); wt = hm.Z_WEIGHTS
    Z = wt[0]*cl(T-39.5) + wt[1]*cl(T-40.5) + wt[2]*cl(2.0-R) + wt[3]*cl(W-3.0)
    band = hm.bandverdeling(T)
    ken = rp.kenmerken(pop)
    kand, _ = rp.belast(res, 'stopkandidaat')
    kern, _ = rp.belast(res, 'kern')
    regel = {}
    for naam, lab in (('stopkandidaat', kand), ('kern', kern)):
        r = rp.zoek_regel(ken, lab) if 0 < lab.sum() < len(lab) else None
        regel[naam] = (None if r is None else
                       dict(regel=[[a, b, float(c)] for a, b, c in r['regel']],
                            gemarkeerd=int(r['gemarkeerd']), raak=float(r['raak']),
                            gevangen=float(r['gevangen']), basis=float(r['basis']),
                            n_toets=int(r['n_toets'])))
    print('  WBGT %.1f | lucht %.2f C, clo %.4f | piek mediaan %.2f | band %.1f/%.1f/%.1f | '
          'kandidaat %.1f %%, kern %.1f %%'
          % (wbgt, t_lucht, clo, float(np.nanmedian(T)), band['gevalideerd'],
             band['verhoogde_onzekerheid'], band['geen_fysiologie'],
             100*kand.mean(), 100*kern.mean()), flush=True)
    return dict(doel=doel, wbgt=wbgt, t_lucht=t_lucht, clo=clo, Z=Z, T=T,
                leeftijd=np.array([k['leeftijd'] for k in ken], float),
                tempo=np.array([k['tempo_min_per_km'] for k in ken], float),
                BMI=np.array([k['BMI'] for k in ken], float),
                man=np.array([k['geslacht'] == 'male' for k in ken], bool),
                kand=kand, kern=kern, band=band, regel=regel)


if __name__ == '__main__':
    print(__doc__)
    niveaus = [niveau(d) for d in DOELEN]
    np.save('generiek_raster_2026-12-29.npy', np.array(niveaus, dtype=object), allow_pickle=True)
    print('raster klaar: %d niveaus, N=%d' % (len(niveaus), N))
