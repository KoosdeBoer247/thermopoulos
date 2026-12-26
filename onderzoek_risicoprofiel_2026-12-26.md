# Which profile carries the load: physiology only, for responders

2026-12-26, at the author's request. `risicoprofiel.py`,
`risicoprofiel_demo_2026-12-26.py`, `test_risicoprofiel_2026_12_26.py`.

## 1. Why this is a stronger claim than any incidence figure

Everything the suite reports as a rate per 1000 passes through a fitted intercept
and gain, and README 39 established that those cannot be validated across events:
an observed count depends on the medical density and the case definitions of the
event that produced it. The per-runner trajectory passes through no fitted
constant at all, and the record proves it: when the whole calibration was
replaced on 2026-12-25, **48 of 14760 golden-reference fields moved, every one in
the collapse-probability outputs and not one in a trajectory**.

So "who is carrying the heaviest load" is answerable from physiology alone, and
the answer does not move when the calibration does.

## 2. What is observable, and what is not

The report separates them, because a profile stated in VO2max is useless at a
first-aid post:

- **Observable or askable in seconds:** age, sex, build (BMI), pace, and whether
  painkillers were taken.
- **Background, drives the physiology but invisible at the roadside:** VO2max,
  body-fat percentage, sweat factor, relative intensity.

## 3. What the physiology says, and it is not the intuitive answer

DtD 2024 as it was (23.40 degC, WBGT 24.30) and the same race at +6 degC, N = 500,
seed 42. The loaded group is **faster, fitter and slightly leaner** than the rest:

| | DtD, stop candidate | DtD, core >= 40.5 | +6 degC, stop candidate | +6 degC, core |
|---|---|---|---|---|
| share loaded | 12.0 % | 24.4 % | 35.8 % | 82.2 % |
| pace, loaded vs rest | 5.2 / 6.1 | 4.7 / 6.3 | 5.6 / 6.2 | 5.6 / 7.2 |
| separation, pace | -1.03 sd | **-2.31 sd** | -0.31 sd | **-2.08 sd** |
| VO2max, loaded vs rest | 50.8 / 47.9 | 59.2 / 46.2 | 48.7 / 48.3 | 50.6 / 41.1 |
| BMI, loaded vs rest | 21.7 / 22.5 | 21.9 / 22.6 | 22.2 / 22.6 | 22.4 / 22.6 |
| relative intensity | **+1.82 sd** | +0.53 sd | **+1.46 sd** | +0.52 sd |

**Pace is the only stable observable.** It separates in every cell and always in
the same direction. Age changes sign between cells (+0.13, -0.30, +0.24, -0.15),
painkiller use shows no consistent signal (17/26, 24/25, 23/25, 24/28), and sex
separates on the core marker but not on the cardiovascular one. None of those
three is usable.

This is the opposite of the intuitive picture of an overweight, unfit runner, and
it agrees with what the clinical literature reports: exertional heat stroke
strikes the younger, faster, hard-pushing runner, while the back of the field
gets heat exhaustion. **One honest caveat:** HESTIA derives MET from pace, so
"faster runners produce more heat" is partly built in. What is NOT built in is
whether the dissipation side compensates -- and the model says it does not, which
is the substantive finding.

## 4. The rule, judged out of sample

A first version searched for a rule and scored it on the same runners. It showed:
the "best" rule came out as age-plus-pace on one cell and pace-only on another,
with different thresholds -- a rule fitted to noise. The search now runs on one
half of the field and is reported on the other, which costs nothing.

| scenario | rule found | flags | of those loaded | base rate | catches |
|---|---|---|---|---|---|
| DtD, stop candidate | age >= 36 AND pace <= 5.8 | 62 of 250 | **26 %** | 12 % | 55 % |
| DtD, core >= 40.5 | pace <= 5.3 | 83 of 250 | **60 %** | 21 % | 96 % |
| +6 degC, stop candidate | pace <= 6.7 | 176 of 250 | 40 % | 35 % | 80 % |
| +6 degC, core | pace <= 6.7 | 176 of 250 | 96 % | 83 % | 82 % |

## 5. The operational finding

**Targeting works when the problem is selective, and stops working when it is
severe.** On DtD as it ran, watching the runners under about 5:18 per km catches
96 % of everyone who crosses 40.5 degC and nearly triples the hit rate over
watching at random. At +6 degC the same rule is almost worthless -- not because
the rule failed but because 83 % of the field is loaded. **There is no profile to
watch when everyone is in it; what a severe day needs is capacity, not
targeting.** That is a usable thing to tell an organiser in advance, and it comes
out of the physiology with no calibration in it.

Note also that the sharper tool is the less trustworthy one. The core-based
marker gives much better separation (-2.31 sd against -1.03) than the
cardiovascular one, but it is the marker that depends on the level error that
README 27, 31 and 36 record in the warm band. The cardiovascular marker is weaker
and sounder.

## 6. What this is not

A list of bib numbers. The population is sampled from distributions, so runner
147 is not at the start. The output says which characteristics carry the load and
what share of a field like this they are.

And: **rank with it, do not count with it.** The ordering survives a level error
-- that a heavy runner with a low VO2max at this pace stores more heat than a
light trained one is real physiology and holds even if every core temperature is
half a degree high. How many cross 40.5 degC moves with that half degree.
