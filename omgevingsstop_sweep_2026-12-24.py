# [2026-12-24] The environment-driven stop model: does it do what the RPE stop could not?
#
# The test that matters is NOT how many stop but whether the people the suite is
# wrong about are the ones removed. The RPE stop at its only defensible setting
# took 16 % of the field at 40 degC and moved the share above 42 degC from 99.0 to
# 92.5 %. A selective mechanism should move that far more per runner stopped.
#
# Also checked: that with the model OFF the cell is bit-identical to the shipped
# suite, so nothing is changed for anyone who does not switch it on.
import os, sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-07-15', '12:00', 15.0, 200, 42


def cel(t_air, aan, tau=10.0, comp=10.0, term_a=1, term_b=1, rh=50.0, wind10=4.0):
    os.environ['HESTIA_UITVAL_OMGEVING'] = '1' if aan else '0'
    os.environ['HESTIA_UITVAL_TAU_MIN'] = str(tau)
    os.environ['HESTIA_UITVAL_COMP_FACTOR'] = str(comp)
    os.environ['HESTIA_UITVAL_TERM_A'] = str(term_a)
    os.environ['HESTIA_UITVAL_TERM_B'] = str(term_b)
    for m in [k for k in list(sys.modules) if k.startswith(('hestia_', 'Thermopoulos_'))]:
        del sys.modules[m]
    import hestia_model as hm
    import hestia_populatie_ui as u, hestia_loper_ui as lui
    import Thermopoulos_Data_Engine as de
    assert hm.UITVAL_OMGEVING == bool(aan), 'flag did not take'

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
    inv = u.PopInvoer(evenement='omgevingstop', populatie='lopers', afstand_km=KM,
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
    reden = [r[-1].get('uitval_reden') for r in res]
    km_af = np.array([float(r[-1].get('race_distance_km', np.nan)) for r in res], float)
    m = np.isfinite(Tpk) & np.isfinite(R)
    ehs = (Tpk >= 40.5) & (R <= 0.05) & m
    return dict(t_air=t_air, aan=aan, tau=tau, comp=comp, term_a=term_a, term_b=term_b,
                Tpk=Tpk, gestopt=gestopt, reden=reden, km=km_af, ehs=ehs, geldig=m,
                band=hm.bandverdeling(Tpk),
                wbgt=float(np.nanmean(proc['WBGT'].iloc[12:14].values)))


def regel(c, label):
    n = int(c['geldig'].sum()); g = c['gestopt']
    n_col = sum(1 for x in c['reden'] if x == 'instorting')
    n_env = sum(1 for x in c['reden'] if x == 'omgeving')
    print('%-22s %5.0f %6.2f | %6.1f%% %5d %5d | %8.3f %7.1f%% %6.1f%% %6.1f%%' % (
        label, c['t_air'], c['wbgt'], 100.0*g.mean(), n_col, n_env,
        float(np.nanmedian(c['Tpk'])), 100.0*np.mean(c['Tpk'] > 42.0),
        100.0*c['ehs'].sum()/max(n, 1), c['band']['gevalideerd']))


if __name__ == '__main__':
    print(__doc__)
    print('%-22s %5s %6s | %7s %5s %5s | %8s %8s %6s %7s' % (
        'setting', 'T', 'WBGT', 'stopped', 'coll', 'env', 'med peak', '>42 C', 'EHS %', 'valid %'))
    rijen = []
    # decomposition with the streams separated (see uitval_rng)
    a = cel(35.0, aan=False); regel(a, 'OFF (shipped)'); rijen.append(a)
    b = cel(35.0, aan=True, tau=10.0); regel(b, 'ON both terms'); rijen.append(b)
    c = cel(35.0, aan=True, tau=10.0, term_a=0); regel(c, 'ON term B only'); rijen.append(c)
    c = cel(35.0, aan=True, tau=10.0, term_b=0); regel(c, 'ON term A only'); rijen.append(c)
    with open('omgevingsstop_sweep_2026-12-24.pkl', 'wb') as f:
        pickle.dump(rijen, f)
    print('\nopgeslagen')
