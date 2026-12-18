# Course length and the rate of EHS and EHE

**Date:** 2026-12-18 · **Question:** is there a correlation between course length
and the number of EHS and EHE cases, and does the suite reproduce it?

## 1. Result in one paragraph

The published literature reports that the rate of exertional heat stroke rises as
race distance falls, and attributes it to intensity: over a short course a runner
holds a higher fraction of VO2max and so produces metabolic heat faster. Across
eight published events the relation is real but not statistically significant
(r = -0.66 on log-log, p = 0.08, n = 8), and in the three events whose papers
report a mean WBGT it cannot be separated from the weather at all: WBGT correlates
+0.99 with the rate while distance correlates -0.83 with WBGT. The short races that
have been studied are also the hot ones. The suite, run at one fixed weather with
one population across four course lengths, produces no short-race penalty
whatsoever: its rate rises slightly *with* distance (exponent +0.23 against the
literature's -0.87). The sign of that gap matches the sign of the suite's known
event offset, Falmouth 28 % low and Boston 22 % high, which makes a missing
short-race penalty the first mechanistic candidate for that offset.

## The published evidence

### 2. What the literature says

The claim is stated most directly for the Falmouth Road Race, an 11.26-km event in
mid-August. Over 18 years of medical records, with incidence computed for the 12
years from 1997 that have finisher counts, the rate was 2.13 +/- 1.62 EHS per 1000
and 2.97 +/- 1.76 exertional heat illnesses per 1000, averaging 15.2 EHS cases a
year ([DeMartini 2014](https://doi.org/10.4085/1062-6050-49.3.26)). The authors put
it at ten times the rate of other races, contrasting the Twin Cities Marathon's one
to two EHS cases per 10,000 entrants with Falmouth's one to two per 1000, and
attribute the difference mainly to the shorter distance, which lets runners hold a
high intensity; they note explicitly that intensity itself was not measured, so its
role is inferred rather than shown. A review of the field states the same pattern
as a general rule and collects the ranges: half-marathons at 0.9 to 10.0 per
10,000, 10-km races at 10.0 to 21.0 per 10,000, with the explanation again running
through running speed and the rate of metabolic heat production
([Périard 2022](https://doi.org/10.1113/EP090686)).

The individual events behind those ranges are less tidy than the rule. Nineteen
10-km races with 90,265 finishers gave 94 EHS cases, 1.0 per 1000, and 1.6 per 1000
for hyperthermia of any degree, with only a modest and non-significant relationship
to WBGT (r² = 0.13, p = 0.13) ([Breslow 2019](https://doi.org/10.1249/MSS.0000000000002068)).
That is half the Falmouth rate at a slightly shorter distance, because the 10-km set
includes cool-weather events. In the other direction, the Vermont City Marathon
reported 26 EHS cases in 22,224 marathon starters, 12 per 10,000, more than three
times the Boston Marathon's 3.7 per 10,000, and its authors attribute that to a
higher mean WBGT (20 °C against 14 °C) rather than to anything about the course
([Brillhart 2025](https://doi.org/10.1097/JSM.0000000000001367)) (not read in full).
A marathon can therefore outrank the average 10-km field.

The cleanest comparison available, two distances run by the same organisation on the
same day, points the other way for total medical burden. Over four years of the Two
Oceans races, 39,511 starters at 21 km had 5.14 medical complications per 1000 and
26,354 starters at 56 km had 12.98 per 1000, so the longer race was worse
(p < 0.0001). Serious life-threatening complications did not differ between the
distances (0.51 against 0.65 per 1000, p = 0.46), and with only seven serious
heat-related cases across both races the heat-specific rates cannot be split by
distance at all ([Schwabe 2014](https://doi.org/10.1136/bjsports-2014-093470)).
Whatever distance does to heat illness specifically, it does not show up in that
design.

### 3. The correlation, computed

Eight published event series with an EHS or hyperthermia rate per 1000:

| Event | km | per 1000 | mean WBGT | Source |
|---|---|---|---|---|
| Falmouth 1997-2011 | 11.26 | 2.13 | not given | DeMartini 2014 |
| Falmouth 2012-2019 | 11.26 | 2.07 | 24.7 (suite hindcast) | Stearns 2024 |
| 19 ten-km races | 10.00 | 1.04 | varies by race | Breslow 2019 |
| Dam tot Damloop 2017-19 | 16.10 | 0.46 (hyperthermia) | not given | Sewry 2022 |
| Boston 2015-2019 | 42.20 | 0.37 | 14.0 | Breslow 2021 |
| Vermont City 2012-2023 | 42.20 | 1.17 | 20.0 | Brillhart 2025 |
| Twin Cities 1988-1999 | 42.20 | 0.15 | not given | Roberts 2000 |
| Flying Pig 2014-2016 | 42.20 | 0.56 | 18.1 °C air | Divine 2018 |

- log-log Pearson r = **-0.657** (p = 0.077, r² = 0.431)
- Spearman rho = **-0.587** (p = 0.126)
- slope: rate ~ distance^**-0.87**, so halving the distance multiplies the rate by 1.83
- by class: <= 12 km mean 1.75 (range 1.04-2.13, n = 3); 16 km 0.46 (n = 1);
  42 km mean 0.56 (range 0.15-1.17, n = 4)

The spread inside the marathon class, a factor 7.8 from Twin Cities to Vermont City,
is larger than the gap between the classes. In the three events whose papers give a
mean WBGT, WBGT explains the rate almost perfectly (r = +0.993 with log rate) while
distance and WBGT are themselves confounded (r = -0.829). With three points that
correlation is not evidence of much, but it is enough to show that the published
set cannot separate the two: the distance effect and the weather effect are the
same column of numbers.

## The suite against it

### 4. What the suite does

Four course lengths, one weather (a flat 26 °C, 70 % RH, light cloud, 11 km/h wind,
10:00 start, WBGT 24.2-24.9, close to the Falmouth mean of 24.7), one population
(N = 2000, seed 42, profile 2, clo 0.20, own pace):

| km | peak T med | peak T p99 | CO reserve min med | % VO2max | duration | EHS/1000 | EHE/1000 | share at the floor |
|---|---|---|---|---|---|---|---|---|
| 11.26 | 39.54 | 41.36 | 0.77 | 0.803 | 66 min | 1.151 | 2.125 | 4.55 % |
| 16.10 | 39.53 | 41.75 | 0.94 | 0.778 | 96 min | 1.330 | 2.453 | 8.55 % |
| 21.10 | 39.51 | 41.77 | 0.99 | 0.764 | 128 min | 1.359 | 2.505 | 12.15 % |
| 42.20 | 39.43 | 41.67 | 1.01 | 0.736 | 267 min | 1.589 | 2.915 | 14.50 % |

The pace model does what it should: fractional intensity falls from 0.803 at 11.26 km
to 0.736 at the marathon, so the mechanism the literature invokes is present in the
inputs. It does not survive into the outputs. Median peak core temperature is flat
to within 0.11 °C across a factor 3.7 in distance, because the higher intensity of
the short race is almost exactly cancelled by its shorter exposure. The one quantity
that does move in the published direction is circulatory: the minimum cardiac-output
reserve falls from 1.01 L/min at the marathon to 0.77 at 11.26 km. But the share of
the field that actually reaches the reserve floor moves the other way, 4.55 % to
14.50 % as distance rises, because reaching the floor takes time. Since the raw EHS
criterion is conjunctive, temperature **and** reserve at the same timestep, the time
term wins.

The net result is a rate that rises with distance, exponent **+0.23**, against the
literature's -0.87. Short over long comes out at 0.72 in the suite where Falmouth
over Boston is 5.6 in the observations.

### 5. What this means for the event offset

The suite's standing problem after the event calibration of 2026-12-17 is that one
intercept leaves Falmouth 28 % low and Boston 22 % high. A missing short-race
penalty would produce exactly that pattern and in exactly that order: too few cases
at the short hot race, too many at the long cool one. This is the first mechanistic
candidate for an offset that has so far only been described.

Three cautions before treating it as the explanation.

First, the published distance relation may not be a distance relation. The
confounding in section 3 is severe enough that the cross-event comparison cannot
carry the claim on its own, and the one within-organisation design points the other
way for total burden.

Second, the suite's marathon figure is probably too high for a reason that has
nothing to do with this question. The pace model scales with Riegel's exponent 1.06,
which `hestia_model.py` already flags as running about ten minutes fast at marathon
distance for roughly half of recreational runners
([Vickers 2016](https://doi.org/10.1186/s13102-016-0052-y)) (not read in full). Too
fast a marathon pace inflates the marathon rate, so part of the +0.23 is an artefact
of that scaling rather than a statement about distance.

Third, one weather condition is one weather condition. The exponent was measured at
WBGT 24.2-24.9 and could differ in cooler or hotter air.

### 6. Next step, if this is pursued

The test that would settle the second caution is cheap: rerun the four distances
with a marathon-specific pace exponent and see how much of the +0.23 survives. The
test that would settle the first needs what the suite has always needed, a third
independent event, preferably one that is short and cool or long and hot, which
would break the confounding that no amount of simulation can break.

## Sources

Read in full: DeMartini 2014, Breslow 2019, Schwabe 2014, Périard 2022.
Abstract only, and marked at the citation: Brillhart 2025, Vickers 2016.
Earlier in the suite's citation list and unchanged here: Breslow 2021, Sewry 2022,
Stearns 2024, Roberts 2000, Divine 2018.
