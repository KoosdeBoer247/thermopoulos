# [2026-12-25] Can a fitted GAIN repair the 1.7x too steep response? MEASURE FIRST.
#
# Punt 36: HESTIA's log-linear response to air temperature is 0.415 per degC
# against 0.243 observed over the eight Falmouth editions and 0.250 in
# DeMartini's independent 18-year regression.
#
# The structural cause, found while reading the calibration: fit_intercepts
# fits ONE parameter -- an intercept -- against TWO aggregate targets, the mean
# of the eight Falmouth editions and Boston's pooled rate. The per-edition
# spread, and therefore the slope, is never fitted at all. It is inherited from
# the physiology unchecked. A logistic fitted on level alone cannot correct a
# slope; it needs a gain as well.
#
#   p = sigmoid(intercept + GAIN * Z)
#
# Fitted jointly on the eight Falmouth editions INDIVIDUALLY plus Boston pooled,
# case-weighted, which is the suite's own weighting rule (punt 26).
import sys, numpy as np, pickle
sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import kalibratie_evenementen as ke
from scipy.optimize import minimize

BRON = ke.ARMEN_2026_12_23
f, B = ke._laad_armen(BRON)
JF, jb = ke.JF, sorted(B)
OBS = ke.EHS_FALMOUTH
N_PER_EDITIE_WERKELIJK = 10_500


def tarief(d, a, g):
    return 1000.0 * ke._sigmoid(a + g * ke._score(d)).mean()


def kosten(x):
    a, g = float(x[0]), float(x[1])
    s = 0.0
    for i, j in enumerate(JF):
        o = OBS[i]
        w = o / 1000.0 * N_PER_EDITIE_WERKELIJK          # expected cases that edition
        s += w * (np.log(max(tarief(f[j], a, g), 1e-9)) - np.log(o)) ** 2
    rb = np.mean([tarief(B[j], a, g) for j in jb])
    wb = ke.EHS_BOSTON / 1000.0 * ke.N_BOSTON
    s += wb * (np.log(max(rb, 1e-9)) - np.log(ke.EHS_BOSTON)) ** 2
    return s


def beoordeel(a, g, label):
    T = np.array([float(f[j]['T_lucht']) for j in JF])
    V = np.array([tarief(f[j], a, g) for j in JF])
    rb = np.mean([tarief(B[j], a, g) for j in jb])
    kv = np.polyfit(T, np.log(V), 1)[0]
    kw = np.polyfit(T, np.log(OBS), 1)[0]
    print('\n--- %s: intercept %.6f, gain %.6f ---' % (label, a, g))
    print('  %-6s %7s %10s %11s %8s' % ('jaar', 'T_lucht', 'voorspeld', 'waargenomen', 'verhoud.'))
    for i, j in enumerate(JF):
        print('  %-6d %7.2f %10.2f %11.2f %8.2f' % (j, T[i], V[i], OBS[i], V[i] / OBS[i]))
    print('  Boston %.3f tegen %.3f waargenomen (%+.0f %%)'
          % (rb, ke.EHS_BOSTON, 100 * (rb / ke.EHS_BOSTON - 1)))
    koel = T < np.median(T)
    print('  helling %.3f per C   (waargenomen %.3f, DeMartini 0.250)  -> %.2f maal'
          % (kv, kw, kv / kw))
    print('  MAD %.3f per 1000    correlatie %.4f' % (np.mean(np.abs(V - OBS)), np.corrcoef(V, OBS)[0, 1]))
    print('  koelste vier %.2f   warmste vier %.2f'
          % (np.mean(V[koel] / OBS[koel]), np.mean(V[~koel] / OBS[~koel])))
    return dict(a=a, g=g, T=T, V=V, rb=rb, helling=kv, mad=float(np.mean(np.abs(V - OBS))),
                cor=float(np.corrcoef(V, OBS)[0, 1]))


if __name__ == '__main__':
    print(__doc__)
    nu = beoordeel(-8.720346, 1.0, 'HUIDIG (verscheept, gain vast op 1)')
    r = minimize(kosten, x0=[-8.7, 1.0], method='Nelder-Mead',
                 options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000, maxfev=4000))
    a2, g2 = float(r.x[0]), float(r.x[1])
    print('\noptimalisatie: success=%s, kosten %.4f -> %.4f' % (r.success, kosten([-8.720346, 1.0]), r.fun))
    nieuw = beoordeel(a2, g2, 'GEFIT (intercept en gain samen)')

    # same for heat exhaustion
    def kosten_he(x):
        a, g = float(x[0]), float(x[1]); s = 0.0
        for i, j in enumerate(JF):
            o = ke.HE_FALMOUTH[i]; w = o / 1000.0 * N_PER_EDITIE_WERKELIJK
            s += w * (np.log(max(tarief(f[j], a, g), 1e-9)) - np.log(o)) ** 2
        return s
    rh = minimize(kosten_he, x0=[-8.36, 1.0], method='Nelder-Mead',
                  options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000, maxfev=4000))
    ah, gh = float(rh.x[0]), float(rh.x[1])
    Vh = np.array([tarief(f[j], ah, gh) for j in JF])
    Th = np.array([float(f[j]['T_lucht']) for j in JF])
    print('\n--- EHE gefit: intercept %.6f, gain %.6f ---' % (ah, gh))
    print('  helling %.3f per C (waargenomen %.3f)   MAD %.3f   correlatie %.4f'
          % (np.polyfit(Th, np.log(Vh), 1)[0], np.polyfit(Th, np.log(ke.HE_FALMOUTH), 1)[0],
             np.mean(np.abs(Vh - ke.HE_FALMOUTH)), np.corrcoef(Vh, ke.HE_FALMOUTH)[0, 1]))
    pickle.dump(dict(nu=nu, nieuw=nieuw, ehs=(a2, g2), ehe=(ah, gh)),
                open('versterking_fit_2026-12-25.pkl', 'wb'))
    print('\nopgeslagen')
