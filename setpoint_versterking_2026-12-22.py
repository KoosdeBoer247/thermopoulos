# [2026-12-22] Meet dT_piek / dT_setpoint: hoeveel van een verschoven kernsetpoint
# komt terug in de piekkern aan de finish. Dit cijfer gaat vooraf aan elk voorstel
# om het setpoint een populatievariabele te maken; tot nu toe is het aangenomen.
# Veltmeijer-condities: 15 km, lucht 10,5 C, RV 87 %, clo 0,30 uit de tabel.
# CONTROLE: stap 0 van het spoor geeft de begin-kern, en die hoort gelijk te zijn
# aan het gezette setpoint. Zonder die controle weet ik niet of de waarde de
# werkprocessen bereikt -- de val van punt 25.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de, hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-11-18', '12:00', 15.0, 300, 42
idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h'); hr = np.asarray(idx.hour, float)
sw = np.where((hr>=8)&(hr<=17), np.clip(120*np.sin(np.pi*(hr-8)/9.0), 0, None), 0.0)
raw = pd.DataFrame({'T_air_rural':10.5,'RH':87.0,'pressure':1015.0,'wind_10m':9.0,
                    'solar_radiation':sw,'cloud_cover':85.0}, index=idx)
proc = de.process_weather_data(raw,{"population":0},LAT,LON,TZ,coastal_active=False,roughness_z0=0.03)
proc.index = proc.index.tz_localize(TZ)
weer = lui.Weer(df=proc, city={'name':'Nijmegen','population':0}, lat=LAT, lon=LON, tz=TZ,
                label='Veltmeijer', aqi=1)
inv = u.PopInvoer(evenement='setpoint', populatie='lopers', afstand_km=KM, eigen_tempo=True,
                  activiteit=1, duur_h=None, clo=0.30, profiel=1, eindpunt='ehs',
                  datum=DATUM, starttijd=START)
uit = {}
for sp in (36.6, 37.0, 37.4):
    hm.JOS3_REST_CORE_C = float(sp)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    start_kern = np.array([r[0].get('t_rect', np.nan) for r in res], float)
    Tfin = np.array([r[-1].get('t_rect', np.nan) for r in res], float)
    Tpk  = np.array([max(x.get('t_rect',-99) for x in r) for r in res], float)
    Tpk  = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                     for i in range(len(res))], float)
    uit[sp] = dict(start=start_kern, Tfin=Tfin, Tpk=Tpk)
    pickle.dump(uit, open('setpoint_versterking_2026-12-22.pkl','wb'))
    print('setpoint %.2f -> CONTROLE begin-kern med %.3f (hoort %.2f)   finish med %.3f   piek med %.3f   sd piek %.3f   >=40 C %.1f %%'
          % (sp, np.nanmedian(start_kern), sp, np.nanmedian(Tfin), np.nanmedian(Tpk),
             np.nanstd(Tpk), 100*np.nanmean(Tpk>=40.0)), flush=True)
sps = sorted(uit); pk = [float(np.nanmedian(uit[s]['Tpk'])) for s in sps]
fn = [float(np.nanmedian(uit[s]['Tfin'])) for s in sps]
print()
print('VERSTERKING dT_piek/dT_setpoint   = %.3f' % np.polyfit(sps, pk, 1)[0])
print('VERSTERKING dT_finish/dT_setpoint = %.3f' % np.polyfit(sps, fn, 1)[0])
