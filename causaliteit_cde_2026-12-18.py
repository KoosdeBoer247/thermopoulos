"""Controlled direct effect: intensity and exposure duration set independently.

Observationally these two cannot be separated -- a short course forces both a
higher intensity and a shorter exposure. In the suite they can be set apart,
which is do(intensity) and do(duration) in Pearl's sense.
MET 9.8 = 9.6 km/h (the marathon end), MET 11.0 = 11.2 km/h (the short-race end);
durations 1.10 h (66 min, the 11.26 km median) and 4.45 h (267 min, the marathon).
"""
import sys, warnings, numpy as np, pandas as pd, pickle, os
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_populatie_ui as u, hestia_loper_ui as lui

CEL = sys.argv[1]                      # 'laag' of 'hoog'
ACT = {'laag': 2, 'hoog': 3}[CEL]      # MET 9.8 / 11.0
UIT = '/tmp/pearl_%s.pkl' % CEL

idx = pd.date_range('2015-08-16 00:00', periods=48, freq='1h')
hr  = np.asarray(idx.hour, float)
sw  = np.where((hr >= 7) & (hr <= 19), np.clip(750*np.sin(np.pi*(hr-7)/12.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural': 26.0, 'RH': 70.0, 'pressure': 1015.0,
                    'wind_10m': 11.0, 'solar_radiation': sw, 'cloud_cover': 25.0}, index=idx)
proc = de.process_weather_data(raw, {"population": 0}, 41.55, -70.61, 'America/New_York',
                               coastal_active=False, roughness_z0=0.03)
proc.index = proc.index.tz_localize('America/New_York')
weer = lui.Weer(df=proc, city={'name':'Test','population':0}, lat=41.55, lon=-70.61,
                tz='America/New_York', label='vlak 26 C / 70 % RV', aqi=1)

def cormin(r):
    v  = [float(x['co_reserve']) for x in r
          if x.get('co_reserve') is not None and np.isfinite(float(x['co_reserve']))]
    pf = [float(y) for y in (r[-1].get('co_reserve_series_postfinish') or []) if np.isfinite(float(y))]
    return min(v + pf) if (v or pf) else np.nan

N, SEED = 2000, 42
uit = {}
for duur in (4.45, 1.10):              # de lange cel eerst: die is traag
    inv = u.PopInvoer(evenement='pearl', populatie='lopers', afstand_km=11.26,
                      eigen_tempo=False, activiteit=ACT, duur_h=duur, clo=0.20,
                      profiel=1, eindpunt='ehs', datum='2015-08-16', starttijd='10:00')
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t)]
    T  = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    T  = np.array([max(T[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                   for i in range(len(res))], float)
    R  = np.array([cormin(r) for r in res], float)
    W  = np.array([max(x.get('water', 0) for x in r) for r in res], float)
    gew= np.array([getattr(p,'weight', np.nan) for p in t.populatie], float)
    uit[(CEL, duur)] = dict(T=T, R=R, W=100.0*W/(gew*1000.0),
                            pct=np.array([getattr(p,'pct_vo2max', np.nan) for p in t.populatie], float))
    pickle.dump(uit, open(UIT, 'wb'))
    print("%s MET / %.2f u : piek T med %.2f  COr min med %.2f" %
          (CEL, duur, np.nanmedian(T), np.nanmedian(R)), flush=True)
