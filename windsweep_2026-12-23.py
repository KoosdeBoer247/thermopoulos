# [2026-12-23] Does the gate floor leave a residual inversion on the WIND axis?
#
# The external review of the cold arm partitioned skin blood flow at clo 0.15 and
# found the local gate 2**(err_sk/6) carries about 37 % of the collapse between clo
# 0.30 and 0.15, and the reflex clds terms INSIDE the fraction about 63 %. The floor
# bounds only the gate, so by that partition a residue should remain -- and the
# reviewer measured one open loop: with the floor on at clo 0.30, core RISES with
# wind, 37.960 to 38.031 degC between 3.4 and 6.8 m/s. One body, open loop.
#
# This script asks whether that survives at population level in the shipped
# configuration. If dT/dv > 0 here, the repair is incomplete and the cold arm has a
# second artefact in the pathway the floor deliberately leaves alone.
#
# TWO CORRECTIONS to the earlier Veltmeijer scripts, both from the same review:
#   clo: 0.3316, what kleding_bij_temperatuur(10.5) actually returns with
#   KLEDING_GLAD on, not the 0.30 of the raw table that every cool-arm document so
#   far has quoted as the operating point.
#   wind: swept. The earlier scripts fixed wind_10m at 9.0, which process_weather_data
#   turns into 6.77 m/s at 1.5 m, against the 3.4 to 5.4 m/s Veltmeijer reports.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de, hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import jos3_leeftijd as jl

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-11-18', '12:00', 15.0, 300, 42
CLO = float(hm.kleding_bij_temperatuur(10.5)[0])
print('CONTROLE vloerdrempel = %s   clo uit de tabel = %.4f' % (jl.BF_GATE_FLOOR_ERR_CR, CLO), flush=True)

idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h'); hr = np.asarray(idx.hour, float)
sw = np.where((hr >= 8) & (hr <= 17), np.clip(120*np.sin(np.pi*(hr-8)/9.0), 0, None), 0.0)
uit = {}
for w10 in (2.7, 4.0, 5.3, 6.7, 9.0):
    raw = pd.DataFrame({'T_air_rural': 10.5, 'RH': 87.0, 'pressure': 1015.0, 'wind_10m': w10,
                        'solar_radiation': sw, 'cloud_cover': 85.0}, index=idx)
    proc = de.process_weather_data(raw, {"population": 0}, LAT, LON, TZ,
                                   coastal_active=False, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ)
    w15 = float(np.nanmean(proc['wind_1.5m'].iloc[12:14].values))
    weer = lui.Weer(df=proc, city={'name': 'Nijmegen', 'population': 0}, lat=LAT, lon=LON, tz=TZ,
                    label='Veltmeijer wind %.1f' % w10, aqi=1)
    inv = u.PopInvoer(evenement='wind', populatie='lopers', afstand_km=KM, eigen_tempo=True,
                      activiteit=1, duur_h=None, clo=CLO, profiel=1, eindpunt='ehs',
                      datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    Tfin = np.array([r[-1].get('t_rect', np.nan) for r in res], float)
    Tpk = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tpk = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                    for i in range(len(res))], float)
    uit[w10] = dict(Tfin=Tfin, Tpk=Tpk, wind_1_5m=w15, clo=CLO)
    pickle.dump(uit, open('windsweep_2026-12-23.pkl', 'wb'))
    print('wind_10m %4.1f  (%.2f m/s op 1,5 m)  finish med %.3f  gem %.3f  sd %.3f  '
          '| piek med %.3f  >=40 C %4.1f %% (%d van %d)'
          % (w10, w15, np.nanmedian(Tfin), np.nanmean(Tfin), np.nanstd(Tfin, ddof=1),
             np.nanmedian(Tpk), 100*np.nanmean(Tpk >= 40.0), int((Tpk >= 40).sum()), N), flush=True)

ws = sorted(uit)
med = [float(np.nanmedian(uit[w]['Tfin'])) for w in ws]
gem = [float(np.nanmean(uit[w]['Tfin'])) for w in ws]
v15 = [uit[w]['wind_1_5m'] for w in ws]
print('\ndT/dv op 1,5 m: mediaan %+0.4f C per m/s, gemiddelde %+0.4f C per m/s'
      % (np.polyfit(v15, med, 1)[0], np.polyfit(v15, gem, 1)[0]))
print('POSITIEF = de restinversie bestaat ook op populatieniveau.')
