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


def fit_intercepts():
    """Fit the ehs and ehe intercepts on the stored editions.

    Returns {endpoint: {'intercept': float, 'toelichting': str}}. Called by
    intercept_estimation.py so the shipped numbers and the calibration script
    cannot drift apart; also used by main() for the printed report.
    """
    F = pickle.load(open('kalibratie_falmouth_2026-12-17.pkl', 'rb'))
    B = pickle.load(open('kalibratie_boston_2026-12-17.pkl', 'rb'))
    f = {j: F['0.20|%d' % j] for j in JF}
    jb = sorted(B)
    mean_f = lambda a: np.mean([_rate(f[j], a) for j in JF])
    mean_b = lambda a: np.mean([_rate(B[j], a) for j in jb])

    def kosten(a):
        return (N_FALMOUTH * (np.log(mean_f(a)) - np.log(EHS_FALMOUTH.mean()))
                + N_BOSTON * (np.log(mean_b(a)) - np.log(EHS_BOSTON)))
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


def main():
    F = pickle.load(open('kalibratie_falmouth_2026-12-17.pkl', 'rb'))
    B = pickle.load(open('kalibratie_boston_2026-12-17.pkl', 'rb'))
    f = {j: F['0.20|%d' % j] for j in JF}
    jb = sorted(B)

    mean_f = lambda a: np.mean([_rate(f[j], a) for j in JF])
    mean_b = lambda a: np.mean([_rate(B[j], a) for j in jb])

    # ehs: one intercept on both events, weighted by participants, on the log scale
    def kosten(a):
        return (N_FALMOUTH * (np.log(mean_f(a)) - np.log(EHS_FALMOUTH.mean()))
                + N_BOSTON * (np.log(mean_b(a)) - np.log(EHS_BOSTON)))
    a_ehs = brentq(kosten, -30, 10)

    # ehe: its own intercept on the observed heat-exhaustion series
    a_ehe = brentq(lambda a: mean_f(a) - HE_FALMOUTH.mean(), -30, 10)

    print("ehs intercept (13 editions of two events, participant weighted): %.6f" % a_ehs)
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
    main()
