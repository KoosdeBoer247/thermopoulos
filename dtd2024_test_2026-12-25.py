# [2026-12-25] OUT-OF-SAMPLE TEST: Dam tot Damloop 2024.
#
# The Falmouth-only recalibration of today (gain 0.528760, intercept -7.296192)
# was fitted on eight Falmouth editions and has never seen this event. Neither
# had the old one (-8.720346, gain 1.0). So DtD 2024 tests both on the same
# physiology, and answers the question the recalibration raised: did it genuinely
# improve, or did it fit the curve it was given?
#
# Observed for DtD 2024, from GHOR Noord-Holland Noord and Le Champion:
#   hospital admissions   50 / 35,000 = 1.43 per 1000
#   first-aid contacts   150 / 35,000 = 4.29 per 1000 (an estimate)
#
# An EHS case is a subset of admissions -- someone with exertional heat stroke is
# taken to hospital -- so the falsifiable expectation is EHS <= 1.43 per 1000.
#
# Weather: DtD2024_Amsterdam_hindcast.xlsx, already processed by the Data Engine
# (Open-Meteo ERA5, 22-23 September 2024), so this runs offline.
#
# The suite's own note warns the DtD figure has a wide sampling margin (six seeds
# at n=1000 gave 0.56-2.17 per 1000), so this runs FOUR seeds and reports the
# spread. The old-against-new comparison is made WITHIN each seed, on identical
# runs, where the sampling noise cancels.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui

TZ, KM, START, N = 'Europe/Amsterdam', 16.1, '14:00', 500
LAT, LON = 52.3676, 4.9041
OUD = (-8.720346, 1.0)
NIEUW = (hm.COLLAPSE_ENDPOINTS['ehs']['intercept_kal'],
         hm.COLLAPSE_ENDPOINTS['ehs']['gain_kal'])
OUD_EHE = (-8.358135, 1.0)
NIEUW_EHE = (hm.COLLAPSE_ENDPOINTS['ehe']['intercept_kal'],
             hm.COLLAPSE_ENDPOINTS['ehe']['gain_kal'])


def weer():
    d = pd.read_excel('DtD2024_Amsterdam_hindcast.xlsx')
    d = d.set_index(pd.to_datetime(d['time'])).drop(columns=['time'])
    d.index = d.index.tz_localize(TZ)
    return d


def run(proc, seed):
    uu = int(START.split(':')[0])
    vn = slice(uu, uu + 2)
    t_lucht = float(np.nanmean(proc['T_air_urban'].iloc[vn].values))
    clo = float(hm.kleding_bij_temperatuur(t_lucht)[0])
    w = lui.Weer(df=proc, city={'name': 'Amsterdam', 'population': 0}, lat=LAT, lon=LON,
                 tz=TZ, label='DtD 2024', aqi=1)
    inv = u.PopInvoer(evenement='dtd2024', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo, profiel=1,
                      eindpunt='ehs', datum='2024-09-22', starttijd=START)
    t = u.bereid_voor(0, inv, w, N, seed, True)
    sp = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    T = np.array([max(x.get('t_rect', -99) for x in s) for s in sp], float)
    T = np.array([max(T[i], float(sp[i][-1].get('t_rect_piek_postfinish') or -99))
                  for i in range(len(sp))], float)
    R = np.array([min([float(x.get('co_reserve', np.inf)) for x in s
                       if np.isfinite(float(x.get('co_reserve', np.nan)))] or [np.nan]) for s in sp], float)
    R = np.where(np.isnan(R), 2.0, R)
    W = np.array([float(s[-1].get('water_loss_pct', 0.0)) for s in sp], float)
    cl = lambda x: np.clip(x, 0.0, None)
    wt = hm.Z_WEIGHTS
    Z = (wt[0]*cl(T-39.5) + wt[1]*cl(T-40.5) + wt[2]*cl(2.0-R) + wt[3]*cl(W-3.0))
    return dict(seed=seed, T=T, R=R, W=W, Z=Z, t_lucht=t_lucht, clo=clo,
                wbgt=float(np.nanmean(proc['WBGT'].iloc[vn].values)),
                rv=float(np.nanmean(proc['RH_urban'].iloc[vn].values)),
                wind=float(np.nanmean(proc['wind_10m'].iloc[vn].values)))


def tarief(Z, ai):
    a, g = ai
    return 1000.0 * (1.0 / (1.0 + np.exp(-(a + g * Z)))).mean()


if __name__ == '__main__':
    print(__doc__)
    proc = weer()
    rijen = []
    for seed in (42, 43, 44, 45):
        r = run(proc, seed); rijen.append(r)
        print('seed %d: T_lucht %.2f C, WBGT %.2f, RV %.1f %%, wind %.2f, clo %.4f | '
              'piekkern mediaan %.3f, boven 40,5 %.1f %%'
              % (seed, r['t_lucht'], r['wbgt'], r['rv'], r['wind'], r['clo'],
                 float(np.nanmedian(r['T'])), 100.0*np.mean(r['T'] >= 40.5)), flush=True)
    print()
    print('%-6s | %12s %12s | %12s %12s' % ('seed', 'EHS oud', 'EHS nieuw', 'EHE oud', 'EHE nieuw'))
    for r in rijen:
        print('%-6d | %12.3f %12.3f | %12.3f %12.3f'
              % (r['seed'], tarief(r['Z'], OUD), tarief(r['Z'], NIEUW),
                 tarief(r['Z'], OUD_EHE), tarief(r['Z'], NIEUW_EHE)))
    eo = np.array([tarief(r['Z'], OUD) for r in rijen])
    en = np.array([tarief(r['Z'], NIEUW) for r in rijen])
    print('%-6s | %12.3f %12.3f' % ('gem.', eo.mean(), en.mean()))
    print('%-6s | %12s %12s' % ('spreiding', '%.3f-%.3f' % (eo.min(), eo.max()),
                                '%.3f-%.3f' % (en.min(), en.max())))
    print()
    print('WAARGENOMEN DtD 2024: 1.43 ziekenhuisopnames per 1000, 4.29 EHBO-contacten per 1000')
    print('Een EHS-geval is een deelverzameling van de opnames, dus de toets is EHS <= 1.43.')
    pickle.dump(rijen, open('dtd2024_test_2026-12-25.pkl', 'wb'))
