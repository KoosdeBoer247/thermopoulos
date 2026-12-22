# Veltmeijer's cool race as a direct check, and whether wet-bulb beats WBGT

**Date:** 2026-12-22 · **Prompted by:** the author pointing to the Veltmeijer study for
what it says about initial conditions, and then asking whether wet-bulb temperature is
the better index here.

## 1. The check that corrects yesterday's conclusion

Veltmeijer et al. studied the Seven Hills Run, a 15-km road race in Nijmegen, with WBGT
measured every 30 minutes and stable at 11 degC, a dry-bulb temperature of 10.5 degC and
87 % relative humidity, in 227 runners who swallowed a calibrated telemetric pill at
least five hours beforehand (doi 10.1016/j.jsams.2014.04.007, read in full from the
author manuscript in the Liverpool John Moores repository). That is within half a degree
of the 10 degC operating point where `onderzoek_gradient_2026-12-21.md` found the
suite's spurious maximum, which makes it a direct observational check on exactly the
condition in question.

The suite at those conditions, 15 km, own pace, clo 0.30 from the as-worn table, N = 400,
seed 42:

| | observed, 227 runners | suite, cold-skin limit OFF | limit ON at 2.0 K |
|---|---|---|---|
| core at the finish | 39.2 +/- 0.7 (mean) | 39.08 (median), sd 0.34 | 38.68, sd 0.44 |
| share reaching 40.0 degC | **15 %** | **2.8 %** | 2.8 % |
| race time | 76 to 78 min | 89 min | 88 min |

**This corrects what I told the author last night.** Yesterday I reported the suite as
running about 0.65 degC too warm in the cool range, and took the cold-skin limit's
flattening of the core-versus-temperature curve as evidence for it. The one direct
observation at that condition says the opposite about the level: with the limit OFF the
median finish core is 39.08 against an observed mean of 39.2, and with the limit ON it is
0.5 degC too cold. The reversal in the SHAPE of the curve stands as measured and remains
unexplained; the inference I drew from it about the LEVEL does not. I had no measurement
of the level and should not have reported one.

**The failure that is real is the spread.** The simulated distribution is far too
narrow: sd 0.34 against 0.70 observed, and 2.8 % reaching 40 degC against 15 %. That is
a factor five on the tail, and the tail is where cases come from. A suite whose median
is right and whose tail is five times too thin will under-predict every endpoint while
looking well calibrated on the average runner.

## 2. The initial condition, which is what the author remembered

The strongest predictor Veltmeijer found is not the resting core temperature but the
rise in core during the warm-up. Baseline core did not differ between the hyperthermic
and non-hyperthermic groups (37.6 +/- 0.4 against 37.4 +/- 0.4, p = 0.26) while the core
at the gun did (38.0 +/- 0.5 against 37.5 +/- 0.3, p < 0.001), and the warm-up rise was
0.5 +/- 0.5 against 0.1 +/- 0.4 degC (p < 0.01). Split at a rise of 0.4 degC,
hyperthermia occurred in 33.3 % of those above it against 9 % of those at or below, an
odds ratio of 5.1 (95 % CI 2.2 to 11.7). In the regression it carried the largest
standardised coefficient (beta 0.35, p < 0.001), ahead of BMI (0.21), fluid intake before
the race (-0.18) and age (-0.16), on a model explaining 16.7 % of the variance.

The suite starts every runner from a neutral resting state. In Veltmeijer's terms that
is the 9 % stratum, not the 15 % whole-field figure, and the suite's 2.8 % should be
compared with 9 %. So the missing warm-up accounts for most of the gap between 2.8 % and
15 %, and a residual remains against 9 %.

That is a concrete and cheap improvement, and it is a population parameter rather than a
physiological change: give the field a distribution of pre-race core offsets with
roughly the observed split, and the tail widens for a reason that is measured rather than
fitted. It also bears on the transient measured on 2026-12-21, where the modelled skin
undershoots by 1.6 degC in the first quarter of an hour: a runner who has warmed up
starts with a warmer skin and undershoots less, so the warm-up distribution and the
transient are the same question seen twice.

## 3. Is wet-bulb temperature the better index here?

No, and the evidence is direct. Havenith et al. compared ambient temperature, UTCI,
WBGT, mPET, the heat index, apparent temperature and wet-bulb temperature against 982
exposures across 15 to 50 degC, 20 to 80 % humidity, 0 to 800 W/m2 of solar radiation and
two clothing levels (doi 10.1152/japplphysiol.00613.2023) (not read in full). The
indices that omit wind and radiation -- air temperature, the heat index, apparent
temperature and wet-bulb -- did not predict consistently, and air temperature, vapour
pressure and wet-bulb were the worst strain predictors of all. UTCI came first and WBGT
second, with the caveat that WBGT behaved wrongly in windy hot-dry conditions, where it
predicted lower strain from wind while the data and the physiological indices showed
wind raising strain.

A second reason is specific to this project's weather. In cool humid air the wet bulb
sits close to the dry bulb and therefore carries almost nothing beyond it. At
Veltmeijer's conditions the Stull approximation gives a wet bulb of 9.11 degC against
10.5 degC air, a difference of 1.39 K; in a drier Dutch autumn at the same temperature it
is 4.03 K, and in a dry desert 15.70 K. The wet bulb's range over a realistic humidity
band also narrows as it gets colder: 3.40 K over 55 to 95 % humidity at 6 degC against
6.42 K at 32 degC. Exactly where the Dutch calendar sits, wet-bulb discriminates least.

**But the question matters less for this suite than it would for anyone else**, and that
is worth saying plainly. The suite does not use any index as a predictor. It takes air
temperature, humidity, wind, radiation and mean radiant temperature into JOS-3 and
computes the physiology. WBGT appears only as a label in reports and as the axis of the
validation regressions. So swapping WBGT for wet-bulb would change nothing the suite
computes, and swapping it for UTCI or mPET would amount to replacing one physiological
model with another, which is what the suite already is.

Where the choice does bite is the validation axis, and there the literature is
uncomfortable. In 80 World Athletics races with 4938 athletes, mean radiant temperature
showed the strongest univariable association with exertional heat stroke (R2 = 0.11,
p < 0.001) while WBGT was weaker (R2 = 0.04, p = 0.018), and the best model still erred
by 0.5 +/- 0.7 cases per race (doi 10.1136/bjsports-2025-110822) (not read in full; this
paper is already in the suite's citation list). The suite's slope validation at Falmouth
regresses against WBGT. If WBGT is the noisier axis and radiant temperature the stronger
one, that validation is being run against the weaker signal, and repeating it against
mean radiant temperature costs nothing but a rerun of an existing regression.

## Sources

Read in full: Veltmeijer 2015 (author manuscript). Abstract only, and marked at the
citation: Havenith 2024, Bandiera 2026. Index values computed here with the Stull 2011
wet-bulb approximation.

---

## 4. Addendum, same day: the warm-up implemented, measured, and found inert

Section 2 above proposed a distribution of pre-race core offsets as "a concrete
and cheap improvement". It is now built (`WARMUP_CORE_RISE`, `warmup_rise()`,
`apply_warmup()`, and a `warmup_rise_c` field on the participant record) and
measured. **It changes nothing, and the claim in section 2 is withdrawn.**

### What was built

The offset lifts the deep nodes and leaves the core set points alone, so the
runner starts above set point with a positive core error signal. That
distinction is the whole point: `_shift_rest_core()`, which the suite already
had, moves the nodes and the set points together and therefore models a
different resting core rather than a warm-up.

The distribution is solved against the only two quantities the paper constrains
-- a whole-field mean rise of 0.2 degC and a share above 0.4 degC of 0.247 (itself
derived from 15 = 33.3p + 9(1 - p)) -- and no single-mode family fits them: a
gamma with mean 0.2 reaches at most 0.157 above 0.4 degC. The data demand a
bimodal form, which is itself informative, since warming up is close to a
behavioural yes or no. The solution puts 26.2 % of the field at a rise of
0.76 +/- 0.23 degC and the rest at essentially zero.

### The measurement

Same conditions as section 1, N = 400, seed 42, both arms identical apart from
the flag. Of 400 runners, 97 drew a rise above 0.4 degC, averaging 0.76 degC:

| | without warm-up | with |
|---|---|---|
| finish core, the 97 who warmed up | 39.136 | 39.132 (**-0.004**) |
| peak core, same 97 | 39.330 | 39.331 (**+0.000**) |
| share of those 97 reaching 40 degC | 3.1 % | 3.1 % |
| whole field, sd of finish core | 0.320 | 0.320 |
| whole field, share reaching 40 degC | 3.00 % | 3.00 % |

Within the group that warmed up, the correlation between the size of the rise
and the change in peak core is r = -0.02. The largest change anywhere in the
field is +0.065 degC.

### Why, and why that is probably correct

Traced at 10-minute resolution, a 0.760 degC head start is down to 0.456 by the
first step, 0.199 by the second and 0.003 by the fourth: halved inside about
20 minutes and gone within 30 to 40 minutes of a 93-minute race. The core error
signal the head start creates is exactly what dissipates it, since
`sig_sweat = 371.2 * err_cr + ...` and `sig_dilat = 100.5 * err_cr + ...`, so
0.76 degC of error buys 282 extra units of sweat drive and 76 of dilation drive
until it is spent. The decay matches the core time constant of roughly 17
minutes measured on 2026-12-21.

The code comment at JOS3_REST_CORE_SHIFT had recorded this for the resting-core
case since 2026-10-23: shifting only the initial state does not hold, because
the regulator steers back. It was read before this run and the run was made
anyway, which was the right order -- but the outcome is the one that comment
predicts.

More importantly, this is what the suite SHOULD do. The plateau measurement of
2026-12-18 found the core settling at the same level across 16 degC of air
temperature at a given %VO2max, which is the Nielsen and Saltin result. A system
whose plateau is set by relative workload cannot also carry a starting offset to
the finish. The two findings are the same property seen twice.

### What follows

Veltmeijer's warm-up effect is therefore probably **not** a stored-heat effect.
The rise is a marker for something else -- most plausibly the individual
fraction of VO2max at race pace, or heat-production capacity, both of which the
suite already models explicitly as population variables. Their own data is
consistent with this: race speed and finish time did not differ between the
hyperthermic runners and the rest, so the marker is not simply "raced harder".

And the tail gap of section 1 stands unexplained. This morning's reading, that
the missing warm-up accounts for most of the distance between 2.8 % and 15 %
reaching 40 degC, is wrong: in the suite's own physiology it accounts for none of
it. The gap has to come from somewhere else, and the first candidate is that the
simulated field varies too little in whatever drives heat production and
dissipation -- which is a question about the population, not the thermal model.

No refit is needed, since no shipped figure moved. The flag stays in the code,
off, as a tested and rejected mechanism with its measurement recorded, in the
same way as COLD_SKIN_LIMIT_K.

### One caveat on the conditions

The synthetic November weather gives a computed WBGT of 10.1 against the paper's
measured 11, because the radiation assumed here is a little low. At this end of
the range 0.9 K of WBGT does not carry the conclusion, but the comparison in
section 1 is against a condition slightly cooler than the one observed.
