# Should the suite stop a runner at a core temperature? What the evidence says

**Date:** 2026-12-23 · **Question:** the suite has no dropout and no termination,
so a runner keeps running at pace to 43 degC. Is a core-temperature termination
threshold defensible, and what would it do to the calibration?

## 1. The answer

**The literature does not support a core-temperature threshold at which a
self-paced runner stops.** It supports two other things, and the suite handles one
of them already:

1. Under *fixed-intensity* laboratory exercise there is a reproducible exhaustion
   temperature near 40 degC. That finding is solid and it is also the wrong model
   for a road race.
2. Under *self-paced* exercise people regulate their pace, and they do it from the
   rate of heat storage early in the bout rather than from an absolute core
   threshold. Runners who pass 40 degC in the field do not slow down.
3. What actually removes people from a race is withdrawal, and withdrawal tracks
   the *environment*, not a measured core temperature.

So the honest change is not a termination threshold. It is a withdrawal model
driven by conditions, plus an audit of the pacing loop the suite already has.

## 2. The laboratory result, and why it does not transfer

Under uncompensable heat at a fixed workload, exhaustion occurs at a reproducible
core temperature regardless of where the runner started or how fast they heated.
[Gonzalez-Alonso 1999](https://doi.org/10.1152/jappl.1999.86.3.1032) (not read in
full) had seven trained cyclists ride at 60 % VO2max at 40 degC to volitional
exhaustion from three different starting temperatures, and all fatigued at an
oesophageal temperature of 40.1 to 40.2 degC, muscle 40.7 to 40.9, skin 37.0 to
37.2, heart rate 196 to 198 and cardiac output 19.9 to 20.8 L/min. Time to
exhaustion fell from 63 to 28 min as starting temperature rose. This is the result
the "critical core temperature" idea rests on, and within its own conditions it is
reproducible and well replicated.

Those conditions are the point. The subject cannot slow down, skin temperature is
37 degC, the core-to-skin gradient is small and cardiovascular strain is maximal.
A road race shares none of that.

## 3. The field refutation

[Ely 2009](https://doi.org/10.1152/japplphysiol.00577.2009) (not read in full) is
the direct test. Seventeen competitive runners ran 8 km track time trials in cool
(WBGT about 13 degC) and warm (about 27 degC) conditions with continuous rectal and
chest skin temperature. Twelve exceeded 40.0 degC with 600 m or more still to run.
**Running velocity above 40 degC (279 +/- 28 m/min) was indistinguishable from
velocity below it (282 +/- 27 m/min, P = 0.82)**, and the runners who finished above
40 degC did not slow over the last 600 m relative to those who finished below it
(P = 0.16). Chest skin stayed between 30 and 34 degC while heart rate exceeded 95 %
of predicted maximum.

**The reconciling variable is the skin, and this matters directly for the gate-floor
work of 2026-12-22.** The laboratory exhaustion studies ran at skin 37 degC with a
core-to-skin gradient under 3 degC; Ely's runners held a gradient of roughly
8.5 degC. The same distinction that makes 40 degC tolerable in the field is the one
the suite's skin-blood-flow gate was mishandling at the cool end. A cold skin with a
hot core is not a person about to collapse -- it is the ordinary condition of a
runner on a cool day.

This is also consistent with the race observations already in these notes:
[Byrne 2006](https://doi.org/10.1249/01.mss.0000218134.74238.6a) (not read in full)
had all runners finish a half marathon asymptomatic with 11 % above 41 degC and a
peak of 41.7, and the highest asymptomatic value on record, 41.6 to 41.9 degC
sustained for 44 min, is from Maron's marathon measurements as reported by
[Lee 2010](https://doi.org/10.1007/s00421-010-1405-y) (not read in full).

## 4. What self-paced runners actually do

They slow, and they decide early.
[Tucker 2006](https://doi.org/10.1113/jphysiol.2005.101733) (not read in full) had
eight cyclists ride at a fixed rating of perceived exertion at 15, 25 and 35 degC.
Power output declined linearly in all three, and faster in the heat (2.35 +/- 0.73
against 1.63 +/- 0.70 and 1.61 +/- 0.80 W/min). The rate of heat storage differed
between conditions **only during the first four minutes**; after that it did not.
The regulation is anticipatory: an early afferent signal about heat storage sets the
work rate for the rest of the bout, so that the core never approaches a catastrophic
value.

That is a pacing law, not a termination law, and it is the behaviour the suite's
cardiovascular ceiling is standing in for.

## 5. Withdrawal tracks the environment, not the core

Nobody measures a runner's core temperature and then stops. What is measurable at
the field scale is the share who do not finish, and it moves with the weather.
[Vihma 2010](https://doi.org/10.1007/s00484-009-0280-x) (not read in full) analysed
the Stockholm Marathon from 1980 to 2008 and found the percentage of non-finishers
significantly affected by air temperature and specific humidity, with r = 0.72 for
the multiple regression. [El Helou 2012](https://doi.org/10.1371/journal.pone.0037407),
read in full from the author's copy, gives the quantitative curve over 1.8 million
performances: withdrawals = -0.59t + 0.02t^2 + 5.75 (r^2 = 0.36), a minimum of 1.40 %
at 14.75 degC rising to 4.65 % at 2 degC and 3.50 % at 25 degC.

**That is the shape a withdrawal model should have**, and the suite has nothing like
it. It is also U-shaped, so a withdrawal model would remove runners at both ends,
not only in the heat.

## 6. What censoring the peak would do to the calibration

Termination cannot be measured without building it, but censoring the stored peak
core temperature bounds the effect from below -- it caps what enters the collapse
score without removing the heat the runner accumulated or taking them out of the
field.

| cap | ehs | change | in the odds | event mismatch |
|---|---|---|---|---|
| none (shipped) | -8.720346 | | | Falmouth -7 %, Boston +28 % |
| 42.0 degC | -8.667642 | +0.053 | +5 % | Falmouth -8 %, Boston **+32 %** |
| 41.0 degC | -8.419190 | +0.301 | +35 % | Falmouth -12 %, Boston **+58 %** |
| 40.5 degC | -8.190577 | +0.530 | +70 % | Falmouth -16 %, Boston **+86 %** |

Capping at 42 costs 5 % in the odds, which is small. But note the last column:
**every cap makes the agreement between the two events worse, and the lower the cap
the worse it gets.** Boston's mismatch goes from +28 % to +86 %.

That is the uncomfortable finding. The suite's agreement between Falmouth and Boston
is partly carried by the very temperatures that lie outside the model's validity. It
is the same pattern as the Veltmeijer agreement that turned out to rest on the
clothing artefact, and the mixed-weather Falmouth arm that turned out to flatter the
event difference: three times in two days, a number that looked like agreement was
resting on something that should not have been there.

## 7. What follows

- **A core-temperature termination threshold is not supported** and should not be
  added. The field evidence is directly against a 40 degC limit, and the asymptomatic
  record reaches 41.9.
- **Audit the pacing loop first.** Tucker's result says the regulation is anticipatory
  and acts through pace. The suite has a cardiovascular ceiling that absorbed about
  nine tenths of a pace perturbation when measured on 2026-12-22, yet still delivers
  runners at 43 degC. Those two facts do not sit together and one of them is wrong.
- **Then add withdrawal, driven by the environment**, with El Helou's curve as the
  shape and its U as a feature. This removes runners from the field, which is what
  reality does, instead of clamping a number.
- **Expect the event mismatch to grow, not shrink.** Anything that removes the
  extreme tail will widen Boston's +28 %. That is information about the population
  difference between a qualifying marathon and an open 7-mile race, which the suite
  does not represent, and it should not be hidden by leaving non-physiological
  runners in the fit.

Coverage: the five papers this rests on are marked; none had a legitimately
reachable full text, so their methods and numbers here come from their structured
abstracts and records, retrieved through PubMed and Crossref, and an exact figure
should be checked against the paper before it is reused. El Helou 2012 was read in
full from the copy the author supplied.

> **Correction, 2026-12-24.** Where this document says the pacing loop absorbs about
> nine tenths of a pace perturbation, that is withdrawn. A controlled re-test with
> the loop switched off gives +0.193 degC against +0.192 with it on: the loop
> absorbs about 1 %. See the correction at the end of
> `onderzoek_warmtebronnen_koude_2026-12-22.md`.
