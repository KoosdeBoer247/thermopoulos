# Veltmeijer 2015 (15 km Nijmegen, WBGT 11, lucht 10,5 C, RV 87 %) als toets op de
# warming-upverdeling. Twee armen: zonder en met beginconditie. Alles overig gelijk.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'   # Nijmegen
DATUM, START, KM, N, SEED = '2012-11-18', '12:00', 15.0, 400, 42
idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h')
hr  = np.asarray(idx.hour, float)
# November, zwaar bewolkt: korte dag, lage zonnestand, weinig directe straling.
sw  = np.where((hr >= 8) & (hr <= 17), np.clip(120*np.sin(np.pi*(hr-8)/9.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural': 10.5, 'RH': 87.0, 'pressure': 1015.0,
                    'wind_10m': 9.0, 'solar_radiation': sw, 'cloud_cover': 85.0}, index=idx)
proc = de.process_weather_data(raw, {"population": 0}, LAT, LON, TZ,
                               coastal_active=False, roughness_z0=0.03)
proc.index = proc.index.tz_localize(TZ)
vn = slice(12, 14)
print("WBGT %.1f (artikel 11)   MRT %.1f   lucht %.1f"
      % (np.nanmean(proc['WBGT'].iloc[vn]), np.nanmean(proc['MRT'].iloc[vn]), 10.5), flush=True)
kl = hm.kleding_bij_temperatuur(10.5); clo = float(kl[0] if isinstance(kl,(tuple,list)) else kl)
print("clo uit de tabel: %.2f" % clo, flush=True)
weer = lui.Weer(df=proc, city={'name':'Nijmegen','population':0}, lat=LAT, lon=LON,
                tz=TZ, label='Veltmeijer 10,5 C / 87 % RV', aqi=1)

uit = {}
for vlag in (False, True):
    hm.WARMUP_CORE_RISE = bool(vlag)
    inv = u.PopInvoer(evenement='veltmeijer', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo,
                      profiel=1, eindpunt='ehs', datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    wu = np.array([getattr(p,'warmup_rise_c',0.0) for p in t.populatie], float)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    g = lambda r,k: r[-1].get(k, np.nan)
    Tfin = np.array([r[-1].get('t_rect', np.nan) for r in res], float)
    Tpk  = np.array([max(x.get('t_rect',-99) for x in r) for r in res], float)
    Tpk  = np.array([max(Tpk[i], g(res[i],'t_rect_piek_postfinish') or -99) for i in range(len(res))], float)
    dur  = np.array([g(r,'race_actual_min') for r in res], float)
    uit['aan' if vlag else 'uit'] = dict(Tfin=Tfin, Tpk=Tpk, dur=dur, warmup=wu)
    pickle.dump(uit, open('veltmeijer_warmup_2026-12-22.pkl','wb'))
    print("warming-up %-3s  finish med %.2f (sd %.2f)   >=40 C %.1f %%   piek med %.2f   duur med %.0f min"
          % ('aan' if vlag else 'uit', np.nanmedian(Tfin), np.nanstd(Tfin),
             100*np.nanmean(Tpk >= 40.0), np.nanmedian(Tpk), np.nanmedian(dur)), flush=True)
