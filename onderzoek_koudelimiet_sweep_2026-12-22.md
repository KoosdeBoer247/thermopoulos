# Sweeping the cold-skin limit: level and spread cannot both be met, and the tail does not move at all

**Date:** 2026-12-22 · **Prompted by:** the author asking whether some value of
`COLD_SKIN_LIMIT_K` between 0 and 2 K reaches both the observed level and the
observed spread, and predicting that the relation would not be a straight line.

## 1. The sweep

Veltmeijer's conditions throughout: 15 km, air 10.5 degC, 87 % RH, clo 0.30 from
the as-worn table, N = 300, seed 42, own pace, ceiling on. `jos3_leeftijd`
reloaded between runs so that the environment variable takes effect.

| limit | finish core, median | SD | >= 40 degC |
|---|---|---|---|
| off | **39.133** | 0.328 | **3.0 %** |
| 0.5 K | 38.517 | **0.501** | **3.0 %** |
| 1.0 K | 38.578 | 0.489 | **3.0 %** |
| 1.5 K | 38.634 | 0.473 | **3.0 %** |
| 2.0 K | 38.677 | **0.449** | **3.0 %** |
| 3.0 K | 38.735 | 0.389 | **3.0 %** |
| 5.0 K | 38.883 | 0.316 | **3.0 %** |
| observed | 39.2 | 0.70 total, **0.42 to 0.46 stable** | 15 % |

The spread target is the stable between-runner part, not the total: the
between-race correlation of 0.50 (0.59 among speed-matched runners) gives
sqrt(r) x 0.60 = 0.42 to 0.46, and the rest is race-specific noise a
deterministic suite should not reproduce (`onderzoek_spreiding_2026-12-22.md`).

## 2. The author was right that it is not a straight line, and the shape is informative

The level does not respond linearly to the limit. It drops 0.62 degC at the
tightest clamp and then recovers only slowly as the clamp loosens: at 5 K, which
is a very loose bound, the core is still 0.25 degC below the unlimited value. That
long tail is explained by how far the skin error actually reaches -- the hands
were measured at 22.18 degC on 2026-12-21, so `err_sk` there is about -12 K. A 5 K
clamp still bites hard at the extremities, which is why the curve has not
saturated even at the right-hand edge.

The spread moves monotonically the OTHER way: tightest clamp gives the widest
field (0.501) and the loosest the narrowest (0.316, essentially the unlimited
value).

## 3. No value reaches both targets

- **Level:** nothing reaches 39.2. The closest is the limit OFF, at 39.133.
  Every limit value undershoots, by 0.25 degC at 5 K up to 0.68 degC at 0.5 K.
- **Stable spread:** reached at about 2 K, where the SD is 0.449, inside the
  0.42 to 0.46 band. With the limit off the SD is 0.328, well below it.

So the two pull in opposite directions over the whole range, and there is no
crossing. The answer to the question as asked is no.

## 4. But the column that settles it is the third one

**The share reaching 40 degC is 3.0 % in every single cell**, to three figures,
across a seven-fold range of the limit and a 0.62 degC range of median core. The
same nine runners of the 300 reach 40 degC whether the clamp is off or at its
tightest.

That is the finding, and it is larger than the question. **The cold-skin limit
does not touch the tail at all.** It moves the median and it moves the spread,
but the quantity the suite exists to predict is invariant to it. That is
consistent with the arm measurement of 2026-12-21, where rebuilding Boston under
the limit moved the event split only from +56 % to +55 % and the intercept by
0.002 log-odds; I recorded that then as "the limit reaches only the editions that
produce no cases", without seeing that the same is true runner by runner.

The mechanism is visible in the numbers: the clamp acts on cold skin, and the
runners who reach 40 degC are the ones working hardest, whose skin stays warm
enough that the clamp never engages. The limit is a correction to the cool half
of the field, and the cases come from the warm half of it.

One structural change is worth recording. With the limit on, the median finish
core and the median PEAK core are identical to three decimals in every cell; with
it off they differ (39.133 against 39.247). So the limit moves the peak from
after the finish to the finish itself. That is a real change in the shape of the
exposure, and it is invisible in the endpoint because of the above.

## 5. What this settles

`COLD_SKIN_LIMIT_K` stays off, and the reason is now stronger than "it makes the
level too cold". It is that switching it on would renumber nothing: it buys the
right stable spread at 2 K, costs 0.46 degC of level, and changes no endpoint. As
a repair for the cold-end inversion it is not a trade-off worth making, and as a
repair for the tail it is not a repair at all.

The cool-end problem therefore needs a mechanism that reaches the runners who get
hot, not the ones who get cold. Nothing measured today does that: the pace path
is 0.03 degC after the reactive loop takes its share, non-shivering thermogenesis
is 0.033 degC, the warm-up is zero, and this limit is zero at the tail. The
clothing path is the only one so far that moves an endpoint, and it moves it a
lot -- 0.035 clo shifted Boston 2019 by 37 %.

![Cold-skin limit sweep](koudelimiet_sweep.png)

Median finish core (a) and its standard deviation (b) against the cold-skin
limit, at Veltmeijer's conditions. Dashed grey is the same statistic with the
limit off, which is the limit at infinity. Green is the observation: the mean
finish core in (a), and in (b) the stable between-runner part of the spread, with
the total shown dotted. N = 300 per point, seed 42.


---

## 6. Correction, same day: "does not touch the tail" was too strong

The author, reading the table, said that 3.0 % in every cell looked suspicious
for an engineer. He was right, and checking the stored runs rather than arguing
showed two things.

**The nine are the same nine in all seven cells** -- no runner enters or leaves.
But that is NOT because the limit fails to reach them. It does reach them:

| limit | median peak | the nine, mean | their shift |
|---|---|---|---|
| off | 39.247 | 40.261 | -- |
| 0.5 K | 38.517 | 40.175 | **-0.086** |
| 1.0 K | 38.578 | 40.186 | -0.075 |
| 1.5 K | 38.634 | 40.195 | -0.066 |
| 2.0 K | 38.677 | 40.202 | -0.059 |
| 3.0 K | 38.735 | 40.214 | -0.047 |
| 5.0 K | 38.887 | 40.236 | -0.026 |

So the limit cools the hot runners by 0.03 to 0.09 degC where it cools the median
by 0.62 -- a factor of seven to twenty less, but not zero.

**And the gap at the threshold is only 0.09 to 0.12 degC.** The sorted peaks run
40.25, 40.24, 40.16, 40.14, 40.05, then 39.95, 39.86, 39.81. The 0.086 shift
stays just inside that gap, which is why the count holds at nine. That is a near
miss, not a structural invariance: another seed or another N would move it.

**So section 4's claim is withdrawn.** The correct statement is that the limit
reaches the tail weakly and in a graded way, strongly damped by how hot the
runner already is, and that at N = 300 the damped shift happens not to cross the
threshold.

**A second thing I should have said at the time.** Nine cases in 300 carries a
Poisson standard deviation of three, so the 3.0 % has an uncertainty of about one
percentage point. Reporting it to three figures and then building an argument on
the figures being identical claimed a precision the sample does not support. The
qualitative conclusion -- that the limit buys far less at the tail than at the
median -- survives, but it rests on the shift measured above, not on the count.

This also bears on any tail measurement at this condition with N = 300: a change
of one or two cases is noise. A clothing sweep at the same N can show a large
effect (Boston 2019 moved 25.2 % to 4.6 %) but not a small one.
