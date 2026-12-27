# [2026-12-27] WBGT x age x pace -> EHS/EHE probability, with intervals.
# Base: Dam tot Damloop 2024 (16.1 km, 14:00, Amsterdam), weather shifted to
# sweep WBGT. One population per level, same seed, so the age and pace strata
# are the same people at every WBGT.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui

TZ, KM, START, N, SEED = 'Europe/Amsterdam', 16.1, '14:00', 700, 42
LAT, LON = 52.3676, 4.9041
DT = (0.0, 2.0, 4.0, 6.0, 8.0)


def draai(dT):
    d = pd.read_excel('DtD2024_Amsterdam_hindcast.xlsx')
    d = d.set_index(pd.to_datetime(d['time'])).drop(columns=['time'])
    d.index = d.index.tz_localize(TZ)
    for k in ('T_air_rural', 'T_air_urban', 'T_globe', 'MRT', 'T_wetbulb', 'WBGT'):
        if k in d.columns:
            d[k] = d[k] + dT
    uu = int(START.split(':')[0]); vn = slice(uu, uu + 2)
    t_lucht = float(np.nanmean(d['T_air_urban'].iloc[vn].values))
    wbgt = float(np.nanmean(d['WBGT'].iloc[vn].values))
    clo = float(hm.kleding_bij_temperatuur(t_lucht)[0])
    w = lui.Weer(df=d, city={'name': 'Amsterdam', 'population': 0}, lat=LAT, lon=LON,
                 tz=TZ, label='DtD +%.0f' % dT, aqi=1)
    inv = u.PopInvoer(evenement='dtd', populatie='lopers', afstand_km=KM, eigen_tempo=True,
                      activiteit=1, duur_h=None, clo=clo, profiel=1, eindpunt='ehs',
                      datum='2024-09-22', starttijd=START)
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
    leeftijd = np.array([float(getattr(p, 'age', np.nan)) for p in pop], float)
    tempo = np.array([float(getattr(p, 'pace_min_per_km', np.nan)) for p in pop], float)
    print('  dT %+.0f -> T_lucht %.2f, WBGT %.2f, clo %.4f | piekkern mediaan %.2f'
          % (dT, t_lucht, wbgt, clo, float(np.nanmedian(T))), flush=True)
    return dict(dT=dT, wbgt=wbgt, t_lucht=t_lucht, clo=clo, Z=Z, T=T,
                leeftijd=leeftijd, tempo=tempo)


if __name__ == '__main__':
    print(__doc__)
    cellen = [draai(x) for x in DT]
    pickle.dump(cellen, open('wbgt_leeftijd_tempo_2026-12-27.pkl', 'wb'))
    print('opgeslagen: %d niveaus, N=%d per niveau' % (len(cellen), N))
