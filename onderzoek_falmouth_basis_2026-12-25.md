# Falmouth as the base: the recalibration, and what it costs

2026-12-25, at the author's decision. The suite is aimed at **recreational
runners**. Boston's field is qualified amateurs whose races are also far better
supported, so the model adds least there. Boston therefore leaves the cost
function and becomes a **reported consequence**, not a fitted target.

## 1. The code already agreed with the decision before it was made

Both arms ran with `training_factor = 0.25` where the generator's own default is
0.0 -- a lightly trained field -- and nothing in `EVENEMENTEN` distinguishes
Boston from Falmouth except location, distance (42.195 against 11.26 km) and
window length. The suite never modelled a population difference between the two
events at all.

And the sign of the old mismatch is exactly what that must produce: run a
recreational population through a race only qualified runners enter, and you
over-predict. Boston was over-predicted by 28 %. So the arm that was pulling the
fit was the arm whose population the model never represented.

## 2. What was fitted

Intercept **and** gain jointly, on the eight Falmouth editions **individually**,
case-weighted (`fit_gain_intercept(basis='falmouth')`). Five starting points
converge on the same optimum to six decimals.

| endpoint | intercept | gain |
|---|---|---|
| ehs | -8.720346 -> **-7.296192** | 1.0 -> **0.528760** |
| ehe | -8.358135 -> **-7.212438** | 1.0 -> **0.613525** |
| hospitalisation | -7.918707 (unchanged) | no gain: a single pooled transport rate has no per-edition resolution for a slope to be fitted against |

The two endpoints want **different** gains, which is why the gain now sits with
the endpoint rather than as one module constant. `Z_GAIN` remains as the
fallback and the environment override for sweeps.

## 3. What it buys

| | shipped before | now |
|---|---|---|
| MAD, EHS | 0.690 /1000 | **0.197** |
| slope, EHS | 0.415 (1.71x too steep) | 0.215 (0.88x, slightly flat) |
| correlation, EHS | 0.9573 | **0.9692** |
| worst edition, EHS | 0.54 of observed | **0.85** |
| cool four / warm four | 0.58 / 1.05 | **1.03 / 1.02** |
| mean, EHS | 1.93 against 2.07 | **2.08** against 2.07 |
| MAD, EHE | 0.856 /1000 | **0.456** |
| slope, EHE | 0.414 (1.27x) | 0.250 (0.76x) |
| correlation, EHE | 0.9132 | **0.9348** |

Every Falmouth edition now falls between 0.85 and 1.24 of observed, against
0.54 to 1.42 before, and the cool and warm halves are balanced to within 3 %.

## 4. What it costs, and this must travel with every figure

**Boston goes from +28 % to +177 %.** The suite now over-predicts a qualified
marathon field by nearly a factor three. That is not a defect of this
calibration; it is the deliberate consequence of choosing whom it is for. It has
to be stated wherever a marathon, a qualified field or any well-supported event
is reported, and the recorded commentary at the endpoint says so.

The EHE slope also went from 1.27x too steep to 0.76x, i.e. slightly too FLAT.
Both endpoints now err on the flat side rather than the steep side, which is the
safer direction for a warning instrument in a cool range and the less safe one
in extreme heat -- where README issues 27, 31 and 36 already say no absolute
figure should be quoted without its band.

## 5. The direction of the change, by score

| Z | before /1000 | after /1000 | factor |
|---|---|---|---|
| 0 | 0.163 | 0.678 | 4.15 |
| 2 | 1.205 | 1.949 | 1.62 |
| 3 | 3.268 | 3.302 | 1.01 |
| 4 | 8.833 | 5.590 | 0.63 |
| 6 | 61.78 | 15.93 | 0.26 |
| 10 | 782.4 | 118.3 | 0.15 |

The crossover is at **Z = 3.02**: below it the reported risk rises, above it it
falls. That is precisely the correction the measurement asked for -- the cool
end was under-predicted at 0.58 of observed, the extreme end over-predicted --
and it is why the warm-side figures of README 27 and 31 fall sharply while
nothing in the cool range is softened.

## 6. Verification

Golden reference regenerated: **48 of 14760 fields moved**, all numeric, all in
the collapse-probability outputs (`engine_df` 32, `engine_stats` 8,
`loper_per_run` 8), median change +0.0738 -- a rise, which is correct for the
mild scenario the dump runs. Nothing else moved, which is what a change confined
to the score-to-probability map should do.

Full suite green. `test_plausibility_2026_10_14.py` and
`test_z_gain_2026_12_25.py` (19 checks) carry the new values, including that the
Falmouth fit reproduces the shipped gain and intercept from code, that the two
endpoints carry different gains, and that the old both-arms basis is still
available for comparison.

## 7. What this does not fix

Nothing in the physiology. The core-temperature distribution is exactly as it
was: Falmouth 2015 still puts 89.8 % of its field above 40.5 degC and reaches a
median peak of 41.250. This recalibration corrects what the suite REPORTS, not
what it COMPUTES. The deeper finding of README 37 stands: a dimensionless gain
cannot serve two distances and two endpoints, and that it must differ between
them says the thermal response itself is what is really off.

What changed today is that the suite now reports recreational-field risk
accurately, for the population it is actually meant for.
