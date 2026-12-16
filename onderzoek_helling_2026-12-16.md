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

## 6. What this does not establish

Removing W_T2 and recalibrating against Falmouth would make Falmouth fit by
construction. What the test shows is that the current W_T2 is incompatible with
the only incidence series the suite has ever been tested against; it does not by
itself prove that zero is the right value. The Boston and Dam tot Damloop
anchors have to be rechecked under any new weight, and the clinical weighting of
temperature against circulation still needs the Radboudumc data. DeMartini's 2.6
is also a ratio of case counts rather than rates, which is close to the rate
ratio only because the field size is roughly stable.
