# Deep dive: where the steep WBGT response comes from

Extends `diagnose_helling_2026-12-16.md`. Method: the eight Falmouth years were
re-run at 2000 runners each, keeping every runner's peak core temperature,
minimum cardiac reserve, fluid loss and the degree-minute doses. The physiology
is then held fixed and only the risk function is varied. For each candidate the
intercept is recalibrated so that the eight-year mean equals the observed 2.07
per 1000, and the cool/warm ratio and the linear fit against WBGT are measured
against the observed 2.6 and r2 = 0.904.

## 1. Where the current weights come from

`hestia_model.py` and TECHNICAL_REFERENCE 4.4 both say it plainly: W_T1 = 1.0,
W_T2 = 4.0, W_C = 0.8 and W_D = 0.5 are **the author's expert judgement, not
fitted to data and without a confidence interval**. Only the intercept is
calibrated. The technical reference also already names the consequence: "how
the risk changes with weather, pace or fitness (the shape of the dose-response)
has not been tested against incidence data."

That is worth stating clearly: this test did not uncover a hidden flaw. It is
the first measurement of the risk the documentation had already identified as
the main one, and it confirms it with a number.

## 2. What the literature says about temperature alone

| Finding | Source |
|---|---|
| In a 15-km road race at WBGT 11 C, 227 recreational runners finished at 39.2 +/- 0.7 C and **15% were at or above 40 C**, with no heat illness; hyperthermic runners had race times no different from the rest | Veltmeijer et al. 2015, J Sci Med Sport (doi:10.1016/j.jsams.2014.04.007) |
| In 62 runners of the same race core rose to 39.4 +/- 0.8 C, and **short-lasting exposure to 41.2 C produced no clinical signs of severe coagulation**; the authors hypothesise that prolonged exposure, or an individual threshold, must be exceeded first | Veltmeijer et al. 2017, J Sci Med Sport (doi:10.1016/j.jsams.2016.01.007) |
| Marathon finishers with cumulative hyperthermia showed stable GFAP and UCH-L1, i.e. no substantial neuronal insult | Stacey et al. 2023, J Sci Med Sport (doi:10.1016/j.jsams.2023.09.011) |
| Cyclists in 40 C reached volitional exhaustion at an identical core temperature (40.1-40.2 C) **and** an identical cardiovascular limit (HR 196-198, cardiac output 19.9-20.8 L/min), whatever the starting temperature or rate of heat storage | Gonzalez-Alonso et al. 1999, J Appl Physiol (doi:10.1152/jappl.1999.86.3.1032) |

Two things follow. A core temperature above 40.5 C is common in healthy
finishers and is a poor discriminator on its own, so a steep extra penalty above
that line is not supported. And temperature and circulatory limits are reached
together rather than independently, so adding them as separate contributions
double-counts one event.

(All four read as abstracts only, not in full.)

## 3. Which risk function reproduces the observation

Observed: mean 2.07 per 1000, cool/warm ratio 2.6, linear r2 against WBGT 0.904.

| form | cool | warm | ratio | r2 |
|---|---|---|---|---|
| current, W_T2 = 4.0 | 0.05 | 4.09 | **77.2** | 0.706 |
| W_T2 = 2.0 | 0.32 | 3.82 | 12.0 | 0.748 |
| W_T2 = 1.0 | 0.69 | 3.45 | 5.0 | 0.782 |
| W_T2 = 0.5 | 0.93 | 3.21 | 3.4 | 0.799 |
| **W_T2 = 0.0** | **1.17** | **2.97** | **2.5** | **0.812** |
| all weights x 0.35 | 1.11 | 3.03 | 2.7 | 0.786 |
| product: temp x cardiac reserve | 0.64 | 3.50 | 5.5 | 0.781 |
| temp scaled by exhaustion (0-1) | 0.73 | 3.41 | 4.6 | 0.782 |
| dose, degree-min above 40.5 C | 1.44 | 2.71 | 1.9 | 0.753 |
| dose above 40.5 C x exhaustion | 1.54 | 2.60 | 1.7 | 0.751 |

Solving for the weight that reproduces 2.6 exactly gives **W_T2 = 0.04**, that
is, the second temperature term has to go. Scaling all four weights instead
needs a factor of 0.34.

**The cause is one term.** Removing the 4.0 weight above 40.5 C, and nothing
else, takes the ratio from 77 to 2.5 and gives the best straight-line fit
against WBGT of any candidate. The remaining spread, 0.74 to 4.91 per 1000
across the eight years, is a credible range where 0.01 to 10.50 was not.

## 4. Correcting yesterday's diagnosis

Yesterday's note said the main problem was the score being additive where the
criterion is conjunctive. That is only partly right. Making the score
conjunctive without touching W_T2 (the product and exhaustion-scaled forms)
gives ratios of 5.5 and 4.6: better than 77, still about twice too steep. The
magnitude of W_T2 matters more than the additive form. The conjunction argument
stands on the physiology, but it is not what fixes the slope.

## 5. Side finding: the TCF dose never fires here

The experimental thermoregulatory-control-failure dose is non-zero for 0.0 to
0.5% of runners and is exactly zero in four of the eight years. It carries no
information at this event.

## 6. The decisive test: one function for two events

Falmouth and Boston are 4.6x apart in observed rate (2.07 against 0.45 per
1000), 3.7x apart in distance and about 10 C apart in WBGT. Boston 2015-2019
was run as well (1000 runners a year, start 10:00, Hopkinton weather from the
same archive); the race days came out at WBGT 5.5 to 15.1, well below the
18-22 C the Boston intercept was originally calibrated at, and fluid loss at the
95th percentile was 3.0-4.3%, so there the W_D term does contribute, as it
cannot at Falmouth.

With two free parameters, the intercept and W_T2, and the two observed means as
the only constraints:

| W_T2 | intercept for Falmouth = 2.07 | intercept for Boston = 0.45 | gap |
|---|---|---|---|
| 4.0 (current) | -12.91 | -8.34 | **4.57** |
| 2.0 | -10.02 | -8.31 | 1.71 |
| 1.0 | -8.95 | -8.30 | 0.64 |
| 0.5 | -8.55 | -8.30 | 0.25 |
| 0.0 | -8.25 | -8.30 | -0.05 |

At the current weight the two events demand intercepts 4.57 log-odds apart, a
factor of 97. **At W_T2 = 0.10 a single intercept of -8.299 fits both**: 2.07
per 1000 at Falmouth and 0.450 against the observed 0.45 at Boston.

The strongest part is what was not fitted. The cool/warm ratio played no part in
finding W_T2 and the intercept, and it comes out at **2.69 against the observed
2.6**, with a linear fit against WBGT of r2 = 0.810 against the observed 0.904.
Three independent observations - two levels and one slope - are satisfied by one
two-parameter function, where the current form needs a different intercept for
each event.

Per-year Falmouth rates then run 0.70 to 5.09 per 1000, and Boston 0.34 to 0.68.

**A third event, with a caveat.** For the Dam tot Damloop run (14:00 scenario,
1000 runners) the hospital-admission endpoint needs an intercept of -11.36 at
W_T2 = 4.0 and -8.25 at W_T2 = 0.1. The spread of required intercepts across
all three events therefore collapses from about 4.6 log-odds to about 0.05. But
hospital admission is a different endpoint from heat stroke, observed at 1.43
against 0.45 per 1000, so the two cannot legitimately share an intercept: the
near-coincidence means the modelled score distribution at DtD offsets the
difference, and this scenario is not the 11:30 conditions the endpoint was
calibrated on. It needs a proper per-endpoint recalibration before anything is
read into it.

## 7. What this does not establish

Removing W_T2 and recalibrating against Falmouth would make Falmouth fit by
construction. What the test shows is that the current W_T2 is incompatible with
the only incidence series the suite has ever been tested against; it does not by
itself prove that zero is the right value. The Boston and Dam tot Damloop
anchors have to be rechecked under any new weight, and the clinical weighting of
temperature against circulation still needs the Radboudumc data. DeMartini's 2.6
is also a ratio of case counts rather than rates, which is close to the rate
ratio only because the field size is roughly stable.

## 8. Addendum: were these runs made with the ERA5 coastal correction?

No, and the question deserved a direct answer, because Falmouth sits on the open
coast of Cape Cod -- the exact situation the correction exists for. All eight
Falmouth years in sections 1 to 6 were run with uncorrected ERA5: the
neighbour-cell fetches the correction needs ran into Open-Meteo's daily request
limit. Boston did reach the correction and had 0 to 1 hours corrected, the site
being classified inland.

### What the correction does at Falmouth

Rerun on 16 December with the same seed and n = 2000, the correction came
through for three of the eight years before the daily limit closed again:

| Year | Correction at race hours | WBGT uncorrected -> corrected | Modelled rate per 1000 |
| --- | --- | --- | --- |
| 2014 | +0.45 degC | 22.04 -> 22.27 | 0.395 -> 0.413 (x1.05) |
| 2017 | +0.54 degC | 25.60 -> 25.86 | 0.748 -> 0.766 (x1.02) |
| 2019 | +0.64 degC | 26.97 -> 27.27 | 1.217 -> 1.308 (x1.07) |

So the correction raises race-hour temperature by about half a degree and the
modelled rate by 2 to 7 per cent. 2012, 2013, 2015, 2016 and 2018 could not be
corrected; 2015 is the hottest year and the largest single contributor, so the
eight-year figure here is incomplete and the full rerun needs a fresh daily
quota.

### Effect on the calibrated intercepts: none

The three intercepts are not fitted on ERA5 data at Falmouth or anywhere else.
They are fitted on reference-conditions blocks in intercept_estimation.py:

- `ehs` uses the `boston` block, which is a set of scalar conditions (dry bulb
  rising 18 -> 22 degC) with no ERA5 data in it at all.
- `hospitalisation` and `first_aid` use the `dtd` block, which replays the real
  hourly weather of Dam tot Damloop 2024 from
  DtD2024_Amsterdam_hindcast.xlsx. That file carries the correction columns and
  reports 0 of 48 hours corrected: Amsterdam is classified inland, as Boston is.

The coastal correction therefore changes none of the three calibrated
intercepts, and the W_T2 = 0.1 result stands as it is. What it does touch is the
Falmouth validation, where the modelled rates are a few per cent higher than
section 3 reports.

### A separate gap this rerun made visible

Under the shipped `ehs` intercept of -9.397447 the eight Falmouth years average
0.693 per 1000 against 2.07 observed, a factor of three low. The two-event fit
of section 5 wanted -8.299. That gap is not caused by the coastal correction. It
is the reference-scenario question already on the open list: the `boston` block
assumes four hours at 18-22 degC, while the actual 2015-2019 race days ran at a
WBGT of 5.5 to 15.1. The intercept that the real race days imply and the
intercept the reference block produces are not the same number.

## 9. Addendum, 17 December: the two-event test and the clothing assumption

Every Boston run behind section 5 used `clo = 0.2`, shorts and a T-shirt, at air
temperatures of 5.7 to 16.5 degC. Issue 19 shows the suite never adapts clothing
to the event. The editions were rerun at `clo = 0.5`, everything else identical
(n = 1000, seed 42, 10:00 start, same cached weather), to see how much the result
moves.

| Year | Air temp | Core P50, clo 0.2 | clo 0.5 | Difference | Ceiling /1000, 0.2 | 0.5 |
| --- | --- | --- | --- | --- | --- | --- |
| 2015 | 11.6 | 39.11 | 41.13 | +2.02 | 44.0 | 384.0 |
| 2016 | 14.9 | 38.89 | 39.87 | +0.99 | 23.0 | 214.0 |
| 2017 | 16.5 | 39.10 | 39.34 | +0.23 | 9.0 | 128.0 |
| 2018 | 6.2 | 39.72 | 38.95 | **-0.77** | 2.0 | 53.0 |
| 2019 | 13.5 | 38.89 | 39.45 | +0.56 | 17.0 | 159.0 |

Above about 10 degC more clothing raises the core, as insulation should. In the
coldest edition it lowers it, because warmer skin relieves the vasoconstriction
of issue 19. The crossover sits near 8 to 10 degC.

### The effect on the intercept

| Clothing assumption | Boston intercept | Difference from Falmouth |
| --- | --- | --- |
| 0.2 everywhere (as used in section 5) | -8.299 | 0.000, factor 1.0 |
| 0.5 everywhere | -11.011 | +2.712, factor 15.1 |
| 0.2 except 2018 at 0.5 | -8.580 | +0.281, factor 1.3 |

The third row is the defensible one: marathon racers at 11 to 16 degC do run in a
singlet, so 0.2 clo is right for 2015 to 2017 and 2019, and only the 2018
edition at 2 to 4 degC with rain and a head wind warranted more.

**W_T2 = 0.1 survives this check.** At the Falmouth intercept, realistic Boston
gives 0.595 per 1000 against 0.45 observed, 32 % high. At the Boston intercept,
Falmouth gives 1.566 against 2.07, 24 % low. That is a factor of 1.3 between the
two, where the error section 5 was built to detect was a factor of 97.

### But the exact agreement was partly luck

Section 5 reported that both events demand -8.299 to three decimals and treated
that as strong independent confirmation. With a defensible change of one input
the agreement becomes a factor of 1.3, and with a uniform 0.5 clo it becomes a
factor of 15. The conclusion stands; the strength claimed for it does not. A test
whose outcome moves by a factor of 15 with a clothing value is weaker evidence
than three matching decimals suggest.

### One further observation

In 2018 at clo 0.5 the ceiling rate rises from 2.0 to 53.0 per 1000 while the
core temperature falls from 39.72 to 38.95 degC. More clothing warms the skin,
which raises the skin blood flow demand, which consumes cardiac reserve, while
the better core-to-skin conductance lowers the core. The thermal and
cardiovascular channels move in opposite directions. Any endpoint that combines
them is sensitive to clothing in a way that neither channel is on its own.
