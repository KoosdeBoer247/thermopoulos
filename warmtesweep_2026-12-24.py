# [2026-12-24] The warm side, swept across the range the suite exists to warn about.
#
# Everything measured on 2026-12-22 and 23 was the COLD arm. The suite's purpose is
# warning in a warming climate, so this sweeps the warm range and scores every cell
# against the thermal confidence bands added on 12-23, with the gate floor on and off
# so the cold-end repair can be shown inert here.
#
# Two things are being looked for. First, monotonicity: an inversion like the cooling
# one would be far more serious at the warm end. Second, the temperature at which the
# suite leaves the band in which JOS-3 is validated, because beyond that its warnings
# are extrapolation however confident the number looks.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-07-15', '12:00', 15.0, 200, 42

def cel(t_air, rh, vloer, wind10=4.0):
    import os
    idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h')
    hr = np.asarray(idx.hour, float)
    sw = np.where((hr >= 6) & (hr <= 20), np.clip(700*np.sin(np.pi*(hr-6)/14.0), 0, None), 0.0)
    raw = pd.DataFrame({'T_air_rural': t_air, 'RH': rh, 'pressure': 1015.0,
                        'wind_10m': wind10, 'solar_radiation': sw, 'cloud_cover': 20.0}, index=idx)
    proc = de.process_weather_data(raw, {"population":0}, LAT, LON, TZ,
                                   coastal_active=False, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ)
    clo = float(hm.kleding_bij_temperatuur(t_air)[0])
    weer = lui.Weer(df=proc, city={'name':'test','population':0}, lat=LAT, lon=LON, tz=TZ,
                    label='%.0fC %.0f%%' % (t_air, rh), aqi=1)
    inv = u.PopInvoer(evenement='warmtetest', populatie='lopers', afstand_km=KM,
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
    wbgt = float(np.nanmean(proc['WBGT'].iloc[12:14].values))
    m = np.isfinite(Tpk) & np.isfinite(R)
    ehs = 100.0*np.mean((Tpk[m] >= 40.5) & (R[m] <= 0.05)) if m.any() else float('nan')
    b = hm.bandverdeling(Tpk)
    return dict(t_air=t_air, rh=rh, wbgt=wbgt, clo=clo, med=float(np.nanmedian(Tpk)),
                band=b, ehs=ehs, tijd=float(np.nanmedian(tijd)),
                geldig=b['gevalideerd'], onzeker=b['verhoogde_onzekerheid'],
                geen=b['geen_fysiologie'])

import os
uit = {}
print('TEMPERATUURAS, RH 50 %%, wind 4 m/s, N=%d, kleding uit de tabel\n' % N)
print('%5s %6s %5s | %7s | %6s %6s %6s | %6s %6s' %
      ('T_air','WBGT','clo','piek med','geldig','onzeker','geen','EHS %','tijd'))
for ta in (15, 20, 25, 30, 35, 40, 45):
    for vloer in ('1.0',):
        os.environ['HESTIA_BF_GATE_FLOOR_ERR_CR'] = vloer
        r = cel(ta, 50.0, vloer)
        uit[('T', ta, vloer)] = r
        pickle.dump(uit, open('warmtesweep_2026-12-24.pkl','wb'))
        print('%5.0f %6.2f %5.2f | %7.3f | %5.1f%% %5.1f%% %5.1f%% | %5.2f %6.1f'
              % (ta, r['wbgt'], r['clo'], r['med'], r['geldig'], r['onzeker'],
                 r['geen'], r['ehs'], r['tijd']), flush=True)

print('\nVOCHTIGHEIDSAS bij 30 C\n')
print('%5s %6s | %7s | %6s %6s %6s | %6s' % ('RH','WBGT','piek med','geldig','onzeker','geen','EHS %'))
for rh in (30.0, 50.0, 70.0, 90.0):
    r = cel(30.0, rh, '1.0')
    uit[('RH', rh, '1.0')] = r
    pickle.dump(uit, open('warmtesweep_2026-12-24.pkl','wb'))
    print('%5.0f %6.2f | %7.3f | %5.1f%% %5.1f%% %5.1f%% | %5.2f'
          % (rh, r['wbgt'], r['med'], r['geldig'], r['onzeker'], r['geen'], r['ehs']), flush=True)
