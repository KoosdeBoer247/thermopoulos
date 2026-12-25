# Repairing the gain: the slope was never fittable, and the two arms disagree

2026-12-25. `hestia_model.Z_GAIN`, `kalibratie_evenementen.fit_gain_intercept`,
`versterking_fit_2026-12-25.py`, `test_z_gain_2026_12_25.py`.

## 1. The defect is structural, not a bad value

`fit_intercepts` fits **one** parameter -- an intercept -- against **two
aggregate** targets: the mean of the eight Falmouth editions and Boston's pooled
rate. The spread across editions never enters its cost. So the suite's response
to heat, its SLOPE, was never fitted at all. It was inherited from the
physiology unchecked, and README 36 measured it at 0.415 per degC against 0.243
observed and 0.250 in DeMartini's independent regression: 1.7 times too steep.

A logistic fitted on level alone cannot correct a slope. That is the whole of
the diagnosis, and it explains why the error survived four earlier
recalibrations: none of them could see it.

## 2. W_T2 is exhausted, so a new lever was needed

The 2026-12-16 work used W_T2 for exactly this, and chose 0.10 because a single
intercept then fitted both arms while the cool/warm ratio came out at 2.69
against an observed 2.6 -- unfitted, and a genuinely strong result at the time.
Re-measured today, with the intercept refitted at each value:

| W_T2 | intercept | slope | x too steep | MAD /1000 |
|---|---|---|---|---|
| 0.00 | -8.65484 | 0.394 | 1.62 | 0.612 |
| **0.10 (shipped)** | **-8.72035** | **0.415** | **1.71** | **0.690** |
| 0.25 | -8.82652 | 0.448 | 1.84 | 0.811 |
| 1.00 | -9.51349 | 0.633 | 2.60 | 1.472 |

Taking W_T2 all the way to zero moves the slope only 0.415 to 0.394. The lever
is spent; the residual over-steepness is not reachable through the weights.

**And the 2026-12-16 justification no longer holds.** The arm rebuilds (coastal
correction, gate floor) moved the WBGT values, so the cool/warm split moved with
them. The observed ratio is now **1.89**, not 2.6, and the shipped configuration
gives **3.62** against it. The unfitted agreement that justified W_T2 = 0.10 has
been invalidated by the rebuilds -- worth knowing, and not something anyone
would have noticed without measuring it again.

## 3. The gain works, and every setting trades one arm against the other

`p = sigmoid(intercept_kal + Z_GAIN * Z)`, with the intercept refitted at each
gain:

| gain | intercept | slope | x too steep | MAD /1000 | corr | Boston | cool | warm |
|---|---|---|---|---|---|---|---|---|
| **1.000 (shipped)** | -8.72035 | 0.415 | 1.71 | 0.690 | 0.9573 | **+28 %** | 0.58 | 1.05 |
| 0.834 | -8.26399 | 0.344 | 1.41 | 0.478 | 0.9627 | +54 % | 0.68 | 0.99 |
| 0.750 | -8.04852 | 0.308 | 1.27 | 0.377 | - | +70 % | - | - |
| 0.659 | -7.82578 | 0.269 | 1.11 | **0.348** | - | +89 % | - | - |
| 0.586 | -7.65749 | **0.239** | **0.98** | 0.389 | 0.9684 | **+105 %** | 0.79 | 0.84 |

0.834 is the cost-optimal joint fit, 0.659 minimises Falmouth's MAD, 0.586
matches the observed slope exactly. Falmouth improves monotonically down to
about 0.6 on every measure that concerns it -- slope, MAD, correlation, and the
convergence of the cool and warm ratios toward 1.

**And Boston worsens monotonically, from +28 % to +105 %.** Forcing Boston to fit
exactly instead (intercept solved on Boston alone) wrecks Falmouth: MAD 1.250,
every edition under-predicted by about 0.4. The two arms cannot both be
satisfied. The gain does not remove the error; it moves it between them.

## 4. Why that is itself informative

Boston is a marathon, Falmouth 11.26 km. A gain is dimensionless and global, so
if a single value could serve both, the over-steepness would be a pure scoring
artefact. It cannot. Two further signs point the same way: the EHS and EHE
endpoints want different gains (0.659 and 0.614), and the EHE fit overshoots in
the other direction (slope 0.250 against 0.327 observed, now too FLAT).

A single physiological gain should serve both endpoints and both distances. That
it does not says the gain is absorbing something structural -- the thermal
model's response to air temperature -- and that the real repair belongs there,
not in the scoring.

## 5. What is shipped, and what is not

**Shipped:** the mechanism. `Z_GAIN` exists, is applied at all three places the
score becomes a probability, and `fit_gain_intercept` fits it jointly per
edition and reports the Boston cost alongside, so the trade-off cannot be quoted
without it. Thirteen checks lock the behaviour, including that the default
reproduces the intercept-only probability exactly.

**Not shipped:** any change to what the suite reports. `Z_GAIN` stays at
**1.0**. Every value that improves Falmouth costs Boston, and choosing between
two real events is the author's decision, not a technical optimum. Setting it
silently would recalibrate every risk figure the suite produces.

## 6. The recommendation

Three options, in the order I would put them:

1. **Leave it at 1.0 and fix the thermal response instead.** The gain cannot
   serve both arms, both endpoints disagree about it, and section 4 says why.
   The number to aim at is now known: the core-temperature distribution must
   respond about 40 % less steeply to air temperature. That is a real target
   where before there was only "too hot".
2. **0.659, the MAD optimum**, if a better Falmouth number is wanted now. It
   nearly halves the mean absolute deviation (0.690 to 0.348) and brings the
   slope to 1.11x. Boston then reads +89 %, which must be stated wherever a
   marathon figure is quoted.
3. **0.586, slope exact**, only if the slope itself is the deliverable. It has a
   worse MAD than 0.659 and the worst Boston of all.

I would not take 2 or 3 without first checking whether Boston's pooled 0.37 per
1000 deserves the weight it is being given: it is 50 cases as a single number
against Falmouth's 174 across eight separately resolved editions, with an
independent published regression agreeing with Falmouth's slope to within 3 %.
That check is a day's work and would settle which arm the gain should serve.
