<p align="center"><img src="branding/thermopoulos.png" alt="Thermopoulos" width="170"></p>

# Thermopoulos: HESTIA · PYROX · Klimatos

**Release 2026.11.24** · research software · MIT licence

A heat-risk modelling suite for mass-participation events, outdoor work and
heatwaves. It starts from the human body, not from a weather index alone.

| Component | Scale | What it does |
|---|---|---|
| **HESTIA** | individual and event population (runners, or walkers of a Four Days Marches type event), and outdoor workers over a working day | JOS-3 thermophysiology (pythermalcomfort) plus a cardiovascular module: core temperature, sweat and fluid loss, heart rate, cardiac-output reserve (CO_reserve), exertional heat-illness endpoints, a personal runner analysis and a field-validation chain |
| **PYROX** | population groups | control-theoretic heat-strain dynamics for 19 population groups during heatwaves ([preprint](https://doi.org/10.21203/rs.3.rs-8626369/v1)) |
| **Klimatos** | climate | trends in WBGT, UTCI and related indices over sliding 30-year windows, with HESTIA risk evolution for recurring events |
| **Thermopoulos Data Engine** | weather | fetches forecast and archive weather (Open-Meteo) and computes solar position, globe temperature, MRT, wet-bulb, WBGT and UTCI into one Excel format that HESTIA and PYROX read |

The suite is developed independently and non-commercially by **Koos de Boer**,
a retired servo/maintenance engineer. Thermoregulation is treated as a control
loop: core temperature is the process variable and the cardiac-output reserve
is the actuator margin. See *Authorship and the role of AI assistance* below.

> **Status: research software. Not validated for operational heat warnings
> or safety decisions.** Every risk endpoint is *calibrated* on one reference
> event; none is independently validated. Read *Validation status* and
> *Known issues* before using any output in a decision about people's safety.
> Day-of-event decisions belong to the official WBGT protocol and medical staff.

---

## Validation status

| Output | Status | Basis |
|---|---|---|
| Core temperature (HESTIA, JOS-3) | **compared with field data, partly fitted on it** | Thermo Clinics: pilot (1 runner), Soestduinen 11 Oct 2026, Emmen 17 Oct 2026 (CORE sensor). After Emmen two physiologically based corrections were made: the rest core of 37.0 °C (a literature norm, no free parameter) and the fitness/heat scaling of the age effect (literature-based, anchors chosen after the Emmen analysis). Emmen is therefore not an independent test. |
| Heart rate, fluid loss (HESTIA) | compared with field data | same clinics; heart rate depends strongly on knowing the runner's own fitness |
| CO_reserve (cardiovascular reserve) | model (Lloyd et al. 2022), not measured | above zero within the published model's range; below zero an extrapolation |
| Collapse / EHS probability | **calibrated, provisional** | Boston Marathon (Breslow et al. 2021), target 4.5 per 10,000 (author's choice between the pooled 3.7 and a warm-edition estimate) |
| Hospital admission, first aid | **calibrated, provisional** | Dam tot Damloop 2024, data provided by GHOR Noord-Holland Noord and Le Champion (first-aid count is an estimate) |
| Collapse on standing after the finish (EAC) | **calibrated, provisional** | 1.5 per 1000 (Naidoo et al. 2022) on the Dam tot Damloop 2024 reference; no number above WBGT 28 |
| PYROX | shape-validated | Paris 2003 mortality curve (reconstructed weather); UK 2022 qualitative |
| Klimatos trends | descriptive statistics | ERA5 reanalysis via Open-Meteo |

In the collapse score only the intercept is calibrated; the weights that
decide how the risk rises with core temperature, cardiac reserve and
dehydration are the author's expert judgement and have not been tested
against incidence data, so the dependence of the risk on weather is untested.
Absolute risk numbers are uncertain and have shifted by tens of percent between
model versions; reports show them rounded with a calibration band. Relative
comparisons (day against day, start time against start time) are more robust.

### Field comparison: Thermo Clinic Emmen, 17 October 2026

Eleven recreational runners aged 49–67, about 45 minutes at 13–14.5 °C
(WBGT 12–13), Garmin watch and CORE sensor, weighed before and after. Model:
this release, reconstruction with the measured pace and the Data Engine
hindcast.

**Earlier version first.** The suite as it stood on 2026-10-21, before any
change based on these data (the clinic was on 17 October; the model had last
changed on 19–20 October), computed the peak core temperature **1.21 °C too
high** on average (10 runners). This was not a prospective prediction: it was
made after the clinic, but before the model was adjusted to it. The analysis
then made two corrections (`TECHNICAL_REFERENCE.md` §4.1.2–4.1.3; author's
decision), which lowered the median peak error from +1.02 to +0.40 °C (median of the nine runners
evaluated in that analysis of 22–23 October; the table below uses all ten):

1. **Rest core 37.0 °C** (+1.02 → +0.80 °C). JOS-3 computes its rest set
   points as the passive steady state of a nude resting person; for the
   clinic runners that gave 37.2–37.7 °C. 37.0 °C is a literature norm
   (rectal 36.7–37.5 °C, Sund-Levander et al. 2002); no value was tuned on
   Emmen.
2. **Age effect scaled by fitness and heat acclimatisation** (+0.80 →
   +0.40 °C). The principle is from the literature (Kenney; Roberts et al.
   1977), but the anchors (full effect below 80 % of the age norm for
   VO2max, none above 100 %; heat factor 0.5) were chosen after the Emmen
   analysis had shown that a weaker effect fitted better.

Emmen is therefore not an independent test of the current version; the
clinic variant (B3) itself was chosen earlier, on the pilot and Soestduinen.
Model minus measurement with the current release, group level:

| Quantity | n | Mean | 95 % prediction interval |
|---|---|---|---|
| Peak core temperature | 10 | +0.34 °C | −0.3 to +0.9 °C |
| Core temperature, mean during the run | 10 | +0.20 °C | −0.3 to +0.7 °C |
| Heart rate (fitness estimated from the run) | 10 | +0.5 /min | −5 to +6 /min |
| Fluid loss | 11 | +0.09 %-point | −0.8 to +1.0 %-point |
| Chest skin temperature against the CORE skin reading | 10 | −0.9 °C | −4.5 to +2.6 °C |

**Read these numbers with two caveats** (details: `CORE_SENSOR.md`):

- **The reference is itself an estimate.** CORE computes core temperature
  from skin heat flux and heart rate. In studies with running or exercise in
  the heat it reads 0.1–0.5 °C *lower* than an ingestible pill, more so at
  higher core temperature (e.g. Jolicoeur Desroches et al. 2023; Goods et
  al. 2023); in laboratory cycling against a rectal probe it is close to zero
  or slightly high (Verdel et al. 2021; Daanen et al. 2023). If CORE read
  0.3–0.5 °C low in Emmen, the model's peak core is close to the truth at
  group level rather than half a degree high.
- **The model may run warm on cool days.** JOS-3 can let the skin cool too
  much when running in cool weather, which suppresses skin blood flow and
  sweating and raises the core (Known issue 9). In Emmen the model chest skin
  was on average 0.9 °C colder than the CORE skin reading, with a wide spread
  between runners; the skin temperature was not used to tune anything.

Per runner, the model peak follows running speed (heat production per kg,
r = 0.62), as modern thermophysiology predicts (Jay et al. 2011; Cramer &
Jay 2014); the CORE peak follows heart-rate reserve (r = 0.68), which CORE
uses as an input. One cool day, ten runners: the next test must use new
runners, a reference pill for part of them, and preferably a warm day.

---

## Known issues

| # | Issue | Effect |
|---|---|---|
| 1 | **Each risk endpoint rests on one reference event.** | Absolute rates are provisional; use relative comparisons. |
| 2 | **Heart-rate recovery: exploratory, set on one runner.** The event engine gives the cardiovascular module a first-order lagged load (tau 3 min); after a run the measured heart rate stays higher for longer, so post-finish CO_reserve recovers too fast. Since 2026-12-12 the FIT/clinic reconstruction uses a recovery for the heart rate only: while moving a symmetric lag of 1.5 min; after a stop 30 % falls with 10 min and 70 % with 120 min (`TECHNICAL_REFERENCE.md` §4.6.5.1). Estimated on one runner at a slow stage pace; the fast time constant is poorly determined. | Model heart rate in pauses depends on a single-person setting and may be too high after an abrupt stop from a high pace; CO_reserve is not affected. To be checked with more FIT files (`toets_hartslag_herstel.py`). |
| 3 | **No terrain or surface factor.** MET is derived from speed as on a flat road. | Soft sand (Soestduinen clinic) costs ~1.2× more energy; heart rate and fitness were underestimated there. |
| 4 | **Age effect fitted on ten trained runners.** JOS-3's ≥ 60 y heat-loss decrement is phased in from 40 to 75 y and scaled down for runners fitter than average and for heat acclimatisation. For unfit older people the effect may still be too small (Larose 2013; Bongers et al. 2014). | Uncertain for groups unlike the Emmen runners. |
| 5 | **Weather archive.** The ERA5 archive lags about 5 days; those hours are filled from the forecast model's recent analyses and get no ERA5 correction. Open-Meteo `shortwave_radiation` is the mean of the *preceding* hour but is stored at the hour stamp (~30 min lag). Since 2026-12-07 all weather is requested in GMT and converted to local time (before, a hindcast requested in another season than the event could be one hour off). For ERA5 near water see issue 14. | The last 5 days of a hindcast come from another model; sun about half an hour late. |
| 6 | **Too few very hot runners on cool days.** Model share above 40 °C is **9.3 % (28 of 300, Poisson ±1.8 pp)** at WBGT ≈ 11 once the operating point is right (clo 0.3316 as the table returns it, and wind near Veltmeijer's reported 3.4–5.4 m/s rather than the 6.77 m/s the test scripts used); it was 3.0 % at the wrong operating point since the gate floor shipped on 2026-12-23; one 15-km race measured 15 % (Veltmeijer 2015). The level gap, mean against mean, is 0.438 °C, not the 0.58 reported before 2026-12-23 (that compared a median with a mean on a distribution of skew 1.78). Correcting the level and adding the spread the suite is known to be missing (0.399 ⊕ 0.138 = 0.421, inside the 0.42–0.46 stable band) gives about 10.3 %, roughly 1.6 σ from the observation. | Absolute numbers on cool days are too low, but by a level deficit of about 0.44 °C rather than a separate tail failure. A hindcast of Dam tot Damloop 2017–19 is pending; so is whether KLEDING_PER_TEMPERATUUR holds static or resultant insulation, which decides the operating point. |
| 7 | **PYROX validation is shape-based**; one published parameter was rescaled (`TECHNICAL_REFERENCE.md` §3.3). | Population results are indicative. |
| 8 | **Not modelled:** hypothermia on cold, wet days; gut-barrier and hyponatraemia risks of NSAIDs. | – |
| 9 | **Core too warm when running in cool weather (JOS-3 cold skin).** JOS-3 (validated at rest only) lets the skin cool far below its set point at running intensity, which suppresses skin blood flow and sweating. Below WBGT ≈ 18 (race intensity; ≈ 20 for slow running) the peak core is several tenths too high, 0.6–1.3 °C below WBGT 12. A cold-skin limit exists as a setting (`jos3_leeftijd.COLD_SKIN_LIMIT_K`, off by default) and as clinic variant B4. | Cool-day individual results too warm; warm-event risk results and the calibration are unaffected. | **[2026-12-21, tested: this is NOT the cause of the Boston over-prediction (`onderzoek_koudelimiet_2026-12-21.md`).]** The Boston arm was rebuilt in full with `HESTIA_COLD_SKIN_LIMIT_K=2.0` and refitted. The limit works as documented and only where the skin is genuinely cold: -0.57 degC on the median peak core at WBGT 6.45 and -0.77 at 5.88, and nothing at all from 16.88 upward, so the three editions that carry the calibration are bit-identical. Those two cold editions produce almost no cases either way, so lowering a core that was never going to cross 40.5 degC changes no outcome: Boston goes from +56 % to +55 % and the intercept moves 0.002 log-odds. Control: Falmouth 2015 and 2018 under the limit came back identical to the shipped arm, so the threshold sits between 6 and 17 degC WBGT and the warm arm is unaffected. This eliminates issue 9 as the explanation of issue 24's split, and dismisses nothing else: a core 0.6-1.3 degC too high in cool weather still matters for cool-weather events, which is most of the Dutch calendar, and for the cooler decades of every Klimatos projection. The default stays off. **[2026-12-21, quantified: the signature is a reversal, not a gradient (`onderzoek_gradient_2026-12-21.md`).]** `t_skin_mean` is now recorded in the trace, so the core-to-skin gradient is measurable at last. It runs 4.2 to 6.8 K across 2-22 degC air and never leaves the range a running person plausibly shows, so the model does not constrict absurdly hard. What IS wrong is the shape: without the limit the modelled core goes 39.02 / 39.15 / **39.20** / 38.94 / 38.90 / 38.94 at 2 / 6 / 10 / 14 / 18 / 22 degC air -- hottest at 10 degC and cooler at both ends, which is backwards. With the limit at 2.0 K it becomes 38.74 / 38.54 / 38.55 / 38.72 / 38.76 / 38.94, rising monotonically from 6 degC up, and the spurious maximum disappears. Worst point: 10 degC air, WBGT 9.6, where the median core is 0.65 degC too high and the median peak 0.74 -- the middle of the Dutch autumn and winter calendar. This does not establish that 2.0 K is the right correction; it is a diagnostic value and its agreement is evidence that the cold-skin term causes the reversal. The structural alternative, which needs no fitted constant, is to gate the cold-skin suppression on the core error: with the core above set point, cold skin should not be suppressing heat loss at all. **[2026-12-22, the LEVEL claim above is withdrawn; the SHAPE finding stands (`onderzoek_veltmeijer_index_2026-12-22.md`).]** Veltmeijer et al. measured 227 runners with telemetric pills over a 15 km race at WBGT 11, air 10.5 degC, 87 % RH ([doi](https://doi.org/10.1016/j.jsams.2014.04.007)), which is within half a degree of the operating point above. Observed finish core 39.2 +/- 0.7 with 15 % reaching 40 degC. The suite at those conditions gives a median finish core of 39.08 with the limit OFF and 38.68 with it ON, so the level is right WITHOUT the limit and 0.5 degC too cold with it -- the opposite of the 0.65 degC too high reported here on 2026-12-21, which was inferred from the curve's shape and not measured. What IS wrong is the spread: sd 0.34 against 0.70 observed and 2.8 % reaching 40 degC against 15 %, a factor five on the tail. Much of that is a missing initial condition rather than a physiological error: the warm-up core rise was Veltmeijer's strongest predictor (beta 0.35; 33.3 % hyperthermia above a 0.4 degC rise against 9 % at or below, OR 5.1), and the suite starts every runner from rest, i.e. in the 9 % stratum. A distribution of pre-race core offsets was therefore built and measured the same day -- and it is INERT: 97 runners given a mean 0.76 degC head start finish 0.004 degC lower and peak 0.000 degC apart, r = -0.02 between the size of the rise and its effect, because the head start decays with the core time constant and is gone within 30 to 40 minutes of a 93-minute race. That is the behaviour the 2026-12-18 plateau measurement requires, so it is probably correct and the warm-up rise is a marker rather than stored heat. The tail gap therefore stands UNEXPLAINED, and the first candidate is too little individual variation in the simulated field, which is a population question rather than a thermal one. The flag (`WARMUP_CORE_RISE`) stays off as a tested and rejected mechanism.
| 10 | **The field reference (CORE sensor) is itself an estimate.** Expected to read 0.2–0.5 °C low during outdoor running, with ±0.5 °C scatter per reading (`CORE_SENSOR.md`). | Model-minus-CORE differences contain the sensor's error; a pill reference is needed to separate them. **[2026-12-22] The inversion has NOT been observed in the field, so it is a defect to remove rather than an effect to reproduce** (`onderzoek_koudeomkering_dag_2026-12-22.md`). EHS in cold air is documented -- Roberts reports a collapse at a race starting at 6 degC with a three-hour temperature of 9.5 degC and a rectal temperature of 40.7 degC ([doi](https://doi.org/10.1249/01.mss.0000227302.80783.0f), not read in full) -- but that runner had a viral syndrome the week before and was paced over the last 16 km. The U-shape in medical encounters is real, with the optimum at 4.4 to 15 degC WBGT, but its cold arm is hypothermia and cold-plus-wet rather than heat illness ([doi](https://doi.org/10.2165/00007256-200737040-00033), not read in full). The real cool-weather mechanism is metabolic: EHS runners run faster at a given starting WBGT ([doi](https://doi.org/10.3389/fspor.2019.00042), not read in full). And where the direction has been measured, across nineteen 10-km races, the WBGT-EHS association is small, positive and not significant ([doi](https://doi.org/10.1249/MSS.0000000000002068), read in full) -- weak, but not negative. **Causal reading:** the suite's cool-weather strain runs through an over-strong clothing path and a sign-inverted vasoconstriction path, while the documented path -- anticipatory pace -- is absent: `sample_recreational_pace_min_per_km` takes no weather argument, so the suite has reactive pacing and no anticipatory pacing. Clothing feeds BOTH the cold signal and the dry-heat-loss path, and those two effects oppose; the 2026-12-22 rebuild measures which wins, since Boston 2018 went from clo 0.40 to 0.45 and 0.20 % to 1.00 % EHS, so direct insulation beats the skin signal at the cold end. **Order of repair:** the red and grey paths are substitutes for the symptom, and switching `COLD_SKIN_LIMIT_K` on gave 38.68 degC against 39.2 observed because nothing else then supplies cool-weather heat -- so the pace path goes in FIRST and the cold limit is retested after, not before. Two things to measure before building: the bound the existing reactive loop puts on an added pace offset, and a published calibration point for finish time against temperature. |
| 11 | **Radiation and wind simplified.** Globe temperature and (since 2026-12-07) the natural wet bulb of WBGT follow the Liljegren et al. (2008) energy balances with ground at air temperature, a clear-sky atmosphere for long-wave radiation, and no shade. The wind at 1.5 m follows Liljegren's power law for neutral stability only. | Hot ground (sand, asphalt) and shaded courses are not represented; long-wave load under cloud slightly low. |
| 12 | **Walkers' population: risk calibrated on running events.** The walkers' option draws age, BMI and VO2max from Four Days Marches data, but the collapse-risk intercepts come from the Boston Marathon and the Dam tot Damloop. Walking speed is the same for everyone (no individual walking pace). | Absolute risk numbers for walking events are more uncertain than for runs; the physiology itself (from the MET of the walk) is the same. |
| 13 | **Maximum skin wettedness not yet tested in humid heat.** The HUTAS limit (0.72 unacclimatised to 1.0 fully acclimatised) caps evaporation; in the humid reference events (Dam tot Damloop 2024, Boston 2017) it raises the population's peak core (share above 40.5 °C about 16 % and 6 %). The only field comparison (Emmen) was cool, where the limit does not bind. | Core results in warm, humid weather for non-acclimatised people rest on HUTAS values not yet checked against measurements; the risk calibration absorbs the shift at the two reference events. |
| 14 | **ERA5 near water and at night; correction only partly validated.** An ERA5-Land cell with sea or lake water has a damped diurnal cycle, and ERA5 is too warm at night inland. Against 26 KNMI stations (May–September 2018–2022, hot days) the hottest hour of the summer (TXx) was 3.5 °C too low at the 8 stations on the water and 1.2 °C too low elsewhere; nights after hot days 1.3–1.4 °C off. Since 2026-11-19 the Data Engine corrects every ERA5 archive dataset with the ERA5 land-sea correction (`era5_kustcorrectie.py`: land cells within 30 km, km of land against the wind, a night rule at the coast, an island term; in full on hot days, fading out linearly between a day maximum of the land reference of 24 and 20 °C since 2026-11-27, so there is no sudden jump); it replaces the provisional 3 °C coastal correction. In the strict test (station and neighbours within 50 km left out of the fit) TXx improved to −1.9 °C at the water (−0.6 °C elsewhere), hot afternoons from 2.0 to 1.35 °C mean absolute error, nights from 1.3 to 1.05 °C (inland 1.4 to 0.6 °C). Near the coast the night error moved between stations rather than disappearing (Stavoren +2.1 °C; Schiphol, inland according to the land-sea mask, −1.4 °C), and narrow islands keep large errors (Vlieland TXx −5.4 °C in the strict test). Fitted on Dutch stations; since 2026-12-07 outside the temperate zone the rule of the climate zone from the worldwide THALASSA test applies (no correction at night; tropics a shifted land reference within 10 km of the sea; cold coasts no correction and a warning; values provisional until the THALASSA 1.15 run). A preregistered test on German and Danish stations is planned, and NC State station data are expected in January 2027. Klimatos does not apply the full correction (it would need 10,000–30,000 Open-Meteo call units per site); since 2026-12-07 it calibrates it on 2018–2022 and transfers it to all years, by default shown as a scenario next to the uncorrected results (TECHNICAL_REFERENCE §2.4.2). | HESTIA and PYROX hindcasts at the coast are less favourable than before but may still be too cool at the hottest hour; outside the Netherlands the zone rules rest on the THALASSA test stations (mean error on the warmest day 1.2–1.6 °C; on cold coasts more than 5 °C, uncorrected). Klimatos absolute values next to water (HEAT-Lim hours, event windows) may be too favourable unless the transferred correction is used; its target is the land reference, not a station, and whether the coastal error keeps its form over 75 years is not yet checked; trends are less affected. Results of hindcasts made before 2026-11-19 change on rerun, inland too (nights after hot days typically 1–1.5 °C cooler). |
| 15 | **Fluid deficit acts on the core only through sweating and skin blood flow (since 2026-12-12).** A net deficit above 1 % raises the JOS-3 thresholds by 0.06 °C per % and lowers sweat sensitivity, with a warm skin only (literature values, not fitted; `TECHNICAL_REFERENCE.md` §4.1.4). In the model the core rises about 0.05–0.08 °C per % above 1 % in moderate warmth, less than the 0.12 °C per % of the laboratory studies, and hardly at all when the skin is already at maximum wettedness (humid heat), where the literature finds the effect largest. | Core of dehydrated runners in humid heat may be too low; to be checked with the Radboudumc pill data. |
| 16 | **Shape of the risk function tested on 13 editions of two events (since 2026-12-16).** `W_T2` (the weight above a core of 40.5 °C) was lowered from 4.0 to 0.1 after the first out-of-sample test. At 4.0 the modelled rate changed by a factor of 44.6 between the cool and the warm half of eight Falmouth years where the observation shows about 2.6, and Falmouth and Boston demanded intercepts 4.57 log-odds apart; at 0.10 one intercept covers both and the cool/warm ratio comes out at 2.69. **[2026-12-20, corrected after an external review.] That ratio is NOT unfitted, and this entry said so until today.** Section 3 of `onderzoek_helling_2026-12-16.md` solves for the weight that reproduces the observed ratio of 2.6 and gets W_T2 = 0.04; the 0.10 that shipped was then chosen from the level constraint, and the resulting 2.69 was re-presented as independent confirmation. It is the same degree of freedom counted twice. Section 9 of that same document already retracted the strength of the claim -- with a defensible change of one input the agreement becomes a factor 1.3, and at a uniform 0.5 clo a factor 15 -- but the retraction never reached this entry. The clo value is justified the same way (`hestia_model.py`, the absorptivity block: clo 0.20 'is not a guess' because it reproduces the Falmouth slope), so the intercept, W_T2 and clo are all fitted against the same eight Falmouth editions plus one pooled Boston figure, with issue 20 recording that clo and W_T2 trade off along a ridge. The conclusion that W_T2 had to come down stands; the independence claimed for its confirmation does not. The other three weights (W_T1, W_C, W_D) remain expert judgement, and the score stays additive where the raw criteria are conjunctive; making it conjunctive without touching W_T2 still left the slope about twice too steep. | The response to a change in conditions is now right to within about 5 % at Falmouth, but rests on 13 editions of two events (Falmouth 2012-2019, Boston 2015-2019, about 220,000 participants). The conditions across those editions vary widely -- WBGT 21.5 to 29.0 at Falmouth, a spread of 7.5 degC, with the observed rate moving a factor 4.4 for EHS and 6.8 for EHE -- and that spread is what makes the slope testable at all. What two events cannot settle is whether the systematic difference between them is a property of the events or of the model, and of the 13 editions only the eight at Falmouth carry a per-edition series; Boston contributes 62 % of the participants as a single pooled figure. The relative weight of temperature against circulation, and the other three weights, still need the Radboudumc clinical data. Results from before 2026-12-16 change on rerun, strongly in conditions far from the calibration point. |
| 17 | **Falmouth validation partly ran without the ERA5 coastal correction (since 2026-12-16).** The eight Falmouth years behind issue 16 were simulated on uncorrected ERA5: the neighbour-cell fetches that `era5_kustcorrectie.py` needs hit Open-Meteo's daily request limit. A rerun corrected three of the eight years, where the correction adds about +0.5 °C at race hours and raises the modelled rate by 2 to 7 % (`onderzoek_helling_2026-12-16.md` §8). | The calibrated intercepts are unaffected: `ehs` is fitted on a scalar reference block with no ERA5 data, and the Dam tot Damloop file behind `hospitalisation` and `first_aid` reports 0 of 48 hours corrected. The Falmouth validation figures themselves are a few per cent low, and 2015, the hottest year, is among those not yet corrected. |
| 18 | **The EHS intercept was calibrated on a reference day warmer than the editions its target was counted on (resolved 2026-12-17).** Resolved by changing the basis: `ehs` is now fitted on 13 real editions (Falmouth 2012-2019 and Boston 2015-2019, about 220,000 participants), weighted by participants (-9.099201 → -8.417054, `kalibratie_evenementen.py`). Falmouth now gives 1.496 per 1000 against 2.071 observed (-28 %) and Boston 0.452 against 0.370 (+22 %), where the reference block was a factor 2.73 and 1.62 low. `ehe` also became a calibrated endpoint for the first time, on the observed heat-exhaustion series (`kalibratie_evenementen_2026-12-17.md`). | `intercept_estimation.py` now carries a third reference basis, `'events'`, and calls `kalibratie_evenementen.fit_intercepts()` for `ehs` and `ehe`, so the script and the shipped numbers cannot diverge again. What remains: a systematic event difference (Falmouth low, Boston high). The observed EHE series is a medical-tent lower bound. `hospitalisation` and `first_aid` were not affected: their reference block replays real weather. |
| 19 | **Clothing is not adapted to the event temperature, and the default is summer clothing (found 2026-12-17).** `CLO_OPTIONS_ADULT` offers 0.1 to 1.0 clo but the interface defaults to "Shorts and T-shirt (summer)", 0.2 clo, with no adaptation to the event temperature and no warning for a cold event. At 0.2 clo in cold air the skin genuinely cools (chest skin 18.1 °C at 2 °C air), JOS-3 vasoconstricts correctly, and the core then rises: 39.35 °C at 2 °C against 38.91 °C at 14 °C. With clothing varied by temperature the effect largely disappears (38.25 °C at 2 °C with 0.8 clo) (`onderzoek_koude_2026-12-17.md` §7). | Every Boston run in this repository used 0.2 clo at 5.7–16.2 °C, which is defensible for a marathon at 10–16 °C but not for the 2018 edition at 2–4 °C with rain. The two-event test and the derivation of W_T2 are affected; see §8 of `onderzoek_helling_2026-12-16.md`. Falmouth, in August, is unaffected. |
| 20 | **Clothing, absorptivity and W_T2 sit on one curve (repaired in part 2026-12-17).** The clothing absorptivity was repaired: `tr` now receives a radiant temperature for clothing of 0.70 instead of the black globe’s 0.95, and all three intercepts were recalibrated with it (ehs -9.397447 → -9.099201). The interface now warns when the chosen clothing is far from what runners wear at that temperature. What remains: the observed WBGT slope is fitted equally well by clo 0.15 with W_T2 0.80 and by clo 0.20 with W_T2 0.00, so these are a ridge, not a point (`reparatie_uitgevoerd_2026-12-17.md`). | The point in use, clo 0.20 with W_T2 0.10, was chosen on r² (0.875 against 0.856) and on the physiology, not determined. The cold half of the as-worn table has no empirical support. A field count of what runners wear would turn the ridge into a point. |
| 21 | **The `hospitalisation` key no longer matches what the endpoint measures (relabelled 2026-12-17).** The 50 cases the GHOR supplied for Dam tot Damloop 2024 are ambulance transports, not hospital admissions. Called an admission the figure contradicted the published series for the same race (1.43 per 1000 admissions against 1.20 per 1000 serious or life-threatening encounters over 2017-2019, [Sewry 2022](https://doi.org/10.1177/19417381221083594)); as a transport rate there is no contradiction, so the calibration target is sound and only the name was wrong. The label was corrected in the model, both reports, the runner report and the calibration script. | The dict KEY stays `hospitalisation` because Klimatos uses it as `COLLAPSE_ENDPOINT`, both reports and the saved results carry it, and the golden reference records it. Renaming the key is a wide change with real breakage risk for a cosmetic gain; anyone reading the code should know the key is historical. `first_aid` remains an estimate rather than a count. |
| 22 | **The `first_aid` endpoint is fitted to the author's own estimate, not to a count (2026-12-18).** The 150 first-aid contacts in 35,000 at Dam tot Damloop 2024 is the author's own plausible figure; the label read "DtD 2024 estimate", which suggested the GHOR had estimated it. The intercept -6.812565 is fitted so the model reproduces that figure, so the output carries no information beyond the assumption, and the assumption is probably high: 4.29 per 1000 against the 2.75 per 1000 for ALL medical encounters at the same race over 2017-2019 ([Sewry 2022](https://doi.org/10.1177/19417381221083594)). | Relabelled EXPLORATORY and taken out of the event report's key figure, with a note under the table saying why; the endpoint, its intercept and the sensitivity table over 100-250 stay in the code. Resolved as soon as Le Champion or the GHOR supply the actual first-aid count, which is a countable thing: one question, not a study. |
| 23 | **No short-race penalty: the suite's distance response has the opposite sign to the published one (2026-12-18).** Run at one fixed weather (flat 26 degC, 70 % RH, WBGT 24.2-24.9, N=2000, clo 0.20) across 11.26, 16.1, 21.1 and 42.2 km, the modelled EHS rate RISES with distance (1.151 -> 1.589 per 1000, exponent +0.23) where the published cross-event comparison gives -0.87. Fractional intensity does fall with distance in the inputs (0.803 -> 0.736) and minimum cardiac-output reserve does fall at the short distance (1.01 -> 0.77 L/min), but median peak core temperature is flat to 0.11 degC and the share reaching the reserve floor rises with distance (4.55 % -> 14.50 %), so the conjunctive criterion is won by exposure time (`onderzoek_afstand_2026-12-18.md`). | **Why (2026-12-18, `onderzoek_causaliteit_2026-12-18.md`):** a 2 x 2 with intensity and exposure duration set independently, which no event can separate, gives a controlled direct effect of x1.65 to x1.94 for intensity and x1.66 to x1.95 for duration, superadditive (+0.166 log). The two channels are of equal strength and opposite sign along the distance axis, so the short-race cell (0.699 per 1000) and the marathon cell (0.704) differ by a factor 0.99 and the total effect cancels. The suite does not deny the intensity mechanism; it gives exposure duration the same weight. Falsifiable: if a real negative distance effect exists, either the intensity channel is too weak or the duration channel too strong. **[2026-12-18, corrected] The duration channel is circulatory, not thermal** (`onderzoek_plateau_2026-12-18.md`): at fixed intensity, 1.10 h to 4.45 h moves peak core temperature by only +0.12 to +0.13 degC but cardiac-output reserve by -0.87 to -0.91 L/min. The suite plateaus as Nielsen 1938 and Saltin & Hermansen 1966 require, at 39.20 degC in 10 degC air and 39.17 degC in 26 degC air at the same % VO2max, so the core-drift test named here earlier is answered and does not discriminate. The discriminating number is the gain, about 0.9 L/min of reserve per 1 pp of body-mass loss, which is steep enough to be the first thing to doubt, and the Radboudumc ask is stroke volume or cardiac output over time against measured fluid loss. A missing short-race penalty would produce exactly the standing event offset of issue 18 (Falmouth 28 % low, Boston 22 % high) and in that order, which makes it the first mechanistic candidate for it. Two caveats: the published relation is confounded with weather (in the three events with a reported WBGT, WBGT correlates +0.99 with the rate and -0.83 with distance), and the suite's marathon pace is known to run fast (Riegel 1.06; see the caveat at `PACE_REFERENCE_DIST_KM`), which inflates the marathon end. Next test: rerun with a marathon-specific pace exponent. |
| 24 | **RESOLVED 2026-12-21. Both calibration arms rebuilt with recorded provenance.** The author fetched the thirteen race days with `weercache_vullen.py` on his own connection and sent the cache; all thirteen verified here against the recorded configuration (48 hours each, coordinates and dates matching, coastal correction applied) before use. `kalibratie_armen.py` then rebuilt both arms: Falmouth 2012-2019 at WBGT 20.20-28.83 and Boston 2015-2019 at 6.45 / 18.70 / 16.88 / 5.88 / 17.55, which puts the two case-bearing Boston editions inside the 17-20 degC that [Breslow 2021](https://doi.org/10.1249/MSS.0000000000002652) reports and the two cold ones below it, where the old unreproducible arm had all five below 17. Clothing now comes from the as-worn table rather than hand-set per edition (0.20 throughout Falmouth, 0.20-0.40 across Boston), which removes a free parameter. | Refitted on the rebuilt arms with case weighting (issue 26): `ehs` -8.208898 -> **-8.637430** and `ehe` -7.801276 -> **-8.218657**, so every EHS figure falls by a factor 0.651 and every EHE figure by 0.659; `intercept_estimation.py` reproduces both independently. The per-event split was then **Falmouth -12 %, Boston +56 %** (**[2026-12-22]** now -10 % and +44 %, see issue 28) -- not the symmetric offset of issue 18 but a marathon over-predicted by half. That is a different problem from the short-race penalty of issue 23 and points at the Boston arm's own physiology: the cold-range core bias of issue 9 (all five editions sit at WBGT <= 18.7, with `COLD_SKIN_LIMIT_K` off by default), the unmodelled qualifying-field composition, or the marathon pace. Golden reference regenerated, 48 of 14,749 fields moved. One defect found while doing it: the CSV cache preserves the timezone, so `tz_localize` raised, and the synthetic cache entry used to verify the read path on 2026-12-20 was timezone-naive and so walked straight past it. |
| 25 | **RESOLVED 2026-12-19. `CV_CEILING_FORCED` did not switch through the population path (found 2026-12-18).** Setting `hestia_model.CV_CEILING_FORCED = False` and running through `hestia_populatie_ui` gives bit-identical results: 12 of 40 runners still receive a forced reduction either way, and a duration contrast run with the flag on and off came back identical to three decimals in every statistic. `test_cv_ceiling.py` demonstrably controls the same flag through `run_hestia.monte_carlo_adult(use_parallel=False)`, so the defect is path-specific, not a dead mechanism: the ceiling itself fires, and often (43.3 % of runners at 4.45 h and 24.2 % at 1.10 h at MET option 3, reductions up to 2.11 MET). | Consequence: anyone measuring the ceiling's contribution through the population UI gets a null result and may conclude it does not matter -- which is what happened here tonight. The tests pass because they exercise the other path. Diagnosed: `hestia_populatie_ui._pop_lid` set `hm.CV_CEILING_FORCED = True` on every call, to keep a shared worker process from carrying a stale value. The aim was right and the means pinned the value unconditionally. Fixed by carrying it in the task arguments, which is the convention `hestia_loper_ui.taak_argumenten` already used -- the two paths having diverged is how this arose, and they now match. Verified: 12 of 40 forced reductions with the flag on, 0 with it off. Regression test added in `test_cv_ceiling.py` (section 1b), including that a 4-element call still gets the suite default. **What it unblocked:** the open-loop duration gain is 0.70 L/min per pp against 0.71 closed-loop, i.e. the same, so the inference drawn in `onderzoek_plateau_2026-12-18.md` that the feedback damped the measured gain was wrong. The ceiling leaves the median runner untouched and acts only in the tail (5th percentile of reserve -0.59 to -0.02), removing 17.9 % of cases at 1.10 h and 19.6 % at 4.45 h. |
| 26 | **The event fit weights the two arms by participants, not by cases (2026-12-20, found by an external review).** `kalibratie_evenementen.py` lines 33-34 set `N_FALMOUTH = 10_500 * 8` and `N_BOSTON = 136_161`, and `kosten()` at lines 96-98 drives the participant-weighted sum of log residuals to zero. For a RATE the Poisson information goes with the case count, not the participant count: Falmouth contributes about 174 EHS cases spread over eight resolved editions, Boston 50 as one pooled figure. Participant weighting therefore gives Boston 1.62x Falmouth's weight where information says about 0.29x -- a factor 5.6 too much, and onto the arm that is both the less informative and the one that cannot be reproduced (issue 24). | Verified here against the code. The reviewer estimates that case-count weighting, holding the model's event gap at the roughly 0.53 log-odds it shows, moves the split from -28 %/+22 % to about -11 %/+51 %, i.e. Boston badly over-predicted rather than a symmetric offset -- which would change the reading of issue 18 and of the short-race-penalty hypothesis in issue 23. Not corrected yet: it moves every shipped number and belongs in the same commit as the arm rebuild. |
| 27 | **The model reports non-physiological core temperatures inside its own calibration range, and Klimatos cannot yet warn about them (2026-12-20, found by an external review and measured here).** At 16.1 km, own pace, N=300, with the clothing the as-worn table itself returns: 30 degC air / WBGT 27.9 / clo 0.20 gives a median peak core of 40.71 with 13.0 % of the field above 42 degC; 34 degC / WBGT 31.6 / clo 0.20 gives a median of 42.06 with 51.7 % above; at clo 0.30 the median is 43.31 and 91.0 % are above. Falmouth 2015 ran at WBGT 29.0, so this is inside the range the suite is calibrated on, not a projection-only concern. Above the critical thermal maximum JOS-3 carries no thermoregulatory failure, no collapse and no death, so it keeps integrating heat into a body that would have stopped, and the logistic turns those temperatures into a rate as if they were ordinary high values. `T_THERMAL_ONLY_CRITICAL` existed only as a reported statistic, and its own comment claimed the threshold was "not currently reached in any calibration scenario". | Partly handled. Values are NOT clamped, because clamping would hide the extrapolation while still reporting a rate. `buiten_geldig_bereik()` in `hestia_model.py` grades a run from the share above the threshold (warn from 1 %, unusable from 10 %), and the event report now carries a prominent warning above the key figure, saying in the unusable case not to use the figures for planning. **Not handled for Klimatos**, which is the larger exposure: its default endpoint `hospitalisation` is projected to 2100, but `generate_klimatos_report()` receives aggregated frames and has no access to the peak-core distribution, so surfacing the share per year needs a change in `Klimatos_ClimateShift.py` itself. | **[2026-12-23, ESCALATED by a second external review and quantified here.] The calibration is not merely adjacent to this problem; it rests on it.** In the rebuilt Falmouth arm, edition 2015 (air 26.03 degC, WBGT 29.45) has a median peak core of 41.250, P90 42.080, P99 42.778, max 43.129, with **89.8 % of its 500 simulated runners above 40.5 degC and 12.6 % above 42**. It is not alone: 2019 67.2 % above 40.5, 2017 40.4 %, 2016 27.4 %, and even the three coolest editions 14 to 17 %. Boston stays between 0.4 and 7.8 %. Counting EHS cases, **Falmouth 2015 alone supplies 114 of the 272 cases in both arms, 42 % of the entire EHS calibration**, and 11 % of all calibration cases are runners above 42 degC (18 % within 2015 itself). `kalibratie_evenementen.py` applies no validity criterion at all, so every one of those runners enters the fit. This is the same failure mode as the clothing step of 2026-12-22, where Boston 2019 carried 88 % of that arm's signal: one edition dominating. The intercepts shipped on 2026-12-23 (-8.720346, -8.358135) were therefore fitted on an arm whose largest contributor is mostly outside the model's own validity envelope, and the +17 % rise in the Falmouth arm's EHS that the rebuild produced came largely from pushing 2015 and 2019 further into that territory. Until the Falmouth 2015 chain has been audited end to end, the absolute EHS and EHE probabilities must not be presented as predictions. **[2026-12-23] Confidence bands added, as reporting only.** `thermische_band()` and `bandverdeling()` in `hestia_model.py` place a peak core temperature in one of three bands, on edges that are the two constants already defined there and so add no new parameter: up to **40.5 degC** within the range where JOS-3 is validated for exercise (about 0.5 degC accuracy); **40.5 to 42.0** severe strain above the clinical EHS threshold, where the model has no dropout, no withdrawal and no collapse, and above 41 degC JOS-3's sports validation also ends; **above 42.0** past the critical thermal maximum, where the model keeps integrating but has no physiology — a person there is a casualty under cooling, not a runner, so this is a statement about the model and not about what humans survive. Scored over both arms: Falmouth 2015 sits 10.2 / 77.2 / 12.6 %, 2019 32.8 / 63.4 / 3.8, 2017 59.6 / 39.8 / 0.6; every Boston edition is 92 % or more in the validated band. Nothing changes behaviour on a band, for the same reason `buiten_geldig_bereik()` changes nothing. **This is labelling, not a fix:** the out-of-band runners still enter the fit, and the missing physiology is dropout, not a threshold (`onderzoek_uitval_2026-12-23.md`).
| 28 | **RESOLVED 2026-12-22. One step in the as-worn clothing table carried most of the Boston calibration signal.** `KLEDING_PER_TEMPERATUUR` stepped from 0.30 to 0.20 clo at exactly 18.0 degC air. Boston 2019 averages 17.58 degC over its race window and landed 0.42 degC below that edge, so it was dressed in 0.30 while 2016 (18.8 degC) and 2017 (18.9 degC) got 0.20. Under the suite's own EHS criterion the five Boston editions then carried 0.40 / 0.20 / 0.00 / 0.20 / **6.00 %**, so 2019 alone supplied **88 % of the whole Boston arm's EHS signal** -- the arm the suite over-predicted by 56 %. A difference of 1.3 degC in air temperature between two editions of the same race crossed a step and produced a factor-five difference in outcome. The extreme sensitivity to clo was already recorded (0.2 clo moves the Falmouth 2015 endpoint by a factor 13, at `KLEDING_AFWIJKING_WAARSCHUWING`); what was not known is that two editions could land on opposite sides of a step. | `kleding_zacht()` smooths only the four boundaries, over a half-width of `KLEDING_OVERGANG_K` = 2.0 K with a C1 smoothstep, returning the table value unchanged away from a boundary; `KLEDING_GLAD` is **on by default since 2026-12-22**, and `HESTIA_KLEDING_TABEL=1` restores the stepped table. Boston rebuilt and refitted: `ehs` -8.637430 -> **-8.614766**, Falmouth -12 % -> **-10 %**, Boston +56 % -> **+44 %**; `ehe` unchanged at -8.218657, being fitted on Falmouth alone. The Falmouth arm was not rebuilt and did not need to be: all eight editions sit at 20.2 degC or warmer, outside the smoothed band of [16, 20] degC, and `test_plausibility` now guards that, because widening the band would silently make that arm stale. **The gain is smaller than it first looked, and my own projection of it was wrong by a wide margin** (`onderzoek_kledingstap_2026-12-22.md` section 6): smoothing RAISES the clo of an edition just above a boundary and lowers it only for one just below, and four of the five Boston editions sit just above one, so four rose (2015 0.40 -> 0.60, 2016 0.20 -> 0.80, 2017 0.00 -> 0.20, 2018 0.20 -> 1.00) while only 2019 fell (6.00 -> 3.80), leaving the arm mean down just 6 %. What it does buy beyond the 12 points: 2019's share of the arm signal falls from 88 % to 59 %, so the arm no longer rests on a single edition, and the discontinuity itself is gone, so a tenth of a degree of hindcast error no longer flips an edition by 0.10 clo -- which matters for a tool meant for future events. The residual +44 % is the cold-end inversion of issue 9, not the step: even smoothed, the two coldest editions got worse, because the suite's response to clothing dominates its response to air temperature in the cool range. Every runner in a field still gets one clo; a DISTRIBUTION is what this points at, and it rests on the field count of issue 20. Note that `tests/golden_reference.json` does not cover the clothing table at all -- its scenarios set clo explicitly -- so the plausibility checks added here are the only regression guard for it. |
| 29 | **The calibration arms were not reproducible without a live connection, and failed silently (found 2026-12-23).** The weather cache made the raw Open-Meteo fetch reproducible, but the ERA5 land-sea correction had a second fetch of its own -- the land-cell temperatures and the site wind direction for the race period -- that was never cached and went to the archive on every run. With Open-Meteo's shared daily quota spent, that fetch failed, the correction fell away, and the build went on without recording that the weather had changed: Falmouth 2013, 2014 and 2018 came out 0.574, 0.617 and 0.023 degC away from the shipped arm, the other five editions and all five Boston editions identical (Hopkinton is inland). Found while rebuilding both arms for `BF_GATE_FLOOR_ERR_CR`, before the numbers were used. `haal_periode()` now caches per site and period like `land_cellen()`, `weercache_vullen.py` fills it too, and `kalibratie_armen.py` restores `weercache/kust/` into the cache at the start. **ESCALATED the same day: the shipped Falmouth arm is itself a mixture.** Once the author filled the coastal cache from his own connection, every edition could be reproduced both ways and compared with the shipped arm to 1e-6. Three editions (2013, 2014, 2018) match the CORRECTED weather; the other five (2012, 2015, 2016, 2017, 2019) match the UNCORRECTED weather. No edition matches neither, and the land cells are identical, so this is not a cache artefact: the 12-19 build hit Open-Meteo's limit intermittently and silently built five of its eight editions on different weather from the other three. The differences are large -- 2015 +1.332, 2019 +1.208, 2016 +0.880, 2017 +0.812 degC in the race window. `kalibratie_armen.py` now records `kust_uren` and `kust_gem_graden` per edition so an arm can always say what weather it was built on. | The shipped `ehs` intercept rests on a Falmouth arm whose eight editions are not mutually comparable, five of them running about 1 degC cool. This is a candidate explanation for the systematic event difference that has been open all week. The rebuild is therefore NOT provenance only: it will change the numbers. Boston is unaffected -- Hopkinton is inland, the correction touches 0 to 1 hours there, and all five editions reproduce exactly. |
| 30 | **UTCI is silently undefined in humid heat, and Klimatos drops those hours from its maximum (found 2026-12-24).** UTCI's published validity includes a vapour-pressure limit of 50 hPa. pythermalcomfort enforces it (`limit_inputs=True` by default) by returning **NaN**. Neither `Thermopoulos_Data_Engine.process_weather_data` nor `Klimatos_ClimateShift` checks it: the Data Engine's comment lists temperature, wind and RH as the limits — vapour pressure is not among them — and the `UTCI_valid` column it then builds flags **wind only**, so a NaN from humidity is labelled valid. Measured: UTCI returns NaN at 35 °C/90 %, 40 °C/70 % and 90 %, and 45 °C/70 % and 90 %. `UTCI_valid` is also **never read anywhere outside the Data Engine** (only a test fixture sets it), so even the wind check is inert. | **This defeats the suite's stated purpose in exactly the climate it is aimed at.** `Klimatos_ClimateShift` reports `UTCI_max = np.nanmax(...)`, which skips the NaN hours — the hottest and most humid, the ones that matter. Demonstrated on a synthetic summer with a heatwave, relative humidity held constant under warming: in a temperate inland profile UTCI_max rises 2.50 °C per degree over the first 2 °C and only 0.53 per degree thereafter, as the NaN share grows to 1.6 %; in a humid coastal profile (median RH 85 %, i.e. the Dutch case) the NaN share reaches 16.3 % and **UTCI_max falls between steps (−1.20 and −1.60 °C) and is flat overall at +0.03 °C per degree of warming**, while an uncensored wet-bulb-based reference rises a steady +0.94 per degree throughout. A reader would conclude that heat stress saturates under warming. That conclusion is an artefact of censored data. **Repaired 2026-12-24, as far as it can be.** `thermal_env.utci_geldigheid()` now decides validity by reading the library's own answer (NaN means rejected) rather than a duplicated formula, so the flag cannot drift from the library's limits; `utci_reden()` names which limit rejected how many hours. Both pipelines set `UTCI_valid` over every limit (Klimatos had no flag at all), the Data Engine adds `UTCI_vapour_pressure_hPa`, and each annual record now carries `UTCI_uren_ongeldig`, `UTCI_max_volledig` and `UTCI_max_extrap`; the event-window mean carries `UTCI_event_uren_ongeldig`. `utci_censuur_melden()` prints the censored share before any UTCI figure is read. **What could NOT be repaired, and must stay known:** the censored maximum still trends at +0.02 °C per degree and still falls between steps, and the extrapolated series (`limit_inputs=False`) runs the other way at +5.77, reaching UTCI 85 °C. The extrapolation is continuous with the valid range — nothing jumps at 50 hPa — but its gradient was already steepening inside the range (1.50 → 2.80 °C/°C between 26 and 35 °C at RH 85 %) and keeps rising, so it is a label, never a value to quote. **UTCI simply cannot carry a warming trend in a humid climate**; Klimatos now says so and names `WBGT_max` and `WBT_max`, defined at every vapour pressure, instead. **The two reasons are reported apart, and that correction matters.** A wind-clipped hour still HAS a UTCI value (computed with wind clipped into range): an extrapolation in wind, the mild long-known case. Only a vapour-pressure hour is NaN and vanishes from a nanmax. Run on the suite's own 36-year Dutch smoke-test record, **all 36 years are flagged — 12707 hours, 4.03 % — and every one of them is wind, not one vapour** (confirmed by the extrapolated maximum being +0.00 °C higher). Reporting them together, as a first version of this repair did, would have overstated the Dutch record badly; `UTCI_uren_damp` and `UTCI_uren_wind` now keep them separate and only the vapour count triggers the warning. So this issue bites a warming or tropical-humid record, not the present Dutch one. Measured in `onderzoek_utci_censuur_2026-12-24.py`, locked by `test_utci_geldigheid_2026_12_24.py`. |
| 34 | **An environment-driven stop model was built, measured, and turns out to be a DIAGNOSTIC rather than a dropout model (2026-12-24, at the author's request).** Two hazards, off by default (`HESTIA_UITVAL_OMGEVING`), each drawing from its own per-runner stream. **Term A, environmental withdrawal:** El Helou's field curve (0.02T² − 0.59T + 5.75, minimum 1.40 % at 14.75 °C, reproduced as 1.3988) as a per-minute hazard, not selective. **Term B, collapse:** hazard on the suite's own EHS state (T ≥ 40.5 and CO_reserve ≤ 0.05), τ = 10 min, with a hazard 10× slower for compensated hyperthermia — Ely's runners above 40 °C ran at an unchanged speed, so a pure temperature threshold is excluded. No constant is fitted; fitting them against the EHS outcome they alter would be circular. | **What succeeds:** it is selective, which the RPE stop was not — 59 of 63, 120 of 124 and 167 of 170 stops come from the collapse term, and term A alone moves the share above 42 °C by 64.0 → 63.5 % only. Cool weather is undisturbed: 2.0 % withdrawal at 10 and 20 °C, median peak moving 0.006–0.008 °C, EHS share unchanged, so the cool editions carrying much of the calibration barely move. Shape right: 2.0 / 2.0 / 31.5 / 62.0 / 85.0 % at 10 / 20 / 30 / 35 / 40 °C. **What fails decisively:** at 30 °C / WBGT 27.8 it puts **31.5 %** of a 15 km field out where El Helou gives 6.05 % at the same air temperature. Stated precisely (wording corrected after the external review of 2026-12-24): *the predicted withdrawal rate substantially exceeds the rate reported in the marathon reference study, despite the shorter exposure duration of the simulated event.* It is not a proven bound being exceeded — different distance, fields, courses and selection (Berlin, Paris, London marathons) — so this is a strong indication, not a proof. It sits inside the calibration (Falmouth 2015 ran at WBGT 29.0). The cause is the input, not the hazard: term B fires on the EHS state, and issue 27 records 89.8 % of Falmouth 2015's runners above 40.5 °C. **A collapse model cannot be calibrated on top of a thermal model that is out of band exactly where the collapse model fires.** It also does not fix what it was built for: at 40 °C with 85 % stopped, **81 % still exceed 42 °C** (from 99 %), because stopping does not cool anyone — the post-finish module follows the runner and the core goes on rising, so the runner only changes from a finisher to a casualty. And τ controls everything while resting on nothing (5 → 40 min moves the stop rate 79 → 35 %). **Proposal: keep it off and use it as a falsifiable test of the thermal model.** It turns the simulated core distribution into a DNF rate that published race data can check, and it localises the error to the same warm band as issues 27 and 31 by a route that does not use core temperature as its own evidence. Do not fit τ: that would hide the error the diagnostic exists to expose. **External review checked against the code:** the claim that CO_reserve lags one time step is **refuted** — within one iteration `t_rect` is set, then `prev_co_reserve_live` from *this* step's snapshot, then the stop block, so both criteria describe the same instant (the one real edge, i = 0 with the value still None, takes the compensated branch, the safe direction). The identical-attributes stream collision is real but **unreachable**: 200 of 200 keys unique, four of the five fields taking 200 distinct values; it would need a deliberately cloned cohort. The missing regression test is **added**: `test_uitval_omgeving_2026_12_24.py`, 18 checks, registered. The review's advice to separate the collapse state from the post-finish extrapolation rather than patch the latter is **taken**: `uitval_t_rect` and `uitval_co_reserve` record the state at the stop, and those are the only figures to quote for a casualty. `onderzoek_omgevingsstop_2026-12-24.md`. |
| 33 | **The dropout mechanism exists and is arithmetically unreachable (found 2026-12-24, from the author's question "my EHS criterion still works, so those runners do drop out, don't they?").** README issue 27 said the missing physiology was dropout. That was imprecise. HESTIA HAS an RPE stop (`rpe_stop_threshold`, `RPE_STOP_ENDS_RACE = True`, `RPE_FROM_CVR_HR = True`) and a first-aid flag at `T_rect >= 40.5`, both switched on. The stop never fires because `rpe_physical = clip(base_rpe * (1 - training_factor * 0.15), 6, 20)` with `base_rpe <= 20`, so at the standard `training_factor = 0.25` the highest reachable value is **19.25** against a lowest possible threshold of **19.500**. Measured: **0 of 200 profiles can reach their own threshold**, smallest shortfall 0.25 RPE. Reachable only at `training_factor <= 0.1667`. | Swept 20 to 45 °C: **0.0 % stopped at every temperature**, including 45 °C where 97 % are EHS cases and 100 % carry the first-aid flag, median peak core 45.31 °C, median race time 122 min. Of the EHS cases themselves, 0.0 % stopped at every temperature. The suite therefore states that 97 % of a field has heat stroke AND that all of them finished. Comparative use is unaffected (every calibration arm was fitted with the stop equally inert), but every absolute peak-core figure in issues 27 and 31 is the distribution of a field that ran to the finish through heat stroke. Cause recorded honestly in the 2026-10-19 note: a fixed limit made everyone stop, so it was raised to 19.5-20.5 against `rpe_total` thinking while the firing path uses `rpe_physical` with its training discount. **Not repaired: it is a recalibration, not a bug fix** -- Falmouth 2015 supplies 42 % of the EHS cases and would lose them first, so both intercepts must be refitted and the event mismatch moves by an unknown sign. **[2026-12-24, measured: making it reachable does not help, and the cost was never the obstacle (`rpe_stop_sweep_2026-12-24.py`).]** Five threshold settings against four temperatures, N = 200. The SHAPE is right at every setting (stop rate rises monotonically with heat; the stop comes earlier the hotter it is). The LEVEL is defensible at exactly one, 19.25, which is also the arithmetic break-even: it gives 0.0 / 1.0 / 6.0 / 16.0 % at 10 / 20 / 30 / 40 °C against El Helou's 1.40 % minimum withdrawal, where 19.00 already puts 8 % of a 15 km field out at 10 °C. The SENSITIVITY is a knife-edge: a 0.25 step in an unmeasured constant moves the cool-weather rate from 0 to 8 % and the 40 °C rate from 16 to 59 %. **Decisively, it is anti-selective for heat.** Of the runners who end up above 42 °C at 19.25 and 30 °C, **0.0 % stop** while 6.0 % of the field does; at 40 °C they stop LESS than average (10.3 vs 16.0 %); even at 19.00, with 28.5 % of the field quitting, not one dangerous runner quits. The stop fires on heart-rate reserve and is RAISED by motivation, so it removes the unfit and unmotivated, who were never going to overheat. The truncation objection fails too: at 30 °C they stop at 90 % of the distance and their median peak (40.763) matches the finishers' (40.789). Cost at 19.25 is small (median peak −0.05 to −0.12 °C, EHS ~1 pp, share above 42 °C 99.0 → 92.5 % at 40 °C), so the earlier prediction of an expensive recalibration was wrong in both directions: cheap, and useless. **Recommendation: leave the threshold at 19.5.** A mechanism firing on 6 % of a field while catching 0 % of its casualties would read as though dropout were modelled; inert and documented is more honest. This confirms the 12-23 literature review from a second direction — the gap is collapse and environmental withdrawal, a model to build, not a constant to move. `onderzoek_rpe_stop_2026-12-24.md`, `uitval_sweep_2026-12-24.py`. **Correction logged in that document: an earlier version of its first table carried rows transcribed from the humidity axis and shifted by one row; the table is now measured throughout.** |
| 31 | **The warm side was never swept, and it leaves its own validity band at about 28 °C (found 2026-12-24).** All of 12-22 and 12-23 measured the cold arm. Swept now at 15 to 45 °C, RH 50 %, 15 km, N = 200: the share of the field inside the validated band falls 94.5, 97.5, 79.0, **36.0**, 2.0, 0.0, 0.0 %, and the median peak core reaches 42.34 at 35 °C, 43.88 at 40 and **45.31 at 45**. Median race time goes only 90 to 122 min across that range, so at 45 °C the field finishes with a median core of 45.3 °C. | Good news with it: the warm side is **monotone in both temperature and humidity**, with no sign-inversion like the cool end's, so comparative use holds. Absolute warm-side numbers do not: every warming scenario of interest lies above 28 °C, i.e. outside the band where JOS-3 is validated for exercise. The missing dropout model costs far more here than at the cool end. `onderzoek_warme_kant_2026-12-24.md`. |
| 32 | **PYROX's group differentiation collapses at extreme load (found 2026-12-24).** Strain is clipped at the paper-specified `critical_strain`, while `final_risk = load × (1 − acclim) × (1 + amplification × strain)` keeps rising through its load term. So once a vulnerable group pins at the ceiling, only the load term is left and the healthy catch up. Measured over ten heatwave days: the ratio of `very_elderly_85plus` risk to `adults_18_45` is 1.23 at load 0.3, 2.13 at 0.9 to 1.8, and **1.00 at 4.0**, where all four groups tested reach 6.4. From load 0.9 to 4.0 the healthy adults' risk multiplies by 9.46 and the very elderly's by only 4.44. | Under enough warming PYROX reports the vulnerable as relatively LESS affected than the healthy, which is the reverse of what it exists to show. Also narrow: `very_elderly_85plus` goes from 0.10 to the ceiling within 0.2 of load, and five of six groups tested show no response at all below load 1.0. |

`TECHNICAL_REFERENCE.md` §8 and §8a and `CHANGELOG.md` give the full history,
including errors found and fixed.

---

## Installation

Python 3.11 or newer (tested on 3.13), Windows or Linux.

```bash
pip install -r requirements.txt     # exact, tested versions (lock file)
# pyproject.toml lists looser compatible ranges; pythermalcomfort stays ==4.6.2
```

Word (.docx) reports are built in Python (python-docx); Node.js is not needed.
The older Node renderer stays available with `THERMOPOULOS_DOCX_ENGINE=node`
after a one-time `npm install`.

**pythermalcomfort must be exactly 4.6.2.** `jos3_leeftijd.py` replaces three
JOS-3 functions in memory (the gradual, fitness-scaled age effect) and is
verified only against that version; on any other version the import stops
with an error.

## Tests

```bash
pytest                 # fast test scripts + golden-output check (~2–3 min)
pytest -m slow         # JOS-3 Monte Carlo test scripts (~10 min)
python run_all_tests.py    # the same scripts without pytest, with a summary table
python verify.py           # PYROX reproduces the paper
```

`tests/test_golden.py` re-runs fixed, seeded computations (weather pipelines,
event engine, runner module, clinic reconstruction, calibration reference,
PYROX) and requires every number to equal the frozen calibration version of
2026-11-04 within a relative tolerance of 1e-9, so a refactoring cannot
silently change a result. GitHub Actions runs both test sets
(`.github/workflows/tests.yml`).

## Quick start

**Visual interfaces.** `python thermopoulos_ui.py` opens a start screen with
seven windowed interfaces (Tkinter): one runner, an event
population, outdoor workers over a working day, PYROX, Klimatos, FIT · route
(supplied watch files with GPS: the ERA5 hindcast along the route, the run
recomputed with HESTIA; `fit_analyse_ui.py`, since 2026-12-10), and Drinking
advice (GPX, start time and expected pace: the minimum drinking per half hour;
`drink_advies_ui.py`, since 2026-12-12). They call the same suite functions as the
console scripts and change no calculation (see `MANIFEST.md`). The start
screen opens in Dutch; the British flag switches it, the seven interfaces and
the charts and Word reports made from them to English (British English,
decimal point). The calculations are the same in both languages. The
console menu and the reports of the console scripts stay in Dutch. On Linux,
Tkinter may need the system package `python3-tk`.

Start the main menu with `python start_thermopoulos.py` (or open it in
Spyder and press F5). It offers, in Dutch:

| Key | Part | What it does |
|---|---|---|
| 1 | HESTIA | event Monte Carlo (all participants), a personal runner analysis, or a group of known runners sent through a chosen run (what-if, past or next ~16 days) |
| 2 | PYROX | heat strain of population groups during a heatwave |
| 3 | Klimatos | climate trend around a fixed date or event (fetches its own weather) |
| 4 | FIT files | recompute one run from a FIT file with HESTIA, or run a Thermo Clinic (a → d); G = turn an organiser's sign-up list + FIT files into codes automatically |
| 5 | Weather | Data Engine forecast or archive weather, needed for 1, 2 and 4 |
| R | Report | make a report from an earlier calculation |

After every calculation the suite asks whether to make the report now; the
report data are always kept as `*_rapportpakket.pkl` (`rapportpakket.py`), so
choice R can make the report later without recomputing (these are Python
pickles: open only your own). The scripts can also be run directly:

```bash
python Thermopoulos_Data_Engine.py              # weather -> Thermopoulos_*.xlsx
python run_pyrox.py                             # population assessment
python run_hestia.py                            # event Monte Carlo + report
python run_loper.py --voorbeeld voorbeeld.json  # write an example runner file
python run_loper.py voorbeeld.json              # personal runner analysis
python Klimatos_ClimateShift.py                 # climate trends (fetches its own weather)
python fit_loop.py                              # one run from a FIT file, recomputed with HESTIA
python groep_lopers.py                          # a list of known runners through a chosen run (what-if)
python clinic_validatie.py                      # Thermo Clinic validation chain
python hestia_console.py                        # the engine's own interactive console
```

```
Thermopoulos_Data_Engine.py ─► Thermopoulos_*.xlsx ─► thermopoulos_loader ─┬─► run_pyrox  ─► PYROX
                                                                            └─► run_hestia ─► HESTIA
Klimatos_ClimateShift.py ─► own weather fetch ─► hestia_bridge ─► HESTIA
```

**Reproducibility.** Monte Carlo runs use seed 42 unless you give another
seed (type `random` at the prompt for a fresh draw). Each participant gets its
own seed, so results do not depend on the order in which worker processes
finish.

**Programmatic use.** The library functions do not prompt. Examples:
`run_hestia.monte_carlo_adult(...)`, `hestia_loper.analyseer_loper(...)`,
`run_pyrox.assess_population(...)`, `thermal_env.select_city(candidates,
choice=1)`. Prompts live in the console scripts (`hestia_console.py`,
`run_*.py`, `start_thermopoulos.py`, the `main()` functions); set
`HESTIA_NONINTERACTIVE=1` to make the remaining helpers pick defaults.
Saved populations (`*.pkl`) are Python pickles: load only files you made
yourself, never pickles from others (loading can execute code).

**Language.** Documentation is in English. The personal runner report, the
event and clinic reports and several console prompts are in Dutch (the
current users are Dutch event organisers and clinics); some code comments are
in Dutch.

## Documentation

| File | Contents |
|---|---|
| `TECHNICAL_REFERENCE.md` | architecture, equations, calibration, validation chapter (§8a), glossary |
| `CORE_SENSOR.md` | the CORE sensor as field reference: how it works, validation studies, expected error, meaning for the clinics, recommendations |
| `CHANGELOG.md` | changes, reasons and findings, newest first |
| `MANIFEST.md` | every file and what it does |
| `DATA_SOURCES.md` | weather data, field data and their licences |
| `CITATION.cff` | how to cite this software |
| `CHECKSUMS.txt` | SHA-256 of the released files |

## Data and privacy

No personal data are included. Field results appear only at group level.
The Thermo Clinic FIT files and participant lists stay with the clinic and the
author; the FIT reader (`fit_lezer.py`) keeps only an allow-list of fields and
replaces file names (which contain e-mail addresses) by codes.
`aanmelding.py` (menu 4 → G, and automatically in 1 → 3) reads an organiser's
sign-up list as it is, links each FIT file to its runner through the e-mail
address in the file name, gives each runner a code tied to the Garmin set
(Garmin001 → G001), and keeps names and addresses only in a local
`PRIVE_koppeltabel.xlsx` that never enters a report.

## Licence and citation

Code: MIT License (`LICENSE`); the included HEAT-Lim code (`HEATLim.py`) is CC BY 4.0, by Guzman-Echavarria, Vanos et al. (`THIRD_PARTY_LICENSES.md`). The free Open-Meteo API may only be used non-commercially; commercial use of the
weather fetch needs a paid Open-Meteo plan (`DATA_SOURCES.md`). Weather data in the bundled example and test
files are from Open-Meteo (CC BY 4.0), including Copernicus ERA5 reanalysis;
see `DATA_SOURCES.md` for attribution.

Cite as described in `CITATION.cff`, and the PYROX preprint
(doi:[10.21203/rs.3.rs-8626369/v1](https://doi.org/10.21203/rs.3.rs-8626369/v1)).

## Authorship and the role of AI assistance

Thermopoulos is the work of Koos de Boer. The ideas, the modelling approach
and every decision about the code, the calibration, the validation and the
reports are his. The author's own contributions include:

- **Thermoregulation as a servo loop.** Core temperature as the process
  variable and the cardiac-output reserve (CO_reserve) as the actuator
  margin; heat illness as the loss of control when that margin is used up.
  Builds on the classic description of thermoregulation as a control system
  (Hammel 1968; Stolwijk 1971; JOS-3 descends from it through the 65-node
  model of Tanabe's group, which is based on Stolwijk's model); new is the cardiac reserve as the control margin.
- **The conjunctive criterion.** Risk arises when the core is hot *and* the
  heart has no reserve left at the same time, with dose measures (control-
  failure dose, EHE dose) that add up how far and how long both limits are
  crossed, during the run and after the finish. The Physiological Strain
  Index (Moran et al. 1998) already combines core temperature and heart rate
  in one number; here both limits must be crossed at the same time, the
  cardiac reserve replaces heart rate, and duration counts.
- **PYROX.** A control-theoretic model of heat strain in 19 population groups
  during heatwaves, with night-time recovery (preprint
  doi:10.21203/rs.3.rs-8626369/v1). Each group is simulated as 41 members who
  differ in heat tolerance, so the response is graded rather than on/off
  (2026-11-23; tested against the age gradient of Paris 2003, see
  TECHNICAL_REFERENCE.md §3.6).
- **Work mode (HESTIA).** A group of outdoor workers over a working day with a
  work–rest schedule and breaks (ISO 8996 classes or occupations from the 2024
  Compendium), judged against occupational limits (group-mean core
  temperature 38.0/38.5 °C, ACGIH, NIOSH, WBGT against ISO 7243) and checked
  with the PHS model of ISO 7933 (2026-11-24; not yet tested against field
  data, see TECHNICAL_REFERENCE.md §4.6.4).
- **One chain from weather to people.** Coupling the weather pipeline
  (including measured or forecast solar radiation), individual thermophysiology
  (JOS-3) with a cardiovascular reserve model (Lloyd et al. 2022), the event
  population, and the climate trend of a specific event (Klimatos). The parts
  are existing work (JOS-3, Takahashi et al. 2020; Lloyd et al. 2022;
  Open-Meteo); the coupling and its use for events are the author's.
- **Choices in the physiology**, among them the gradual, fitness- and
  heat-scaled age effect, the heart-rate cap with a reserve that may fall below
  zero, collapse risk that counts the post-finish period, and calibration of
  each endpoint on its own reference event with real weather.
- **The scientific grounding.** The author read the relevant literature and
  supplied the articles on which the modelling choices rest.
- **Field validation by design.** Thermo Clinics with CORE sensor and Garmin
  watch, with the model prediction frozen before the measurements are
  compared, and acceptance criteria registered in advance (`criteria.json`).

**Role of Claude.** Claude, an AI assistant made by Anthropic, was used as a
programming and research assistant: writing and revising code on the
author's instructions, running tests, simulations and calibrations, checking
references and looking up additional sources, and drafting documentation and report text. Where
there was a choice to make, Claude set out the options and the author chose;
`CHANGELOG.md` marks these as "Author's decision". All domain choices about the
model, the calibration and the reports were made by the author. Technical
implementation details in the code were proposed and carried out by Claude,
and accepted by the author and checked with tests. The author decided what
was kept and is responsible for the content.

**How quality was guarded.** Code, documentation and report text were
drafted by Claude. The author reviewed and judged them, sent back errors and
wrong assumptions, had the references re-checked (references that did not
support the claim were replaced or removed), and had work reviewed by
independent reviewers, including a second, unrelated AI system; their points
were checked and adopted where justified. Several errors in code, assumptions
and text were found through the author's review rather than by the AI.

References in this section: Hammel HT, Annu Rev Physiol 1968;30:641-710;
Stolwijk JAJ, NASA CR-1855, 1971; Ozeki Y, Takabayashi T, Tanabe S, SAE
Technical Paper 2002-01-0515; Moran DS, Shitzer A, Pandolf KB, Am J
Physiol 1998;275:R129-R134; Takahashi Y et al., Energy Build 2020,
doi:10.1016/j.enbuild.2020.110575; Lloyd A et al., J Appl Physiol
2022;133:247-261.

## Acknowledgements

- Liveability and survivability: ASU/USYD Human/Environmental Adaptation and
  Threshold Limits Model (HEAT-Lim), Guzman-Echavarria, Vanos et al.
  ([doi:10.5281/zenodo.15642387](https://doi.org/10.5281/zenodo.15642387)), CC BY 4.0.
- JOS-3 via [pythermalcomfort](https://github.com/CenterForTheBuiltEnvironment/pythermalcomfort)
  (Tartarini & Schiavon).
- Weather data by [Open-Meteo.com](https://open-meteo.com) (ERA5 / ERA5-Land
  reanalysis from Copernicus, and national forecast models).
- Incident data for the Dam tot Damloop 2024 provided by GHOR Noord-Holland
  Noord and Le Champion.
- Field data: the Thermo Clinic and its participants; clinical advice from
  Radboudumc.
