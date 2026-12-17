# EHS recalibrated on real editions, and EHE given a calibration at all

17 December 2026, evening. Carried out at the author's request: the aim was
stated as EHS and EHE reasonably matching reality, by whatever route.

## 1. What was wrong

The `ehs` intercept was fitted on `REF_CONDITIONS_BOSTON`, a synthetic day of dry
bulb rising 18 to 22 degC. The 4.5 / 10,000 target it was fitted to was counted on
the real Boston editions, which ran cooler (issue 18). The result:

| | Model | Observed | |
| --- | --- | --- | --- |
| Falmouth 2012-2019 | 0.758 | 2.071 | factor 2.73 low |
| Boston 2015-2019 | 0.229 | 0.370 | factor 1.62 low |

`ehe` had no calibration at all. It was reported only as a raw criterion count,
about 18 times the observed rate.

## 2. What was changed

**`ehs`: the calibration basis.** One intercept fitted on the real editions of
both events, weighted by participants (84,000 Falmouth finishers over eight
editions, 136,161 Boston starters over five), on the log scale.

    intercept_kal  -9.099201  ->  -8.417054
    p_obs          4.5/10,000 ->  1.019/1,000   (participant-weighted observed rate)

| | Model | Observed | Deviation |
| --- | --- | --- | --- |
| Falmouth | 1.496 | 2.071 | **-28 %** |
| Boston | 0.452 | 0.370 | **+22 %** |

Per Falmouth edition: 2019 -2 %, 2015 -17 %, 2018 -34 %, 2016 -36 %, 2012 -37 %,
2017 -37 %, 2013 -40 %, 2014 -49 %.

**`ehe`: a new endpoint.** Fitted on the observed heat-exhaustion series that
[Stearns et al. 2024](https://doi.org/10.4085/1062-6050-0065.23) (not read in full;
Table 2 was read) gives per edition for the same eight Falmouth years.

    intercept_kal  -7.801276
    p_obs          2.76/1,000

| Year | Model | Observed | Deviation |
| --- | --- | --- | --- |
| 2012 | 1.86 | 1.70 | +10 % |
| 2013 | 1.59 | 2.09 | -24 % |
| 2014 | 1.69 | 1.45 | +17 % |
| 2015 | 6.04 | 5.52 | +9 % |
| 2016 | 1.95 | 3.37 | -42 % |
| 2017 | 3.00 | 3.49 | -14 % |
| 2018 | 1.10 | 0.81 | +36 % |
| 2019 | 4.84 | 3.64 | +33 % |

Five of the eight within 25 %.

Both numbers are reproducible: `kalibratie_evenementen.py` recomputes them from
`kalibratie_falmouth_2026-12-17.pkl` and `kalibratie_boston_2026-12-17.pkl`, both
produced with the repaired clothing absorptivity of 0.70 and clo 0.20 (0.50 for
the cold wet Boston 2018 edition), n = 500 per edition, seed 42.

`hospitalisation` and `first_aid` were not touched. Their reference block replays
the real hourly weather of Dam tot Damloop 2024, so the synthetic-day problem
does not arise there.

## 3. What this is worth, plainly

EHS now lands within about 30 % of the observed rate at both events it has
targets for, where the reference block was a factor of 2.7 and 1.6 out. EHE has
a calibrated figure for the first time, within about 40 % per edition and within
25 % on five of eight. By the practical standard set -- do the numbers reasonably
match reality -- the answer is now yes for both, and was no for either this
morning.

## 4. What it costs and what remains open

**Resolved the same evening: the two scripts no longer diverge.**
`intercept_estimation.py` now carries a third reference basis, `'events'`, beside
the `boston` and `dtd` blocks. Endpoints on it are not simulated against a
synthetic scenario: the script calls `kalibratie_evenementen.fit_intercepts()`,
which is the single source of truth for that fit, so the two cannot drift apart
again. Running `intercept_estimation.py` now reports -8.417054 for `ehs` and
-7.801276 for `ehe`, the shipped values, alongside the reference-block
calibration of `hospitalisation` and `first_aid`, which is unchanged.

**A systematic event difference remains.** Falmouth comes out low across almost
every edition and Boston high; the joint fit splits the difference. One intercept
cannot absorb that, and it means the suite relatively underestimates an 11 km
race in August against a marathon in April. Vermont City (ten editions, 1.2 per
1000) and Dam tot Damloop (three editions, 0.46 per 1000 hyperthermia) would both
sharpen the fit and test whether the difference is distance, season or something
else.

**The observed EHE series is a lower bound.** Heat exhaustion is a medical-tent
diagnosis; runners who slow down, sit in the shade and recover never enter a
record. The true rate is higher than 2.76 per 1000 by an unknown margin, so the
`ehe` intercept is fitted to an under-count.

**Thin inputs.** Boston is pooled only, with no per-edition counts. The suite's
Falmouth hindcast runs +0.69 degC warm against the published WBGT. n = 500 per
edition. The raw criteria are unchanged and still run 12 to 18 times these rates;
they remain screening flags, not case counts.
