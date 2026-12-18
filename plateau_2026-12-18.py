"""Does T_rect plateau at a fixed moderate workload, and is the plateau height
set by relative intensity rather than by the environment?

Nielsen 1938 and Saltin & Hermansen 1966: in compensable conditions the core
settles on an elevated plateau whose height tracks %VO2max and is largely
independent of ambient temperature. If the suite reproduces that, its duration
channel is confined to the uncompensable range. If the core keeps drifting in
cool air, the duration channel is wrong.
"""
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_populatie_ui as u, hestia_loper_ui as lui
import hestia_model as hm

TAIR = float(sys.argv[1]); ACT = int(sys.argv[2])
UIT  = '/tmp/plateau_%s_%d.pkl' % (str(TAIR).replace('.','p'), ACT)

idx = pd.date_range('2015-08-16 00:00', periods=48, freq='1h')
hr  = np.asarray(idx.hour, float)
sw  = np.where((hr >= 7) & (hr <= 19), np.clip(750*np.sin(np.pi*(hr-7)/12.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural': TAIR, 'RH': 60.0, 'pressure': 1015.0,
                    'wind_10m': 11.0, 'solar_radiation': sw, 'cloud_cover': 25.0}, index=idx)
proc = de.process_weather_data(raw, {"population": 0}, 41.55, -70.61, 'America/New_York',
                               coastal_active=False, roughness_z0=0.03)
proc.index = proc.index.tz_localize('America/New_York')
weer = lui.Weer(df=proc, city={'name':'T','population':0}, lat=41.55, lon=-70.61,
                tz='America/New_York', label='%.0f C' % TAIR, aqi=1)
clo_t, _oms = hm.kleding_bij_temperatuur(TAIR)[0:2] if isinstance(
    hm.kleding_bij_temperatuur(TAIR), tuple) else (hm.kleding_bij_temperatuur(TAIR), '')
clo = float(clo_t) if np.isscalar(clo_t) or isinstance(clo_t, float) else 0.20

inv = u.PopInvoer(evenement='plateau', populatie='lopers', afstand_km=11.26,
                  eigen_tempo=False, activiteit=ACT, duur_h=4.45, clo=clo,
                  profiel=1, eindpunt='ehs', datum='2015-08-16', starttijd='10:00')
t = u.bereid_voor(0, inv, weer, 300, 42, True)
res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t)]

L = min(len(r) for r in res)
Tr = np.array([[float(x.get('t_rect', np.nan)) for x in r[:L]] for r in res], float)
pct = np.array([getattr(p,'pct_vo2max', np.nan) for p in t.populatie], float)
wbgt = float(np.nanmean(proc['WBGT'].iloc[10:15].values))
pickle.dump(dict(Tr=Tr, pct=pct, wbgt=wbgt, tair=TAIR, clo=clo, act=ACT), open(UIT,'wb'))

med = np.nanmedian(Tr, axis=0)
n = len(med); idxs = [int(n*f) for f in (0.10, 0.25, 0.50, 0.75, 0.90, 0.999)]
print("T_air %.0f C  WBGT %.1f  clo %.2f  MET-optie %d  %%VO2max med %.3f"
      % (TAIR, wbgt, clo, ACT, np.nanmedian(pct)), flush=True)
print("  mediane T_rect op 10/25/50/75/90/100 %% van de duur: "
      + "  ".join("%.3f" % med[min(i, n-1)] for i in idxs), flush=True)
print("  drift laatste helft: %+.3f C ; laatste kwart: %+.3f C"
      % (med[min(idxs[5], n-1)] - med[idxs[2]], med[min(idxs[5], n-1)] - med[idxs[3]]), flush=True)
