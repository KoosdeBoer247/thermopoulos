# The warm side: monotone, and outside its own validity from about 28 degC

**Date:** 2026-12-24 · **Prompted by:** the author pointing out that everything
measured on 12-22 and 12-23 was the cold arm, while the suite exists to warn about a
warming climate.

## 1. The good news first: no inversion

15 km road race, own pace, clothing from the table, wind 4 m/s, N = 200, seed 42,
gate floor on. The warm side is **monotone in both axes**. Nothing resembling the
clothing inversion of the cool end appears here.

| T_air | WBGT | clo | median peak core | validated | uncertain | no physiology | EHS % | time |
|---|---|---|---|---|---|---|---|---|
| 15 | 15.26 | 0.30 | 39.170 | 94.5 % | 5.5 % | 0.0 % | 1.00 | 90.0 |
| 20 | 19.42 | 0.20 | 39.250 | 97.5 % | 2.5 % | 0.0 % | 1.00 | 90.0 |
| 25 | 23.60 | 0.20 | 39.716 | 79.0 % | 20.5 % | 0.5 % | 4.00 | 91.0 |
| 30 | 27.82 | 0.20 | 40.833 | **36.0 %** | 51.0 % | 13.0 % | 23.50 | 91.0 |
| 35 | 32.07 | 0.20 | 42.340 | 2.0 % | 34.0 % | **64.0 %** | 50.50 | 93.5 |
| 40 | 36.36 | 0.20 | 43.880 | 0.0 % | 1.0 % | **99.0 %** | 81.50 | 98.0 |
| 45 | 40.71 | 0.20 | 45.313 | 0.0 % | 0.5 % | **99.5 %** | 97.00 | 122.0 |

Humidity axis at 30 degC, same setup:

| RH | WBGT | median peak core | validated | uncertain | no physiology | EHS % |
|---|---|---|---|---|---|---|
| 30 % | 25.05 | 39.966 | 70.5 % | 28.5 % | 1.0 % | 9.00 |
| 50 % | 27.82 | 40.833 | 36.0 % | 51.0 % | 13.0 % | 23.50 |
| 70 % | 30.21 | 41.817 | 7.5 % | 50.0 % | 42.5 % | 38.00 |
| 90 % | 32.32 | 42.821 | 1.0 % | 16.0 % | 83.0 % | 55.50 |

## 2. The suite leaves its validated band at about 28 degC

The share of the field inside the band where JOS-3 is validated for exercise falls
from 79 % at 25 degC to 36 % at 30 degC. The crossing of half the field is near
**28 degC of air temperature**, or a WBGT near 26.

Above that the numbers keep being produced and keep looking precise. At 40 degC the
median runner peaks at **43.9 degC** and at 45 degC air at **45.3 degC**. Those are
not survivable core temperatures; they are what an integrator returns when nothing
stops it.

**This is the central problem for the suite's stated purpose.** The conditions it
exists to warn about are, with almost no exception, conditions in which its own
validity bands say it is extrapolating. A warning about a 2050 heatwave is a
warning computed entirely outside the range where the thermal model has been
checked against people.

## 3. Nobody stops, and now it shows at the warm end too

Median race time goes 90.0, 90.0, 91.0, 91.0, 93.5, 98.0, 122.0 minutes across
15 to 45 degC. At 45 degC air, with a median peak core of 45.3 degC, the field is
36 % slower than on a cool day and still finishing.

This is the same absence found at the cool end on 12-23 and 12-24 -- no dropout, no
withdrawal, no collapse, and a pacing loop whose total authority over a race is
about half a MET -- but its consequence is far larger here. At the cool end the
missing physiology cost about 0.2 degC. Here it is the difference between a model
that says "most of this field is in medical trouble" and one that says "the median
runner reaches 45 degC and finishes".

## 4. What is sound

- **Monotonicity in both axes.** No sign-inversion anywhere in the warm range.
- **The humidity response is in the right direction and the right order**: at 30 degC,
  going from 30 % to 90 % RH moves WBGT 25.05 to 32.32 and the median peak core
  39.97 to 42.82.
- **The clothing table stops changing at 20 degC** (clo 0.20 from there up), so none
  of the warm-side behaviour depends on the cool-side table that is still unresolved.
- **The gate floor shipped for the cold end does not touch the warm arm**, which was
  argued structurally on 12-23 (above set-point skin the gate already exceeds 1, so
  `max(gate, floor)` cannot bite) and is checked here empirically at 35 degC: with the floor at 1.0 K and with it at 0, the cell is
  bit-identical -- median peak core 42.340, bands 2.0 / 34.0 / 64.0 %, EHS 50.50 % both ways.

## 5. What this means for how the suite should be used

The suite's comparative use -- is this event worse than that one, does this course
change help, how does 2050 compare with today -- rests on monotonicity, and
monotonicity holds. Its absolute use at the warm end does not rest on anything that
has been validated.

The validity bands added on 12-23 are the right instrument and they are telling the
truth. What is missing is that nothing yet forces a reader to see them: a Klimatos
or PYROX output can report a number from a condition where 99 % of the simulated
field is past the critical thermal maximum, and nothing in that output says so.

## 6. PYROX: the group differentiation disappears at the extreme end

PYROX is honest about its own status in its data model -- `evidence_status` is
`"extrapolated"` for sixteen of its nineteen groups, "physiologically ordered but not
independently validated". What follows is not about that, but about what the model
does under escalating load.

Ten heatwave days after five normal days, peak cumulative strain (`*` = at the
paper-specified ceiling `critical_strain`):

| group | 0.3 | 0.5 | 0.7 | 0.9 | 1.2 | 1.8 | 2.5 | 4.0 |
|---|---|---|---|---|---|---|---|---|
| adults_18_45 | 0.10 | 0.10 | 0.10 | 0.10 | 0.10 | 0.10 | 0.10 | 2.00* |
| elderly_65_85 | 0.10 | 0.10 | 0.10 | 0.10 | 0.13 | 2.00* | 2.00* | 2.00* |
| chronic_comorbidities | 0.10 | 0.10 | 0.10 | 0.10 | 1.82* | 1.82* | 1.82* | 1.82* |
| very_elderly_85plus | 0.10 | 0.10 | 0.17 | 2.00* | 2.00* | 2.00* | 2.00* | 2.00* |

Maximum risk score over the run:

| group | 0.3 | 0.9 | 1.8 | 2.5 | 4.0 |
|---|---|---|---|---|---|
| adults_18_45 | 0.226 | 0.677 | 1.354 | 1.925 | 6.400 |
| elderly_65_85 | 0.258 | 0.774 | 2.880 | 4.000 | 6.400 |
| chronic_comorbidities | 0.267 | 0.802 | 2.782 | 3.864 | 6.182 |
| very_elderly_85plus | 0.277 | 1.440 | 2.880 | 4.000 | 6.400 |

**The risk score does respond to load, monotonically, for every group** -- an earlier
reading of mine that said otherwise was an extraction error, reading day one of the
trajectory instead of its maximum. Strain saturates at the ceiling but
`final_risk = load x (1 - acclim) x (1 + amplification x strain)` keeps rising
through the load term.

**But the differentiation between groups does not survive the extreme end.** The
ratio of the most vulnerable group's risk to the healthy adults' is 1.23 at load 0.3,
rises to 2.13 around 0.9 to 1.8, and falls to **1.00 at load 4.0**, where every group
reaches 6.4. Put the other way: going from load 0.9 to 4.0 multiplies the healthy
adults' risk by 9.46 and the very elderly's by **4.44**, because the vulnerable group
was already pinned at the ceiling while the healthy one still had room.

Under enough warming, PYROX therefore says the vulnerable are affected relatively
*less* than the healthy. That is an artefact of a bounded strain accumulator meeting
an unbounded load term, and it is in the region a warming-climate tool is pointed at.

The transition is also narrow for the group that drives the output:
`very_elderly_85plus` goes 0.10, 0.17, 0.67, 1.18, 1.71, 2.00 across loads 0.70 to
0.90 in steps of 0.05 -- from almost nothing to the ceiling within 0.2 of load, with
five of the six groups tested showing no response at all below 1.0.

## 7. Where this leaves the warm side

Sound: monotonicity in air temperature and humidity; the order of the humidity
response; the clothing table's irrelevance above 20 degC; the gate floor's inertness
on the warm arm; PYROX's risk score rising with load and its honesty about its own
evidence status.

Not sound, in rough order of how much it costs the stated purpose:

1. **UTCI is silently NaN in humid heat and Klimatos drops those hours** (README
   issue 30). In a humid coastal profile the reported `UTCI_max` trend is flat at
   +0.03 degC per degree of warming while an uncensored reference rises +0.94.
2. **HESTIA leaves its validated band at about 28 degC air**, and every warming
   scenario of interest sits above that, with medians of 43.9 and 45.3 degC at 40 and
   45 degC air.
3. **No dropout, no withdrawal, no collapse**, which at the warm end is the
   difference between a field in medical trouble and a field that finishes.
4. **PYROX's group differentiation collapses at extreme load**, reversing the
   relative ordering of harm.

None of these is a reason to stop using the suite comparatively. All four are reasons
not to quote an absolute warm-side number without the band beside it.
