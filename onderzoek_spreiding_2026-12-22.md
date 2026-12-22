# Is the simulated field too homogeneous? Mostly no, and the gap is smaller than it looked

**Date:** 2026-12-22 · **Prompted by:** the author asking whether %VO2max and sweat
capacity are too narrowly distributed in the field against what the literature
measures, after the warm-up turned out to explain none of the tail gap.

## 1. The population's own spread, measured

In a 15-km field of 3000 drawn with `sample_pace=True`:

| | mean | sd | CV |
|---|---|---|---|
| VO2max (mL/kg/min) | 49.5 | 7.8 | 15.8 % |
| %VO2max at race pace | 0.772 | 0.065 | 8.4 % |
| sweat factor | 0.796 | 0.150 | 18.9 % |
| pace (min/km) | 5.89 | 0.98 | 16.7 % |
| absolute load, VO2max x %VO2max | 38.1 | 6.4 | 16.7 % |

%VO2max is the narrowest of these, and it is narrow by construction: it is not
drawn freely but derived as `vo2_at_event_pace / vo2max` plus 0.04 of economy
noise, so a fitter runner runs faster and partly cancels their own advantage
(VO2max against %VO2max: r = -0.20; VO2max against pace: r = -0.86).

Peak core depends on %VO2max with a slope of 3.3 degC per unit, so one sd of
%VO2max is worth 0.21 degC of core, and %VO2max accounts for about 0.21 of the
0.71 total sd at 16.1 km.

## 2. But the field is not globally too narrow

Across the thirteen calibration editions the suite's own spread in peak core runs
from 0.25 degC at WBGT 5.9 to 0.67 degC at WBGT 26.3, and at the warm end it
matches the 0.6 to 0.7 that the field studies report. So the population can
generate the observed spread; it fails to at the cool end.

A caution on that comparison, which I first drew too quickly: the regression of
spread on WBGT across both arms (r = 0.69) confounds weather with event, because
Falmouth is 11.26 km and Boston 42.195 km. Within Boston alone the spread rises
from 0.25 at WBGT 5.9 to 0.38 at 18.7, which is a real but much weaker cool-end
compression than the cross-event figure suggests.

## 3. The literature: the observed spread is reproducible, and its causes are not the suite's variables

The decisive paper is the companion to the one the author pointed at: the same
runners measured over **two** editions of the same 15-km race, roughly a year
apart: a within-subject comparison of gastrointestinal temperature across two
editions of the Seven Hills Run in Nijmegen, read
in full from the Liverpool John Moores repository
(doi 10.1055/s-0034-1398676).

Conditions and outcome in both races were nearly identical: race 1 at WBGT 11 degC, dry bulb 10.5, 87 % humidity, wind 3.4
to 5.4 m/s; race 2 at WBGT 12.5, dry bulb 11.5, 88 % humidity, wind 3.4 to
7.9 m/s, with a finish temperature of 39.4 +/- 0.6 degC in
both races and an exercise-induced rise of 1.9 +/- 0.8 against 1.8 +/- 0.8 degC,
ranging across subjects from 0.4 to 3.6 degC. So a finish sd of 0.6 degC
at this condition is reproducible rather than one race's accident, and the span
of individual responses is enormous.

What matters more is **what fails to explain it**. Age, BMI and
pre-race fluid intake did not significantly predict the second race's finish
temperature in the multivariate model, and fluid intake showed no effect at
all; the warm-up rise was significant only in the
univariate analysis, the first race's own finish temperature was the strongest
predictor, pointing to a stable individual component, and the authors speculate
about intrinsic factors such as genetic differences and a shifted hypothalamic
temperature set point, which they did not measure. Those are precisely the
variables the suite already carries -- age, BMI, fitness, hydration -- and in this
cohort they carry almost nothing.

## 4. The reframing: half the observed spread is not the suite's to reproduce Finish temperature correlated between the two races at
r = 0.50 (p < 0.001), rising to r = 0.59 after excluding the 14 runners whose
race speed differed by more than 5 % between editions.

Write a runner's finish temperature as a stable part S, which is the same runner
every year, plus a race-specific part E. If the two are independent, the
between-race correlation is var(S)/var(total), so sd(S) = sqrt(r) x sd(total):

| r | stable sd | race-specific sd |
|---|---|---|
| 0.50 | 0.424 degC | 0.424 degC |
| 0.59 | 0.461 degC | 0.384 degC |

The suite is deterministic given a runner's parameters. It has no race-specific
term at all, so **its 0.32 belongs against the stable 0.42 to 0.46, not against
the 0.60.** The missing stable spread is then 0.28 to 0.33 degC, not the 0.51 that
the raw comparison implies. The field is about a quarter to a third too
homogeneous in its stable component, not half.

That also sharpens what is missing. An individual core set point -- the authors'
own first guess -- is a mechanism the suite could carry and, unlike the warm-up
measured earlier today, one that persists: the note at JOS3_REST_CORE_SHIFT
records that shifting the nodes alone is steered back while shifting the set
points along holds. At the resting-core spread the suite already cites for other
purposes (Sund-Levander's rectal norms of 36.7 to 37.5 degC in men, so an sd near
0.2 degC) and a gain of 1, it would lift the suite's 0.32 to 0.38, against a
target of 0.42 to 0.46. That closes roughly half to two thirds of the stable gap
and is the cheapest candidate, but the gain has not been measured and is assumed
here; measuring `dT_peak / dT_setpoint` directly is a small run and should come
before any of this is built.

## 5. The consequence for the tail, which is the point

The suite's purpose is to count cases, and cases live in the tail. Two things
follow, and they pull in opposite directions.

The suite's missing **stable** spread is modest, so between-runner modelling is
closer to right than the raw sd comparison suggested.

But the race-specific half -- an sd of about 0.4 degC, the same size as the stable
part -- produces real cases every year. A runner who is under-slept, recovering
from illness, or on medication finishes hotter than his own average, and the
observed 15 % reaching 40 degC includes those. A deterministic suite cannot
produce them from population parameters at all. So even a perfectly calibrated
between-runner model will under-count the tail at this condition, and closing
that would need a within-runner stochastic term rather than a wider population.
Whether the suite should carry such a term is a decision for the author: it
would widen every prediction interval and it cannot be validated against the
two-race data without the individual records.

## Sources

Read in full: Veltmeijer 2015 (J Sci Med Sport, author manuscript) and
Veltmeijer 2015 (Int J Sports Med, author manuscript). Both DOIs resolve, neither
is retracted, and neither carries a correction or expression of concern. Note
that the Int J Sports Med paper contradicts itself in two places (the second
race's baseline temperature differs between abstract and results, and Table 1's
sex counts sum to 59 against the 58 participants reported), and one regression
confidence interval in it does not contain its own coefficient.
