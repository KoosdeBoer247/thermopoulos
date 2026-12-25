#!/usr/bin/env python3
"""[2026-12-17] Calibrate the ehs and ehe intercepts on real event editions.

Replaces, for these two endpoints, the reference-block calibration of
intercept_estimation.py. The reference block for ehs was a synthetic day warmer
than the editions its target was counted on (README issue 18); fitting on the
editions themselves removes that step.

Inputs, both produced with the repaired clothing absorptivity (0.70) and clo 0.20
(0.50 for the cold wet Boston 2018), n=500 per edition, seed 42:
  kalibratie_falmouth_2026-12-17.pkl   Falmouth 2012-2019, per-runner T/R/W
  kalibratie_boston_2026-12-17.pkl     Boston 2015-2019, per-runner T/R/W

Observed series:
  Falmouth EHS and heat exhaustion per edition -- Stearns et al. 2024 Table 2,
    doi:10.4085/1062-6050-0065.23
  Boston EHS pooled, 3.7 per 10,000 over 136,161 starters -- Breslow et al. 2021,
    doi:10.1249/MSS.0000000000002652

Run: python kalibratie_evenementen.py
"""
import pickle
import sys
import numpy as np
from scipy.optimize import brentq

import hestia_model as hm

JF = [2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019]
EHS_FALMOUTH = np.array([1.60, 1.43, 1.81, 3.93, 1.64, 2.57, 0.90, 2.69])   # per 1000
HE_FALMOUTH  = np.array([1.70, 2.09, 1.45, 5.52, 3.37, 3.49, 0.81, 3.64])   # per 1000
EHS_BOSTON   = 0.37                                                          # per 1000, pooled
N_FALMOUTH   = 10_500 * 8      # finishers over the eight editions
N_BOSTON     = 136_161         # starters 2015-2019


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


def _score(d):
    """The Z score with the suite's own weights, from stored per-runner extremes."""
    w_t1, w_t2, w_c, w_d = hm.Z_WEIGHTS
    cl = lambda x: np.clip(x, 0, None)
    return (w_t1 * cl(d['T'] - 39.5) + w_t2 * cl(d['T'] - 40.5)
            + w_c * cl(2.0 - d['R']) + w_d * cl(d['W'] - 3.0))


def _rate(d, intercept):
    return 1000.0 * _sigmoid(intercept + _score(d)).mean()


# [2026-12-19] Which arms the fit reads is now an explicit argument rather than a
# hard-coded filename. The arms of 2026-12-17 are kept as the default so nothing
# changes until the new ones exist and are passed deliberately: the Boston arm of
# 2026-12-17 does not reproduce from any recorded configuration (README issue 24),
# and the replacement built by kalibratie_armen.py carries its provenance in the
# pickle itself. Never make the switch automatic on a file appearing: the shipped
# intercepts must change only when someone means them to.
ARMEN_2026_12_17 = ('kalibratie_falmouth_2026-12-17.pkl', 'kalibratie_boston_2026-12-17.pkl')
ARMEN_2026_12_19 = ('arm_falmouth_2026-12-19.pkl', 'arm_boston_2026-12-19.pkl')

# [2026-12-22] De verscheepte armen na het omzetten van KLEDING_GLAD. Alleen Boston
# is herbouwd: alle acht Falmouth-edities liggen op 20,2 C lucht of warmer en dus
# buiten de verzachte band van [16, 20] C, zodat elke editie exact clo 0,20 houdt.
# test_plausibility bewaakt dat, want KLEDING_OVERGANG_K verruimen zou de
# Falmouth-arm stilzwijgend verouderd maken. De armen van 12-19 blijven staan zodat
# de cijfers van voor deze datum na te rekenen zijn (met HESTIA_KLEDING_TABEL=1).
ARMEN_2026_12_22 = ('arm_falmouth_2026-12-19.pkl',
                    'arm_boston_2026-12-19_zachteclo.pkl')

# [2026-12-23] De verscheepte armen nadat BF_GATE_FLOOR_ERR_CR standaard op 1,0 K
# ging. Die vloer verandert de huiddoorbloeding bij elke kernfout boven setpoint en
# raakt dus BEIDE evenementen, niet alleen het koude eind: daarom zijn alle dertien
# edities opnieuw gebouwd, niet een deel ervan. De armen van 12-22 blijven staan,
# zodat de cijfers van voor deze datum na te rekenen zijn met
# HESTIA_BF_GATE_FLOOR_ERR_CR=0.
ARMEN_2026_12_23 = ('arm_falmouth_2026-12-19_vloer.pkl',
                    'arm_boston_2026-12-19_vloer.pkl')


def _laad_armen(bron):
    """Return (falmouth_per_editie, boston_per_editie) for a pair of arm files.

    The 2026-12-17 Falmouth pickle is keyed '<clo>|<year>'; the arms built by
    kalibratie_armen.py are keyed by year alone and carry their configuration in
    each edition's dict. Both shapes are accepted so a rerun on either is possible.
    """
    fpad, bpad = bron
    F = pickle.load(open(fpad, 'rb'))
    B = pickle.load(open(bpad, 'rb'))
    if all(isinstance(k, str) and '|' in k for k in F):
        f = {j: F['0.20|%d' % j] for j in JF}
    else:
        f = {int(j): F[j] for j in F}
    return f, {int(j): B[j] for j in B}


# [2026-12-21] De standaard is omgezet naar de herbouwde armen, bewust en in
# dezelfde commit als de hernummering die eruit volgt. De armen van 2026-12-17
# blijven staan zodat de oude cijfers na te rekenen zijn.
def fit_intercepts(bron=ARMEN_2026_12_23):
    """Fit the ehs and ehe intercepts on the stored editions.

    Returns {endpoint: {'intercept': float, 'toelichting': str}}. Called by
    intercept_estimation.py so the shipped numbers and the calibration script
    cannot drift apart; also used by main() for the printed report.

    bron: the pair of arm files to fit on. See ARMEN_2026_12_17 above for why the
    older pair is still the default.
    """
    f, B = _laad_armen(bron)
    jb = sorted(B)
    mean_f = lambda a: np.mean([_rate(f[j], a) for j in JF])
    mean_b = lambda a: np.mean([_rate(B[j], a) for j in jb])

    # [2026-12-20, punt 26] Weeg naar GEVALLEN, niet naar DEELNEMERS.
    # Tot vandaag woog deze functie de twee armen met N_FALMOUTH en N_BOSTON. Voor
    # een cijfer gaat de Poisson-informatie met het aantal gevallen mee en niet met
    # het aantal deelnemers: Falmouth levert circa 174 EHS-gevallen, verdeeld over
    # acht afzonderlijk opgeloste edities, en Boston 50 als een enkel gepoold cijfer.
    # Deelnemerweging gaf Boston 1,62x het gewicht van Falmouth waar informatie 0,29x
    # zegt: een factor 5,6 te veel, en juist op de arm die zowel de minst informatieve
    # is als de enige die niet te reproduceren valt (punt 24). Gevonden door een
    # externe beoordeling op 2026-12-20 en hier nagerekend.
    C_FALMOUTH = EHS_FALMOUTH.mean() / 1000.0 * N_FALMOUTH
    C_BOSTON   = EHS_BOSTON / 1000.0 * N_BOSTON

    def kosten(a):
        return (C_FALMOUTH * (np.log(mean_f(a)) - np.log(EHS_FALMOUTH.mean()))
                + C_BOSTON * (np.log(mean_b(a)) - np.log(EHS_BOSTON)))
    a_ehs = brentq(kosten, -30, 10)
    a_ehe = brentq(lambda a: mean_f(a) - HE_FALMOUTH.mean(), -30, 10)

    return {
        'ehs': {'intercept': a_ehs,
                'toelichting': ('Falmouth %.3f vs %.3f (%+.0f %%), Boston %.3f vs %.3f (%+.0f %%)'
                                % (mean_f(a_ehs), EHS_FALMOUTH.mean(),
                                   100 * (mean_f(a_ehs) / EHS_FALMOUTH.mean() - 1),
                                   mean_b(a_ehs), EHS_BOSTON,
                                   100 * (mean_b(a_ehs) / EHS_BOSTON - 1)))},
        'ehe': {'intercept': a_ehe,
                'toelichting': ('Falmouth heat exhaustion %.3f vs %.3f observed'
                                % (mean_f(a_ehe), HE_FALMOUTH.mean()))},
    }


def fit_gain_intercept(bron=ARMEN_2026_12_23, endpoint='ehs', basis='falmouth'):
    """Fit the intercept AND the gain jointly, per edition. [2026-12-25]

    fit_intercepts above fits one parameter against two AGGREGATE targets: the
    mean of the eight Falmouth editions and Boston's pooled rate. The spread
    across editions never enters its cost, so the suite's response to heat --
    its slope -- was never fitted. It was inherited from the physiology
    unchecked, and measured 1.7x too steep against the observed record
    (README issue 36). A logistic on level alone cannot correct a slope.

    This fits (intercept, gain) on the eight Falmouth editions INDIVIDUALLY
    plus Boston pooled, weighted by expected cases, which is the suite's own
    weighting rule (punt 26). It returns the fit AND the diagnostics that make
    the trade-off visible, because the two arms cannot both be satisfied: a
    gain that fixes Falmouth's slope roughly doubles Boston's over-prediction.
    Nothing here changes what the suite reports; hestia_model.Z_GAIN decides
    that and stays at 1.0 until a value is chosen deliberately.
    """
    from scipy.optimize import minimize
    f, B = _laad_armen(bron)
    jb = sorted(B)
    obs = EHS_FALMOUTH if endpoint == 'ehs' else HE_FALMOUTH
    n_ed = 10_500                       # finishers per Falmouth edition

    def tarief(d, a, g):
        return 1000.0 * _sigmoid(a + g * _score(d)).mean()

    def kosten(x):
        a, g = float(x[0]), float(x[1])
        s = 0.0
        for i, j in enumerate(JF):
            o = obs[i]
            s += (o / 1000.0 * n_ed) * (np.log(max(tarief(f[j], a, g), 1e-9)) - np.log(o)) ** 2
        # [2026-12-25] basis='falmouth' is what SHIPS: the suite is aimed at
        # recreational runners, and Boston is a qualified, far better supported
        # field, so it leaves the cost and becomes a reported consequence.
        # basis='beide' keeps the old behaviour for comparison.
        if endpoint == 'ehs' and basis == 'beide':
            rb = np.mean([tarief(B[j], a, g) for j in jb])
            s += (EHS_BOSTON / 1000.0 * N_BOSTON) * (np.log(max(rb, 1e-9))
                                                     - np.log(EHS_BOSTON)) ** 2
        return s

    start = -8.7 if endpoint == 'ehs' else -8.36
    r = minimize(kosten, x0=[start, 1.0], method='Nelder-Mead',
                 options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000, maxfev=4000))
    a, g = float(r.x[0]), float(r.x[1])
    T = np.array([float(f[j]['T_lucht']) for j in JF])
    V = np.array([tarief(f[j], a, g) for j in JF])
    rb = (np.mean([tarief(B[j], a, g) for j in jb]) if endpoint == 'ehs' else float('nan'))
    return {
        'intercept': a, 'gain': g, 'succes': bool(r.success), 'basis': basis,
        'helling_model': float(np.polyfit(T, np.log(V), 1)[0]),
        'helling_waargenomen': float(np.polyfit(T, np.log(obs), 1)[0]),
        'mad_per_1000': float(np.mean(np.abs(V - obs))),
        'correlatie': float(np.corrcoef(V, obs)[0, 1]),
        'boston': float(rb),
        'boston_afwijking_pct': (100.0 * (rb / EHS_BOSTON - 1.0)
                                 if endpoint == 'ehs' else float('nan')),
        'per_editie': {j: (float(V[i]), float(obs[i])) for i, j in enumerate(JF)},
    }


def main(bron=None):
    # [2026-12-19] main() leest dezelfde armen als fit_intercepts. Met een argument,
    # of met --armen 2026-12-19 op de opdrachtregel, de nieuwe.
    # [2026-12-20] main() herhaalde de fit in plaats van fit_intercepts aan te roepen,
    # met een eigen kopie van de kostenfunctie. Die kopie droeg vandaag nog de
    # deelnemerweging terwijl fit_intercepts al op gevalsweging over was: precies de
    # drift tussen twee kopies van een berekening die dit project elders juist vermijdt
    # (zie de reden waarom intercept_estimation.py fit_intercepts aanroept). Nu is er
    # nog een kopie.
    bron = bron or ARMEN_2026_12_23
    f, B = _laad_armen(bron)
    jb = sorted(B)
    mean_f = lambda a: np.mean([_rate(f[j], a) for j in JF])
    mean_b = lambda a: np.mean([_rate(B[j], a) for j in jb])
    _fit = fit_intercepts(bron)
    a_ehs = _fit['ehs']['intercept']
    a_ehe = _fit['ehe']['intercept']

    print("ehs intercept (13 editions of two events, case weighted): %.6f" % a_ehs)
    print("  Falmouth %6.3f against %6.3f observed  (%+.0f %%)"
          % (mean_f(a_ehs), EHS_FALMOUTH.mean(), 100 * (mean_f(a_ehs) / EHS_FALMOUTH.mean() - 1)))
    print("  Boston   %6.3f against %6.3f observed  (%+.0f %%)"
          % (mean_b(a_ehs), EHS_BOSTON, 100 * (mean_b(a_ehs) / EHS_BOSTON - 1)))
    print()
    print("ehe intercept (Falmouth heat exhaustion): %.6f" % a_ehe)
    for i, j in enumerate(JF):
        v = _rate(f[j], a_ehe)
        print("  %d  %5.2f against %5.2f observed  (%+.0f %%)"
              % (j, v, HE_FALMOUTH[i], 100 * (v / HE_FALMOUTH[i] - 1)))
    print()
    print("In hestia_model.COLLAPSE_ENDPOINTS: ehs %.6f, ehe %.6f"
          % (hm.COLLAPSE_ENDPOINTS['ehs']['intercept_kal'],
             hm.COLLAPSE_ENDPOINTS['ehe']['intercept_kal']))


if __name__ == '__main__':
    main(ARMEN_2026_12_23 if '--armen' in sys.argv
         and '2026-12-19' in sys.argv else ARMEN_2026_12_17)
