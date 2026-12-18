import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_populatie_ui as u, hestia_loper_ui as lui

idx = pd.date_range('2015-08-16 00:00', periods=48, freq='1h')
hr  = idx.hour
hr = np.asarray(hr, float)
sw  = np.where((hr >= 7) & (hr <= 19), np.clip(750*np.sin(np.pi*(hr-7)/12.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural': 26.0, 'RH': 70.0, 'pressure': 1015.0,
                    'wind_10m': 11.0, 'solar_radiation': sw, 'cloud_cover': 25.0}, index=idx)
proc = de.process_weather_data(raw, {"population": 0}, 41.55, -70.61, 'America/New_York',
                               coastal_active=False, roughness_z0=0.03)
print("kolommen ok; WBGT 10-12u:", np.round(proc['WBGT'].iloc[10:13].values, 1), flush=True)
proc.index = proc.index.tz_localize('America/New_York')
weer = lui.Weer(df=proc, city={'name':'Test','population':0}, lat=41.55, lon=-70.61,
                tz='America/New_York', label='vlak 26 C / 70 % RV', aqi=1)

N, SEED = 2000, 42
uit = {}
for km in (11.26, 16.10, 21.10, 42.20):
    inv = u.PopInvoer(evenement='afstandstest', populatie='lopers', afstand_km=km,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=0.20,
                      profiel=1, eindpunt='ehs', datum='2015-08-16', starttijd='10:00')
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t)]
    g = lambda r, k: r[-1].get(k, np.nan)
    T = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tp= np.array([max(T[i], g(res[i],'t_rect_piek_postfinish') or -99) for i in range(len(res))], float)
    R = np.array([min([x['co_reserve'] for x in r if x.get('co_reserve') is not None] or [np.nan]) for r in res], float)
    W = np.array([max(x.get('water', 0) for x in r) for r in res], float)
    gew=np.array([getattr(p,'weight',getattr(p,'weight_kg',np.nan)) for p in t.populatie], float)
    pct=np.array([getattr(p,'pct_vo2max',np.nan) for p in t.populatie], float)
    dur=np.array([g(r,'race_actual_min') for r in res], float)
    uit[km] = dict(T=Tp, R=R, W=100.0*W/(gew*1000.0), pct=pct, dur=dur)
    pickle.dump(uit, open('/tmp/afstandstest.pkl','wb'))
    print("%5.2f km  piek T med %.2f  COr min med %.2f  %%VO2max med %.3f  duur med %.0f min"
          % (km, np.nanmedian(Tp), np.nanmedian(R), np.nanmedian(pct), np.nanmedian(dur)), flush=True)

