# [2026-12-24] Does HESTIA's own stop mechanism fire in extreme heat?
#
# The author's challenge: the EHS criterion still works, so those runners DO drop
# out, don't they? HESTIA has an RPE stop (motivation-dependent limit, 19.5 up to
# mf 0.5 rising to 20.5 at mf 1) and a first-aid flag at T_rect >= 40.5. So the
# claim "no dropout, no withdrawal, no collapse" needs testing, not asserting.
#
# Same cells as warmtesweep_2026-12-24.py: 15 km, own pace, clothing from the
# table, RH 50 %, wind 4 m/s, N=200, seed 42, gate floor on.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-07-15', '12:00', 15.0, 200, 42


def cel(t_air, rh=50.0, wind10=4.0):
    idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h')
    hr = np.asarray(idx.hour, float)
    sw = np.where((hr >= 6) & (hr <= 20), np.clip(700*np.sin(np.pi*(hr-6)/14.0), 0, None), 0.0)
    raw = pd.DataFrame({'T_air_rural': t_air, 'RH': rh, 'pressure': 1015.0,
                        'wind_10m': wind10, 'solar_radiation': sw, 'cloud_cover': 20.0}, index=idx)
    proc = de.process_weather_data(raw, {"population": 0}, LAT, LON, TZ,
                                   coastal_active=False, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ)
    clo = float(hm.kleding_bij_temperatuur(t_air)[0])
    weer = lui.Weer(df=proc, city={'name': 'test', 'population': 0}, lat=LAT, lon=LON, tz=TZ,
                    label='%.0fC' % t_air, aqi=1)
    inv = u.PopInvoer(evenement='uitvaltest', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo, profiel=1,
                      eindpunt='ehs', datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]

    Tpk = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tpk = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                    for i in range(len(res))], float)
    R = np.array([min([float(x.get('co_reserve', np.inf)) for x in r
                       if np.isfinite(float(x.get('co_reserve', np.nan)))] or [np.nan]) for r in res], float)
    tijd = np.array([float(r[-1].get('race_actual_min', np.nan)) for r in res], float)
    # the stop itself, as the model records it per step and per participant
    gestopt = np.array([any(bool(x.get('stopped', False)) for x in r) for r in res], bool)
    ehbo = np.array([any(bool(x.get('first_aid_visit', False)) for x in r) for r in res], bool)
    m = np.isfinite(Tpk) & np.isfinite(R)
    ehs = (Tpk >= 40.5) & (R <= 0.05) & m
    return dict(t_air=t_air, Tpk=Tpk, R=R, tijd=tijd, gestopt=gestopt, ehbo=ehbo,
                ehs=ehs, geldig=m,
                wbgt=float(np.nanmean(proc['WBGT'].iloc[12:14].values)), clo=clo)


if __name__ == '__main__':
    print(__doc__)
    print('%5s %6s | %7s %7s %7s | %8s %8s | %7s' %
          ('T_air', 'WBGT', 'stopped', 'EHS', 'firstaid', 'med peak', 'peak|stop', 'med min'))
    rijen = []
    for ta in (20, 25, 30, 35, 40, 45):
        c = cel(float(ta))
        n = int(c['geldig'].sum())
        ps = 100.0 * c['gestopt'].mean()
        pe = 100.0 * c['ehs'].sum() / max(n, 1)
        pf = 100.0 * c['ehbo'].mean()
        pk_stop = float(np.nanmedian(c['Tpk'][c['gestopt']])) if c['gestopt'].any() else float('nan')
        print('%5.0f %6.2f | %6.1f%% %6.1f%% %7.1f%% | %8.3f %8.3f | %7.1f' %
              (ta, c['wbgt'], ps, pe, pf, float(np.nanmedian(c['Tpk'])), pk_stop,
               float(np.nanmedian(c['tijd']))))
        rijen.append(c)
    with open('uitval_sweep_2026-12-24.pkl', 'wb') as f:
        pickle.dump(rijen, f)

    print('\nWho are the EHS cases, and do they stop?')
    print('%5s | %10s %10s %12s' % ('T_air', 'EHS n', 'of those', 'stopped %'))
    for c in rijen:
        n_ehs = int(c['ehs'].sum())
        if n_ehs:
            print('%5.0f | %10d %10s %11.1f%%' %
                  (c['t_air'], n_ehs, 'stopped', 100.0 * c['gestopt'][c['ehs']].mean()))
        else:
            print('%5.0f | %10d %10s %12s' % (c['t_air'], 0, '-', '-'))
