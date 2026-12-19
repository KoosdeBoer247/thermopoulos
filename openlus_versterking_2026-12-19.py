"""Open-loop versus closed-loop duration gain, now that the switch works."""
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_populatie_ui as u, hestia_loper_ui as lui

PLAF = sys.argv[1] == 'aan'
idx = pd.date_range('2015-08-16 00:00', periods=48, freq='1h')
hr  = np.asarray(idx.hour, float)
sw  = np.where((hr >= 7) & (hr <= 19), np.clip(750*np.sin(np.pi*(hr-7)/12.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural': 26.0, 'RH': 70.0, 'pressure': 1015.0, 'wind_10m': 11.0,
                    'solar_radiation': sw, 'cloud_cover': 25.0}, index=idx)
proc = de.process_weather_data(raw, {"population": 0}, 41.55, -70.61, 'America/New_York',
                               coastal_active=False, roughness_z0=0.03)
proc.index = proc.index.tz_localize('America/New_York')
weer = lui.Weer(df=proc, city={'name':'T','population':0}, lat=41.55, lon=-70.61,
                tz='America/New_York', label='26 C', aqi=1)

def cormin(r):
    v=[float(x['co_reserve']) for x in r if x.get('co_reserve') is not None and np.isfinite(float(x['co_reserve']))]
    pf=[float(y) for y in (r[-1].get('co_reserve_series_postfinish') or []) if np.isfinite(float(y))]
    return min(v+pf) if (v or pf) else np.nan

uit={}
for duur in (4.45, 1.10):
    inv = u.PopInvoer(evenement='ol', populatie='lopers', afstand_km=11.26, eigen_tempo=False,
                      activiteit=3, duur_h=duur, clo=0.20, profiel=1, eindpunt='ehs',
                      datum='2015-08-16', starttijd='10:00')
    t = u.bereid_voor(0, inv, weer, 600, 42, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=PLAF)]
    T = np.array([max(x.get('t_rect',-99) for x in r) for r in res], float)
    T = np.array([max(T[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99)) for i in range(len(res))], float)
    R = np.array([cormin(r) for r in res], float)
    Wg= np.array([max(x.get('water',0) for x in r) for r in res], float)
    gw= np.array([getattr(p,'weight',np.nan) for p in t.populatie], float)
    uit[duur]=dict(T=T,R=R,W=100.0*Wg/(gw*1000.0))
    pickle.dump(uit, open('/tmp/ol2_%s.pkl'%sys.argv[1],'wb'))
    print("plafond %-3s %.2f u : T med %.2f p95 %.2f | COr med %.2f p5 %.2f | vocht med %.2f"
          % (sys.argv[1], duur, np.nanmedian(T), np.nanpercentile(T,95),
             np.nanmedian(R), np.nanpercentile(R,5), np.nanmedian(uit[duur]['W'])), flush=True)
