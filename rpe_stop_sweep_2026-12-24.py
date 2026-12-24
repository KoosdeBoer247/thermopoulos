# [2026-12-24] What WOULD happen if the RPE stop were reachable. MEASUREMENT ONLY.
#
# Punt 33: at the standard training_factor 0.25 the highest reachable rpe_physical
# is 19.25 against a threshold floor of 19.500, so 0 of 200 runners can ever stop.
# The author asked to measure and evaluate thoroughly before changing anything.
#
# Lowering RPE_STOP_THRESHOLD is the cleanest single knob: it does not touch the
# heart-rate model, the training discount or the motivation span, so whatever
# changes is attributable to reachability alone. 19.25 is the exact break-even
# for mf <= 0.5; below it the stop starts to bite for the least motivated first.
#
# Three things are being judged, in this order:
#   1. SHAPE  -- does the stop rate rise with heat, as real withdrawal does?
#   2. LEVEL  -- is there a setting whose cool-weather DNF is plausible
#                (El Helou: ~1.4 % minimum withdrawal at 14.75 degC)?
#   3. COST   -- what does it do to the peak-core distribution, i.e. to the
#                calibration that was fitted with the stop inert?
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-07-15', '12:00', 15.0, 200, 42


def cel(t_air, drempel, rh=50.0, wind10=4.0):
    hm.RPE_STOP_THRESHOLD = float(drempel)          # in-process, no subprocesses here
    assert abs(hm.rpe_stop_threshold(0.0) - drempel) < 1e-9, 'patch did not take'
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
    inv = u.PopInvoer(evenement='stoptest', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo, profiel=1,
                      eindpunt='ehs', datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]

    Tpk = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tpk = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                    for i in range(len(res))], float)
    R = np.array([min([float(x.get('co_reserve', np.inf)) for x in r
                       if np.isfinite(float(x.get('co_reserve', np.nan)))] or [np.nan]) for r in res], float)
    gestopt = np.array([any(bool(x.get('stopped', False)) for x in r) for r in res], bool)
    stopmin = np.array([float(r[-1].get('stop_min') or np.nan) for r in res], float)
    km_af = np.array([float(r[-1].get('race_distance_km', np.nan)) for r in res], float)
    tijd = np.array([float(r[-1].get('race_actual_min', np.nan)) for r in res], float)
    m = np.isfinite(Tpk) & np.isfinite(R)
    ehs = (Tpk >= 40.5) & (R <= 0.05) & m
    b = hm.bandverdeling(Tpk)
    return dict(t_air=t_air, drempel=drempel, Tpk=Tpk, R=R, gestopt=gestopt,
                stopmin=stopmin, km=km_af, tijd=tijd, ehs=ehs, geldig=m, band=b,
                wbgt=float(np.nanmean(proc['WBGT'].iloc[12:14].values)), clo=clo)


if __name__ == '__main__':
    print(__doc__)
    DREMPELS = (19.5, 19.25, 19.0, 18.5, 18.0)
    TEMPS = (10, 20, 30, 40)
    rijen = []
    print('%6s %5s %6s | %8s %8s %8s | %8s %8s | %7s %7s' %
          ('limit', 'T', 'WBGT', 'stopped', 'stop min', 'stop km', 'med peak',
           'pk|stop', 'EHS %', 'valid %'))
    for d in DREMPELS:
        for ta in TEMPS:
            c = cel(float(ta), d)
            n = int(c['geldig'].sum())
            g = c['gestopt']
            print('%6.2f %5.0f %6.2f | %7.1f%% %8s %8s | %8.3f %8s | %6.1f%% %6.1f%%' % (
                d, ta, c['wbgt'], 100.0*g.mean(),
                ('%.0f' % np.nanmedian(c['stopmin'][g])) if g.any() else '-',
                ('%.1f' % np.nanmedian(c['km'][g])) if g.any() else '-',
                float(np.nanmedian(c['Tpk'])),
                ('%.3f' % np.nanmedian(c['Tpk'][g])) if g.any() else '-',
                100.0*c['ehs'].sum()/max(n, 1), c['band']['gevalideerd']))
            rijen.append(c)
        print()
    with open('rpe_stop_sweep_2026-12-24.pkl', 'wb') as f:
        pickle.dump(rijen, f)
    print('opgeslagen: rpe_stop_sweep_2026-12-24.pkl')
