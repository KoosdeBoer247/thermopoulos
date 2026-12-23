# What the gate floor does to the calibration: almost nothing, and that is the point

**Date:** 2026-12-23 · **Prompted by:** the author's decision to ship
`BF_GATE_FLOOR_ERR_CR` in the full suite.

## 1. Boston, rebuilt in full

All five editions, n = 500, seed 42, floor at 1.0 K. The recorded weather is
identical to the shipped arm on every edition to machine precision, so this
rebuild isolates the floor (see section 3 for why that had to be checked).

| edition | clo | median core | EHS % |
|---|---|---|---|
| 2015 | 0.41 | 39.175 -> 38.609 (**-0.566**) | 0.60 -> 0.60 |
| 2016 | 0.22 | 39.143 -> 39.137 (-0.006) | 0.80 -> 0.80 |
| 2017 | 0.22 | 38.980 -> 38.938 (-0.042) | 0.20 -> 0.20 |
| 2018 | 0.45 | 39.333 -> 38.687 (**-0.646**) | 1.00 -> 1.00 |
| 2019 | 0.27 | 39.058 -> 39.051 (-0.006) | 3.80 -> 3.80 |

Arm mean EHS 1.280 % -> 1.280 %. The PAIRED comparison is exact; the 1.280 % itself is 32 cases in 2500 and carries about +-0.23 pp of Poisson, so it should not be quoted to three decimals outside this repo.

**That invariance is real, and was tested the way the author taught me to test one
after the cold-limit sweep of 2026-12-22 reported an unchanged 3.0 % that turned
out to be a near miss.** The cases are the SAME runners, index for index, in every
edition. The 25 hottest runners per edition move by a median of 0.000 to
-0.003 degC (2016 is exactly 0.000; the range given before 2026-12-23 said -0.001 to -0.003 and overstated how consistent it was). The nearest non-case sits 0.369 to 1.211 degC below the threshold, not
the 0.09 to 0.12 degC of the cold-limit sweep. Nothing here is poised on a
threshold.

The mechanism is the same one the heat-balance decomposition showed: the floor only
acts where the skin is cold enough for the local gate to be suppressing. A runner
heading for 40.5 degC has warm skin, so there was nothing to suppress. The floor
moves the median on the two cold editions by more than half a degree and leaves the
tail alone -- the right arm of the U-curve, again.

## 2. Falmouth, probed at both ends

The real Falmouth rebuild is blocked (section 3), but the question "does the floor
touch Falmouth at all" can be answered today, because a floor-on and a floor-off run
on the SAME weather are comparable whether or not that weather is the shipped one.
Both bracketing editions, n = 500, seed 42.

| edition | air | median core | largest single runner | EHS | EHE |
|---|---|---|---|---|---|
| 2015 (warmest) | 24.7 | 41.0650 -> 41.0648 (-0.0002) | -0.0014 | 99 -> 99, same runners | 108 -> 108, same |
| 2018 (coolest) | 20.2 | 39.2121 -> 39.2000 (-0.0121) | -0.3584 | 2 -> 2, same runners | 5 -> 5, same |

Over all 1,000 runners: median -0.0014 degC, 95th percentile of |dT| 0.055, maximum
0.358. All eight Falmouth editions lie between 20.2 and 24.7 degC air at clo 0.20,
so these two bracket the set; and with the coastal correction restored two editions
move WARMER, further from the end where the floor can act.

## 3. Why the Falmouth arm is not rebuilt yet

Open-Meteo's shared daily quota is spent, and the ERA5 land-sea correction had a
second fetch that the weather cache never covered. It failed silently and the build
carried on with different weather: Falmouth 2013 -0.574 degC, 2014 -0.617, 2018
+0.023, the other five exactly 0.000, all five Boston editions exactly 0.000
(Hopkinton is inland). Caught before any number was used. `haal_periode()` now
caches, `weercache_vullen.py` fills it, `kalibratie_armen.py` restores it. README
issue 29.

## 4. What it costs the calibration

Fitted on the shipped Falmouth arm together with the new Boston arm -- a preview,
not a shippable pair, but a fair one given section 2:

| endpoint | shipped | with the floor | change |
|---|---|---|---|
| ehs | -8.614766 | -8.612068 | **+0.002698** |
| ehe | -8.218657 | -8.218657 | 0.000000 |

That is 0.27 % in the EHS odds and nothing at all in EHE, against renumberings of 12
and 44 % earlier this week. **So shipping the floor is nearly free on the
calibration side.** What it changes is the cool-weather behaviour it was built for,
and what it costs is the agreement with Veltmeijer that the artefact used to
manufacture (`onderzoek_poortvloer_2026-12-22.md`).

## 5. Open

The real Falmouth rebuild, once the coastal cache is filled from a connection with
quota left; then the final fit, the golden reference, the test suite and a zip. On
the evidence above the shipped intercepts are expected to move in the third decimal
or not at all, so that rebuild is provenance rather than a change of numbers -- but
it is not skipped on that account.
