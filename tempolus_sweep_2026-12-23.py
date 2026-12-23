# [2026-12-23] How much authority does the THERMAL pacing term need?
#
# Analytically, K_P_PACING = 0.10 MET/degC gives a 10.6 MET runner a reduction of
# 0.45 MET at a core of 43 degC -- 4.2 % of load. To slow that runner to 1.5 MET
# through this term would need an overshoot of 91 degC. The term cannot stop anyone.
#
# Its source (Ely BR et al. 2010) is 15 min of cycling with a peak core of 38.1 to
# 38.4 degC, while the suite's pacing threshold is 38.5. The study therefore observed
# no overshoot at all, and the linear gain is used entirely outside its range.
#
# This sweeps the gain on Falmouth 2015, the worst edition, and watches two things
# that must both be satisfied: the share of the field left outside the model's
# validity bands, AND the race time, because a gain that fixes the temperatures by
# making everyone walk has not fixed anything. K_P_SIGMA is scaled with the gain so
# the population keeps the same RELATIVE spread.
#
# NOT A FIT. No value here is chosen to make an observation come out right.
import sys, warnings, numpy as np, pandas as pd, pickle, json
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm, kalibratie_armen as ka
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

NAAM, JAAR, N, SEED = 'falmouth', 2015, 300, 42
cfg = ka.EVENEMENTEN[NAAM]
K0, S0 = hm.K_P_PACING, hm.K_P_SIGMA
df = pd.read_csv('weercache/%s_%s.csv' % (NAAM, JAAR), index_col=0, parse_dates=True)
kust = bool(json.load(open('weercache/%s_%s.json' % (NAAM, JAAR)))['coastal_active'])
proc = de.process_weather_data(df, {"population": 0}, cfg['lat'], cfg['lon'], ka.TZ,
                               coastal_active=kust, roughness_z0=0.03)
proc.index = proc.index.tz_localize(ka.TZ) if proc.index.tz is None else proc.index.tz_convert(ka.TZ)
# exact zoals kalibratie_armen.bouw() het doet, anders vergelijk ik met een andere arm
uu = int(cfg['start'].split(':')[0]); vn = slice(uu, uu + cfg['venster_u'])
t_lucht = float(np.nanmean(proc['T_air'].iloc[vn].values)) if 'T_air' in proc.columns \
    else float(np.nanmean(proc.iloc[vn, 0].values))
kl = hm.kleding_bij_temperatuur(t_lucht)
CLO = float(kl[0] if isinstance(kl, (tuple, list)) else kl)
print('controle: T_lucht %.3f, clo %.4f (arm had 26,03 en 0,20)' % (t_lucht, CLO), flush=True)
weer = lui.Weer(df=proc, city={'name': 'Falmouth', 'population': 0}, lat=cfg['lat'],
                lon=cfg['lon'], tz=ka.TZ, label='Falmouth %d' % JAAR, aqi=1)

uit = {}
for kp in (0.10, 2.00):
    hm.K_P_PACING = kp
    hm.K_P_SIGMA = S0 * (kp / K0)          # zelfde relatieve spreiding
    inv = u.PopInvoer(evenement=NAAM, populatie='lopers', afstand_km=cfg['afstand_km'],
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=CLO, profiel=ka.PROFIEL,
                      eindpunt='ehs', datum=cfg['datums'][JAAR], starttijd=cfg['start'])
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]
    Tpk = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tpk = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                    for i in range(len(res))], float)
    tijd = np.array([float(r[-1].get('race_actual_min', np.nan)) for r in res], float)
    verl = np.array([float(r[-1].get('race_extension_min', np.nan)) for r in res], float)
    metl = np.array([float(np.nanmean([x.get('met', np.nan) for x in r])) for r in res], float)
    v = hm.bandverdeling(Tpk)
    uit[kp] = dict(Tpk=Tpk, tijd=tijd, verlenging=verl, met_gem=metl, band=v)
    pickle.dump(uit, open('tempolus_sweep_2026-12-23.pkl', 'wb'))
    print('K_P %.2f | piek %6.3f | banden %4.1f/%4.1f/%4.1f %% | tijd %5.1f min '
          '(+%4.1f verlenging) | gem MET %5.2f'
          % (kp, np.nanmedian(Tpk), v['gevalideerd'], v['verhoogde_onzekerheid'],
             v['geen_fysiologie'], np.nanmedian(tijd), np.nanmedian(verl),
             np.nanmedian(metl)), flush=True)
hm.K_P_PACING, hm.K_P_SIGMA = K0, S0
print('\nwaargenomen Falmouth: EHS ongeveer 0,21 %; winnaar rond 32 min, veld veel langzamer')
