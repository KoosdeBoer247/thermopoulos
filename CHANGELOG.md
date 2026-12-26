<p align="center"><img src="branding/thermopoulos.png" alt="Thermopoulos" width="170"></p>

# Changelog — Thermopoulos: HESTIA · PYROX · Klimatos

Newest first. Each entry says what changed, why, and what was found, including
errors. "Author's decision" marks domain choices made by the author.
Entries up to 2026-10-24 were written during development; names of people
in personal communications have been replaced by their institution, and
results of individual field-test participants by group-level statements.
## [2026-12-26] Risk profile for responders, and the DtD verdict corrected

TWO CORRECTIONS FIRST, both on the author's objections.

1. The DtD 2024 out-of-sample test was reported as a FAILURE and 1.687 against
   1.429 called "a contradiction". The author pointed out there was no confidence
   interval. Correct: observed 50 cases = 1.429 per 1000, 95 % Poisson
   [1.060, 1.883], and the new prediction falls inside it. One-sided P(<=50 at
   1.687) = 0.132, not rejected; the old gives 0.880. NEITHER is rejected, so the
   test cannot tell them apart. What survives is substantive, not statistical: the
   new calibration needs 94 % of all ambulance transports to have been heat
   stroke to survive a 5 % test, the old 64 %.

2. The author added that EHE and EHS cases also resolve without any treatment, so
   they appear in no count at all. That removes the bound entirely: HESTIA's EHS
   is a physiological STATE, not a clinical presentation, and Falmouth's dense
   medical tent catches cases a Dutch race never records. The two events differ in
   ASCERTAINMENT, not only in risk.

RISICOPROFIEL.PY, which follows from those corrections. If incidence counts cannot
be compared across events, the defensible output is not a rate but a PROFILE, and
that needs no calibration at all: replacing the whole calibration on 12-25 moved
48 of 14760 golden fields, none of them in a trajectory.

Observable (age, sex, BMI, pace, painkillers) is kept apart from background
(VO2max, body fat, sweat factor, relative intensity), because a profile in VO2max
is useless at a first-aid post.

FOUND: the loaded group is faster, fitter and slightly leaner -- the opposite of
the intuitive picture and in line with the clinical literature. Pace is the only
stable observable; age changes sign between cells and painkiller use is noise.

THE RULE IS JUDGED OUT OF SAMPLE after a first version searched and scored on the
same runners. DtD 2024, core >= 40.5: pace <= 5.3 flags 60 % loaded against a 21 %
base rate and catches 96 %. At +6 degC it gives 96 % against an 83 % base: useless,
because 83 % of the field is loaded. Targeting works when the problem is
selective; a severe day needs capacity, not targeting.

test_risicoprofiel_2026_12_26.py, 14 checks. Full suite green.

## [2026-12-25] Falmouth as the base: recalibrated for recreational runners

The author's decision: the suite is aimed at recreational runners, and Boston's
field is qualified amateurs whose races are far better supported, so the model
adds least there. Boston leaves the cost function and becomes a reported
consequence.

The code already agreed. Both arms ran with training_factor 0.25 where the
generator's default is 0.0, and nothing distinguished Boston but location,
distance and window length: the suite never modelled a population difference.
The sign of Boston's old +28 % is exactly what running a recreational population
through a qualified field's race must give.

FITTED: intercept AND gain jointly, on the eight Falmouth editions individually,
case-weighted. Five starting points converge to six decimals.
  ehs  -8.720346 -> -7.296192, gain 1.0 -> 0.528760
  ehe  -8.358135 -> -7.212438, gain 1.0 -> 0.613525
  hospitalisation unchanged, no gain (a pooled transport rate has no
  per-edition resolution for a slope to be fitted against).
The endpoints want DIFFERENT gains, so the gain now sits with the endpoint.

BUYS: EHS MAD 0.690 -> 0.197 per 1000, slope 1.71x too steep -> 0.88x,
correlation 0.9573 -> 0.9692, worst edition 0.54 -> 0.85 of observed, cool and
warm halves 0.58/1.05 -> 1.03/1.02. EHE MAD 0.856 -> 0.456.

COSTS: Boston +28 % -> +177 %. Must be stated wherever a marathon or a qualified
field is reported. Both endpoints now err slightly flat rather than steep.

DIRECTION: crossover at Z = 3.02; below it the reported risk rises, above it it
falls (Z = 10: 782 -> 118 per 1000).

VERIFIED: golden reference regenerated, 48 of 14760 fields moved, all in the
collapse-probability outputs, median +0.0738. Nothing else moved. Full suite
green. Does NOT change the physiology: Falmouth 2015 still puts 89.8 % above
40.5 degC. This corrects what the suite reports, not what it computes.

## [2026-12-24g] Stop candidacy: an alarm, kept apart from a prediction (issue 35)

The author's formulation. CO_reserve = 0 is a physiological alarm, not a
prediction that a runner stops. Three categories now kept apart: physiological
stop candidate (reserve exhausted), elevated thermal threat (on top of that, the
core still rising or past 40.5), and actual dropout (observed or modelled
separately, off by default, never inferred from the first two).

REPORTING ONLY. The pass runs after everything over the official co_reserve, so
it changes no computed value and no calibration. Verified: median peak core and
EHS share identical at every temperature to the runs before it existed.

NO NEW CONSTANTS. The band edges are the existing CO_RESERVE_PACING_THRESHOLD
and CO_RESERVE_CEILING_TOL, the threshold is T_AUC_KLINISCH, and "still rising"
is a strict positive rate.

FINDING 1. The 2026-09-29 conjunction pass requires T_rect > 40.5 AND the
reserve gone, so a runner whose reserve goes at 39.8 degC was invisible. At
20 degC, six of the seven stop candidates never reached the conjunction -- seven
times as many as the suite could see -- their reserve going at a median core of
39.73 degC. A risk signal the COOL arm did not have, where the thermal model is
firmest.

FINDING 2. Slowing never contained the heat. "Still rising" equals "candidate"
at every temperature, and the median rising time equals the median candidate
time exactly, so across all 224 candidates the core rises for the WHOLE
exhausted period. Steepest rise while exhausted 0.0203 / 0.0157 / 0.1695 /
0.2599 degC/min. The 0.1695 at 30 degC is about 10 degC an hour and is itself
part of the warm-side over-prediction: a rise that steep while the runner is
already being slowed says the heat balance, not the pacing loop, is wrong.

test_stopkandidaat_2026_12_24.py, 15 checks, registered. Full suite green.

## [2026-12-24f] External review of revision C, checked against the code

Three code claims were checked rather than accepted.

REFUTED: "the cardiovascular reserve lags one time step behind". Within one
iteration t_rect is set, then prev_co_reserve_live is assigned from THIS step's
snapshot (inside `if CVR_AVAILABLE and i > 0`), and only then does the stop
block run, so both criteria describe the same instant. The name is for the
pacing term, which reads it on the NEXT iteration. One real edge the review did
not name: at i == 0 the value is still None and the hazard takes the
compensated branch -- the safe direction, immaterial at the start of a race.
Documented at the call site.

TRUE BUT UNREACHABLE: identical attributes would share a stream. Measured on the
standard population: 200 of 200 keys unique, and vo2max, mf_score, weight and
height each take 200 distinct values. Only a deliberately cloned cohort could
collide. Recorded with the remedy if such a population type is ever added.

TRUE AND FIXED: no regression test. test_uitval_omgeving_2026_12_24.py, 18
checks, registered in run_all_tests.py.

ADVICE TAKEN on the post-finish trajectory: the state AT the stop is now
recorded separately (uitval_t_rect, uitval_co_reserve) rather than patching the
post-finish module with a cooling term, which would add an unevidenced
mechanism. simulate_post_finish still treats a stopped runner as standing, which
models no part of a real collapse, so only the state at the stop should be
quoted for a casualty.

WORDING CORRECTED, and the review was right: the marathon reference is not a
proven upper bound on a 15 km race. Now stated as "the predicted withdrawal rate
substantially exceeds the rate reported in the marathon reference study, despite
the shorter exposure duration of the simulated event" -- a strong indication,
not a proof.

BAND SCHEME left as it is: the review proposes a boundary at 41 degC, but the
author chose 40.5 and 42.0 on 2026-12-23 after 40/41 was considered and
rejected, and a boundary at 41 would need a constant that does not exist. Noted,
not changed.

Full suite green.

## [2026-12-24e] An environment-driven stop model, off by default (README issue 34)

Built at the author's request after the RPE stop was measured and rejected as
anti-selective (issue 33). Two hazards, each from its own per-runner stream,
behind HESTIA_UITVAL_OMGEVING (default 0, so nothing changes for anyone who does
not switch it on; every cell with it off is identical to the shipped suite).

Term A, environmental withdrawal: El Helou's field curve as a per-minute hazard,
not selective. Term B, collapse: hazard on the suite's own EHS state, tau 10
min, 10x slower for compensated hyperthermia, which is Ely's observation that
runners above 40 degC kept their speed. No constant is fitted.

SUCCEEDS. Selective, which was the whole point: 59 of 63, 120 of 124 and 167 of
170 stops come from the collapse term. Cool weather undisturbed: 2.0 % at 10 and
20 degC, median peak moving 0.006 to 0.008 degC, EHS share unchanged. Shape
right: 2.0 / 2.0 / 31.5 / 62.0 / 85.0 % over 10 to 40 degC.

FAILS. At 30 degC it puts 31.5 % of a 15 km field out where El Helou gives
6.05 % for a marathon, which should be an upper bound: a five-fold overshoot,
inside the calibration. The cause is the input -- term B fires on the EHS state
and 89.8 % of Falmouth 2015's runners are above 40.5 degC. And it does not fix
what it was built for: at 40 degC with 85 % stopped, 81 % still exceed 42 degC,
because stopping does not cool anyone.

PROPOSAL. Keep it off and use it as a falsifiable test of the THERMAL model: it
converts the simulated core distribution into a DNF rate that published race data
can check. Do not fit tau.

Correction logged: both terms first drew from one shared stream, so switching one
off shifted the other's draws. Found while measuring, corrected before reporting.

## [2026-12-24d] UTCI's silent censoring in humid heat (README issue 30)

The first of the four warm-side findings, repaired as far as it can be.

THE FAULT. UTCI is undefined above 50 hPa water-vapour pressure -- 33 degC at
RH 100 %, 35 degC at RH 89 % -- and pythermalcomfort returns NaN there without
raising. The Data Engine's UTCI_valid flagged WIND ALONE, so a NaN from
humidity was labelled valid; Klimatos had no flag at all and took UTCI_max with
nanmax. The hours it dropped are the hottest and most humid of the year.

THE REPAIR. thermal_env.utci_geldigheid() reads validity off the LIBRARY'S OWN
ANSWER (NaN means rejected) rather than a duplicated formula, so the flag cannot
drift from the library's limits; a check confirms it matches the NaN pattern
exactly. Both pipelines now set UTCI_valid over every limit; the Data Engine
adds UTCI_vapour_pressure_hPa; both add UTCI_extrap. Each annual record carries
UTCI_uren_ongeldig, UTCI_uren_damp, UTCI_uren_wind, UTCI_max_volledig and
UTCI_max_extrap; the event-window mean carries UTCI_event_uren_ongeldig.
utci_censuur_melden() prints the state before any UTCI figure is read.

THE CORRECTION THAT MATTERS MOST. A first version reported wind and vapour
together. On the suite's own 36-year Dutch record that read as "36 of 36 years,
12707 hours, 4.03 % censored" -- and every one of those hours is WIND, not one
vapour (the extrapolated maximum came back +0.00 degC higher, so no hour was NaN
at all). A wind-clipped hour KEEPS a value and is an extrapolation in wind, not
a gap. The two are now separate and only the vapour count triggers the warning.
Merged, this repair would have replaced a silent understatement with a loud
overstatement. So the issue bites a warming or tropical-humid record, NOT the
present Dutch one.

WHAT COULD NOT BE REPAIRED. On the humid-coastal test series the censored
UTCI_max still trends +0.023 degC per degree and still FALLS between steps,
while the extrapolated series runs the other way at +5.766, reaching UTCI
85.4 degC; the wet-bulb reference rises a steady +0.978. The extrapolation is
continuous with the valid range -- nothing jumps at 50 hPa -- but its gradient
was already steepening inside it (1.50 to 2.80 degC/degC between 26 and 35 degC
at RH 85 %) and keeps rising. UTCI cannot carry a warming trend in a humid
climate; Klimatos now says so and names WBGT_max and WBT_max instead.

Document onderzoek_utci_censuur_2026-12-24.md, script
onderzoek_utci_censuur_2026-12-24.py, test test_utci_geldigheid_2026_12_24.py
(20 checks, registered in run_all_tests.py). Full suite green.

## [2026-12-24c] The warm side, swept for the first time

Everything on 12-22 and 12-23 measured the cold arm. The author pointed out that the
suite exists to warn about a warming climate, so the warm range was swept: 15 km,
own pace, clothing from the table, wind 4 m/s, N = 200, seed 42, floor on.

SOUND. The warm side is MONOTONE in both temperature and humidity -- no sign
inversion like the cool end's -- so comparative use holds. The humidity response is
the right size and direction (at 30 degC, RH 30 to 90 % moves WBGT 25.05 to 32.32 and
median peak core 39.97 to 42.82). The clothing table is flat at clo 0.20 above 20
degC, so the unresolved cool-side table does not reach here. And the gate floor is
empirically inert on the warm arm: at 35 degC, threshold 1.0 and 0 give a
bit-identical cell (42.340, bands 2.0/34.0/64.0, EHS 50.50 %).

NOT SOUND. The validated-band share falls 94.5, 97.5, 79.0, 36.0, 2.0, 0.0, 0.0 % over
15 to 45 degC, crossing half the field near 28 degC air. Median peak core reaches 42.34
at 35 degC, 43.88 at 40 and 45.31 at 45, while median race time goes only 90 to 122
min: at 45 degC the field finishes with a median core of 45.3 degC. Every warming
scenario of interest sits above the band.

PYROX. Honest in its data model (evidence_status "extrapolated" for 16 of 19 groups),
and its risk score does rise monotonically with load -- an earlier reading of mine
that said otherwise was an extraction error, reading day one of the trajectory rather
than its maximum. But the GROUP DIFFERENTIATION collapses at the extreme end, because
strain is clipped at critical_strain while final_risk keeps rising through its load
term. Very-elderly against healthy-adult risk: 1.23 at load 0.3, 2.13 at 0.9 to 1.8,
1.00 at 4.0. From 0.9 to 4.0 the healthy multiply by 9.46 and the very elderly by
4.44. Under enough warming PYROX reports the vulnerable as relatively less affected.

UTCI, the worst of the four and recorded separately as README issue 30: silently NaN
above 50 hPa vapour pressure, and Klimatos drops those hours from UTCI_max.

README issues 30, 31 and 32. Document: onderzoek_warme_kant_2026-12-24.md.
No model code changed; the 12-24 green test run still stands.

## [2026-12-24b] Release 2026-12-24

run_all_tests.py: ALL TESTS PASSED, exit code 0, over the 13 reported scripts
(test_end_to_end 411 s, test_individual_engine 105 s). No Python in the shipped model
changed since the 12-23 green run -- only documentation, the corrections above, and
tempolus_sweep_2026-12-23.py, which is a research script and not part of the model.

During the run three requests to air-quality-api.open-meteo.com were refused by this
machine's network policy. The suite treats air quality as optional and the tests pass
without it, but a hindcast that needs AQI will be silently without it here; on the
author's own machine the host is reachable.

Shipped state: BF_GATE_FLOOR_ERR_CR on at 1.0 K, both arms rebuilt in one pass on the
author's coastal cache, intercepts ehs -8.720346 and ehe -8.358135, thermal confidence
bands as reporting only.

Carried forward unresolved, in the order worth attacking: the pacing loop's authority
(0.512 MET over a race at the worst Falmouth edition, thermal gain hard-clipped at
0.25 MET/degC, neither bound sourced); whether KLEDING_PER_TEMPERATUUR holds static or
resultant insulation; Falmouth 2015 supplying 42 % of the EHS calibration with 89.8 %
of its field above 40.5 degC; and no dropout model anywhere in the suite.

## [2026-12-24a] The nine tenths is refuted: the loop absorbs 1 %, not 90 %

Re-tested on the author's instruction, after 12-24's decomposition showed the whole
loop removes 0.512 MET over a race at the worst Falmouth edition and about 0.13 at
Veltmeijer -- too little to claw back the 0.88 MET a 13 % pace increase adds.

The first re-test was INVALID and is reported as such: it set pace_min_per_km after
population generation, which changes nothing, because individual_met =
_acsm_met_from_pace(pace_this_runner) is evaluated at generation time and the field
is only a record afterwards. All four runs gave 88.0 min and identical cores. That it
reported "scaled for 300 participants" and still did nothing is the reason the second
attempt carries a start-MET column as its own control.

Valid re-test, pace scaled AT THE SAMPLER so MET, duration and the sustainability
check all follow. N = 300, seed 42, Veltmeijer conditions:

  loop ON,  own pace     core 38.669   88.0 min   sd 0.486   start MET 10.56
  loop ON,  13 % faster  core 38.861   81.0 min   sd 0.570   start MET 11.44
  loop OFF, own pace     core 38.678   88.0 min   sd 0.512   start MET 10.56
  loop OFF, 13 % faster  core 38.871   80.0 min   sd 0.611   start MET 11.44

Core effect +0.192 degC with the loop on, +0.193 with it fully disabled. THE LOOP
ABSORBS 1 %. The 12-22 measurement compared two runs with the loop active in both and
attributed the small change to the loop; it never ran the control.

The shortfall in realised pace (13 % asked, 8 % delivered) is not the loop either --
identical with the loop off. It is the pace-to-MET conversion and the sustainability
rejection, which needed 308 draws for 300 profiles at the faster pace against 301.

WHAT FALLS. Two conclusions of 12-22 rested on the nine tenths and are withdrawn:
that the whole class of production-side answers is ruled out, and that the 0.52 degC
gap cannot be filled from the production side at all. On these numbers the measured
5 % pace difference between 10.5 and 20.2 degC is worth about 0.07 degC, against a
level gap that 12-23's operating-point corrections brought to about 0.205 degC --
roughly a third of what remains, from a path declared closed.

Unaffected: the shivering and non-shivering results, measured directly against the
control equations rather than through the loop; and [2026-12-23j]'s arithmetic on the
shipped constants.

Corrections appended to onderzoek_warmtebronnen_koude_2026-12-22.md (the source) and
flagged in onderzoek_tempolus_2026-12-23.md, onderzoek_uitval_2026-12-23.md and
onderzoek_tempopad_2026-12-22.md.

## [2026-12-23k] The pacing gain is hard-clipped at 0.25, and that is why nothing moved

The sweep over K_P_PACING 0.10 to 2.00 on Falmouth 2015 moved the median peak core by
0.05 degC, and from 0.60 upward gave identical results to three decimals.

Two explanations tested and both REFUTED, recorded because each was convincing first:
slowing traded for exposure time (refuted: 20x the gain costs one minute of race time,
65.0 to 66.0), and the hard cardiovascular ceiling overriding the voluntary term
(refuted: active in 11.1 % of steps at the shipped gain, median largest cut 0.02 MET,
and 0.0 % at K_P_PACING 2.00).

THE CAUSE IS A CLIP. generate_base_population draws
kp_base = np.clip(np.random.normal(loc=K_P_PACING, scale=K_P_SIGMA), 0.0, 0.25).
At K_P_PACING = 2.00 every participant gets exactly 0.2500; the population collapses
onto the clip. The sweep therefore did not test the term's capability, only that no
value above about 0.25 reaches the simulation.

So the thermal gain is hard-capped at 0.25 MET/degC per participant. At a core of
43 degC that bounds the reduction at 1.13 MET, 10.6 % of load. The term cannot slow a
runner meaningfully even at its ceiling, and the ceiling is not reachable through the
constant.

The clip has no stated rationale: the docstring records it twice as a fact about the
sampling, with no source. At N(0.10, 0.04) it sits 3.75 sigma out and never binds, so
it reads as a guard against bad draws rather than a physiological bound -- but it
becomes a physiological bound the moment the mean is changed, and as such it is
undocumented.

Three of my own explanations were wrong before this one measured out. The analytical
result of [2026-12-23j] is arithmetic on the shipped constants and is unaffected.

## [2026-12-23j] The pacing loop is deaf to heat

The contradiction left from 12-22 -- the loop absorbs nine tenths of a pace
perturbation yet still delivers 43 degC runners -- resolves: both are true of
different terms. The loop is strong against cardiovascular strain and has almost no
authority over heat.

For a 10.6 MET runner, the thermal term K_P_PACING * max(0, T - 38.5) with
K_P_PACING = 0.10 MET/degC removes 0.200 MET at a core of 40.5 and 0.450 at 43.0.
That is 4.2 % of the load at 43 degC. Bringing that runner to the 1.5 MET floor
through this term would need an overshoot of 91 degC, a core of 130. The term cannot
stop anybody by construction. The nine tenths came from the integral term, capped at
40 % of initial load, which reacts to cardiac reserve and not to temperature.

AND THE GAIN IS USED ENTIRELY OUTSIDE ITS RANGE. The docstring attributes it to
Ely BR et al. 2010, a 15-minute cycling experiment with a peak core of 38.1-38.4 degC,
and is honest that this confirms the phenomenon rather than the number. What it does
not say: the suite's pacing threshold is 38.5, ABOVE that study's peak, so the source
observed no overshoot at all and the linear gain is extrapolated from nothing.

This is why runners reach the bands added earlier today, and it reframes the dropout
review: the literature supports pacing over termination, the suite agrees in
structure, and then sets the gain so low that the agreed mechanism does nothing.

Not established, and not proposed here: the right value. A sweep over 0.10 to 2.00 is
running with K_P_SIGMA scaled for constant relative spread, reporting band shares AND
median race time, because a gain that fixes the temperatures by making everyone walk
has fixed nothing. A bigger proportional constant may also be the wrong repair:
Tucker 2006 found the regulation is anticipatory, set from the rate of heat storage
early on, not proportional to an instantaneous overshoot.

Document: onderzoek_tempolus_2026-12-23.md. Script: tempolus_sweep_2026-12-23.py.

## [2026-12-23i] Thermal confidence bands, on constants that already existed

The author's decision after two external reviews and the dropout literature check.
thermische_band() and bandverdeling() in hestia_model.py, beside buiten_geldig_bereik().

Edges are T_AUC_KLINISCH (40.5, Roberts 2007) and T_THERMAL_ONLY_CRITICAL (42.0,
Hubbard's CTM), both already defined with their own sources, so the scheme adds NO new
free parameter. An earlier draft used 40 and 41 from the JOS-3 sports-validation
literature, which describes the model's envelope more directly but would have
introduced two further numbers; the 41 degC point now lives in the middle band's text.

Reporting only. Nothing changes behaviour on a band, for the same reason the existing
validity check changes nothing: a silent change hides the extrapolation while still
reporting a rate. The code comment also records what the bands must NOT be read as
saying -- above 42 is not physiologically impossible (those are the casualties who get
cooled; what is absent is the model's physiology), and 40.5 is not a collapse point
(Byrne 2006: 11 % of a half-marathon field above 41 asymptomatic, peak 41.7).

Scored over both rebuilt arms, as gevalideerd / verhoogde_onzekerheid / geen_fysiologie:
  falmouth 2015  10.2 / 77.2 / 12.6     falmouth 2019  32.8 / 63.4 / 3.8
  falmouth 2017  59.6 / 39.8 /  0.6     falmouth 2016  72.6 / 27.4 / 0.0
  falmouth 2012  85.4 / 14.6 /  0.0     falmouth 2013  85.6 / 14.4 / 0.0
  falmouth 2014  82.8 / 17.2 /  0.0     falmouth 2018  96.8 /  3.2 / 0.0
  boston every edition 92.2 % or more in the validated band

Six checks added to test_plausibility, so a later change cannot quietly move an edge
or make a band change behaviour. run_all_tests.py: ALL TESTS PASSED, exit code 0.

THIS IS LABELLING, NOT A FIX, and the code says so. Falmouth 2015 still supplies 42 %
of the EHS calibration whatever band it carries, and the missing physiology is dropout
rather than a threshold.

## [2026-12-23h] Dropout and termination: the threshold is not supported, and capping makes the event mismatch worse

The question was whether the suite should stop a runner at a core temperature, since
it has no dropout at all and carries people to 43 degC at pace.

THE LITERATURE SAYS NO TO A THRESHOLD. The reproducible exhaustion temperature of
40.1-40.2 degC (Gonzalez-Alonso 1999) is a FIXED-INTENSITY laboratory result, at skin
37 degC and a core-to-skin gradient under 3 degC. Ely 2009 tested it in the field:
17 competitive runners, 8 km time trials, 12 of them above 40.0 degC with 600 m or
more to run, and velocity above 40 degC (279 +/- 28 m/min) indistinguishable from
below it (282 +/- 27, P = 0.82), with chest skin 30-34 degC and a gradient of about
8.5 degC. A cold skin with a hot core is the ordinary condition of a runner on a cool
day -- the same distinction the gate floor was built around on 12-22.

WHAT SELF-PACED RUNNERS DO IS SLOW, AND DECIDE EARLY. Tucker 2006: at fixed perceived
exertion, power falls faster in heat (2.35 against 1.63 and 1.61 W/min), and the rate
of heat storage differs between conditions only in the first four minutes. The
regulation is anticipatory, through pace, not a termination law.

WITHDRAWAL TRACKS THE ENVIRONMENT. Vihma 2010 (Stockholm 1980-2008): non-finisher
percentage significantly tied to air temperature and specific humidity, r = 0.72.
El Helou 2012 gives the curve: -0.59t + 0.02t^2 + 5.75, minimum 1.40 % at 14.75 degC,
4.65 % at 2 degC, 3.50 % at 25 degC. U-shaped, so withdrawal removes runners at both
ends. The suite has nothing like it.

MEASURED, as a lower bound on what termination would do: censoring the stored peak
core costs ehs +0.053 at a 42 degC cap (5 % in the odds), +0.301 at 41 (35 %), +0.530
at 40.5 (70 %). But the event mismatch gets WORSE at every cap: Boston +28 % shipped,
+32 % at 42, +58 % at 41, +86 % at 40.5.

So the agreement between the two events is partly carried by temperatures outside the
model's validity. That is the third time in two days that a number which looked like
agreement turned out to rest on something that should not have been there: the
Veltmeijer match on the clothing artefact, the event difference on the mixed-weather
Falmouth arm, and now this.

CONCLUSION: do not add a core-temperature threshold. Audit the pacing loop first --
it absorbed nine tenths of a pace perturbation on 12-22 and still delivers 43 degC
runners, and those two facts do not sit together. Then add withdrawal driven by the
environment, with El Helou's curve as its shape. And expect the event mismatch to
grow rather than shrink, because that is the population difference the suite does not
represent and it should not stay hidden behind non-physiological runners.

Document: onderzoek_uitval_2026-12-23.md.

## [2026-12-23g] Second external review: the calibration rests on the validity problem

A second external review of the shipped zip. Every checkable claim in it was verified
here and every one holds.

FALMOUTH 2015, confirmed exactly as reported: median peak core 41.250, P90 42.080,
12.6 % above 42 degC, 89.8 % above 40.5. I reported the median and the EHS share this
afternoon and never looked at the share above 40.5 alone, which is the number that
matters. It is not one edition: 2019 67.2 %, 2017 40.4 %, 2016 27.4 %, and the three
coolest Falmouth editions still 14 to 17 %. Boston 0.4 to 7.8 %.

QUANTIFIED HERE, which the review asked for and did not have: Falmouth 2015 supplies
114 of the 272 EHS cases across both arms -- 42 % of the entire calibration -- and 11 %
of all calibration cases are runners above 42 degC (18 % within 2015). The review's
point that kalibratie_evenementen.py applies no validity criterion is correct: grep
finds none. Same failure mode as the clothing step of 12-22, where Boston 2019 carried
88 % of that arm's signal.

THE REVIEW'S PRIORITY 1 IS "do not recalibrate until the physiology is settled". That
advice arrives one renumbering too late: -8.720346 and -8.358135 shipped earlier today,
fitted on exactly this arm, and the +17 % rise in Falmouth's EHS that I reported as an
improvement came largely from pushing 2015 and 2019 further outside the validity
envelope. The rebuild did fix a real defect (the mixed-weather arm) and did shrink the
event mismatch from +44 to +28 %, so it is not simply wrong -- but it is not the clean
improvement this afternoon's entry presents.

ALSO VERIFIED AND FIXED: CHECKSUMS.txt had 124 of 155 entries matching and 31 stale,
exactly as reported; it had not been regenerated during any of today's six commits.
Rebuilt from git ls-files, 301 files, all verified. Still open from the review: MANIFEST
(release 2026.10.27) and TECHNICAL_REFERENCE are far behind the changelog, and the
research and calibration scripts carry hard-coded /home/claude/thermopoulos paths.

ONE POINT WHERE THE REVIEW IS COMPARING THE WRONG PAIR: it sets the model's 0.628 sd
against Veltmeijer's 0.70. The 0.70 is the TOTAL spread, within-runner variation
included; the between-runner target derived from the two-race correlation
(onderzoek_spreiding_2026-12-22.md) is 0.42 to 0.46. Against that the model does not
fall short at the corrected operating point, it OVERSHOOTS.

README issue 27 escalated with all of the above.

## [2026-12-23f] Both arms rebuilt in one pass; fourth renumbering; all tests pass

Falmouth (8 editions) and Boston (5) rebuilt from scratch, offline on the author's
coastal cache, BF_GATE_FLOOR_ERR_CR on at 1.0 K, every edition recording kust_uren and
kust_gem_graden. Falmouth: 48 hours corrected on all eight. Boston: 0, 0, 1, 0, 1 hours,
confirming Hopkinton is effectively inland. Boston's medians reproduce this morning's
build exactly, as they should.

FALMOUTH MOVES, and only on the five editions the 12-19 build left uncorrected. 2015
41.065 -> 41.250 and EHS 19.8 -> 22.8 %; 2019 40.633 -> 40.770 and 9.0 -> 10.6 %; 2017
40.216 -> 40.315 and 5.0 -> 6.4 %; 2016 39.964 -> 40.062 and 2.4 -> 3.4 %. The four that
already had the correction move by at most 0.012 C. Arm mean EHS 5.125 -> 6.000 %
(+17 %), EHE 9.000 -> 9.775 % (+9 %).

FOURTH RENUMBERING OF THE WEEK. ehs -8.614766 -> -8.720346, ehe -8.218657 -> -8.358135;
-10 % and -13 % in the odds. intercept_estimation.py reproduces both independently.
hospitalisation and first_aid unchanged.

AND THE EVENT MISMATCH SHRANK, which is what this was really about: Boston +44 -> +28 %,
Falmouth -10 -> -7 %. The systematic event difference open since 12-20 is partly a
weather artefact in the Falmouth arm, not a population difference.

Golden reference regenerated: 3384 of 14760 fields move, against 48 at the last
renumbering, because this changes the thermal model and not only an intercept. Direction
checked before accepting: skin warmer (median +0.021 C over 760 fields), core cooler
(median -0.053 C over 838), which is what a floor under the skin-blood-flow gate must do.

run_all_tests.py: ALL TESTS PASSED, 38 scripts, exit code 0.

STILL OPEN, and made more visible rather than less by this work: with the correct
weather the MEDIAN peak core at Falmouth 2015 is 41.250 C, and two of eight editions sit
above 40.5. A median runner at 41.25 C is not credible. README issue 27 is worse, not
better. Also open: whether KLEDING_PER_TEMPERATUUR holds static or resultant insulation,
still the highest-leverage unknown in the cold arm.

## [2026-12-23e] The shipped Falmouth arm is a mixture of two different weathers

The author filled the coastal cache from his own connection (thirteen periods, both
sites) and sent it. Restored into weercache/kust and verified with ERA5_KUST_OFFLINE=1,
so no network call is possible. What came out was not what either of us expected.

This morning, with no correction available, Falmouth 2013, 2014 and 2018 differed from
the shipped arm and the other five matched exactly. With the correction restored it is
exactly the other way round: 2013, 2014 and 2018 now match to 1e-6, and 2012, 2015,
2016, 2017 and 2019 differ, by -0.024, +1.332, +0.880, +0.812 and +1.208 degC.

Every edition matches one of the two weathers to 1e-6 and none matches neither. The
land-cell file is byte-identical between the author's machine and this one (32 cells,
4 land, same A_ref), so this is not a cache artefact. The conclusion is forced: the
12-19 build hit Open-Meteo's limit INTERMITTENTLY -- _vraag() sleeps 65 s and retries
on a per-minute or per-hour limit and gives up on a daily one, which produces exactly
this non-contiguous pattern -- and silently built three editions on corrected weather
and five on uncorrected weather.

So the shipped ehs intercept rests on a Falmouth arm whose eight editions are not
mutually comparable, with five of them about 1 degC cool. That is a candidate
explanation for the systematic event difference open since 12-20.

I told the author this morning that the Falmouth rebuild was provenance rather than a
change of numbers. That was wrong, and it was wrong because it rested on this morning's
comparison, which could only see the three editions the quota happened to reach.

kalibratie_armen.py now records kust_uren and kust_gem_graden per edition, so an arm can
always say what weather it was built on. The exploratory Falmouth arms of this morning
(_vloer, _proefaan, _proefuit) are deleted: all three stood on uncorrected weather.
Boston is unaffected and its _vloer arm stands -- Hopkinton is inland, the correction
touches 0 to 1 hours, and all five editions reproduce exactly.

Rebuilding Falmouth now, offline, correction from cache, floor on.

## [2026-12-23d] The wind axis: prediction refuted, and the cool gap more than halves

The reviewer predicted the floor leaves a residual inversion on the wind axis, and
named a closed-loop sweep as the test. Run at the shipped configuration (N = 300,
seed 42, clo 0.3316, floor on): dT/dv = -0.046 C per m/s on the median, -0.049 on the
mean, monotone over 2.03 to 6.77 m/s. Negative. No residue. His open-loop probe
showed one because it set par to 10.6 where MET 10.6 is par 14.31 for that body; at
the correct workload the open-loop wind response at this clo is already -0.129 C with
the floor off and -0.174 with it on. The 37/63 partition rests on the same mis-driven
body and is not used.

BUT THE SWEEP FOUND SOMETHING WORTH MORE. The Veltmeijer scripts fix wind_10m at 9.0,
which becomes 6.77 m/s at 1.5 m; Veltmeijer reports 3.4 to 5.4. Every cool-arm result
so far sat in the windiest row. At the row nearest the reported wind, and at the clo
the table actually returns:

  finish mean   38.762 -> 38.995   (observed 39.2)
  level gap      0.438 ->  0.205
  >= 40 C        3.0 % ->  9.3 %   (observed 15 %)

The gap more than halves and the tail triples, with no physics changed -- two
mislabelled inputs, both found by checking the review rather than accepting it. The
tail is now about 1.9 sigma from the observation instead of a factor of five from it.

One consequence to watch: the sd goes 0.486 -> 0.628 at the corrected operating point,
which now OVERSHOOTS the 0.42-0.46 stable band. The spread deficit the set-point work
was meant to fill has become a small excess at this point, so its 0.138 must not be
added on top. That reverses what [2026-12-23c] recorded this morning.

Open: whether KLEDING_PER_TEMPERATUUR holds static or resultant insulation, still the
highest-leverage unknown; and the height at which Veltmeijer's 3.4-5.4 m/s was
measured, which decides whether the right row is 3.01 or 2.03 m/s at 1.5 m (the latter
gives a 10.7 % tail).

Document: onderzoek_windas_2026-12-23.md. Data: windsweep_2026-12-23.pkl.

## [2026-12-23c] External review of the cold arm, and an error in my own decomposition

An external agent reviewed the two-day cold-arm chain cold. Verdict: ship the floor,
which the author had already decided. It raised corrections; checking them rather
than accepting them turned up something bigger than any of them.

VERIFIED AND APPLIED. kleding_bij_temperatuur(10.5) returns 0.3316, not the 0.30 the
raw table gives and that every cool-arm document named as the operating point:
KLEDING_GLAD has been on by default since 12-22 and 10.5 C sits inside the smoothed
band. The level gap is 0.438 C, not 0.576, because the latter compared the suite's
MEDIAN with Veltmeijer's MEAN on a distribution of skew 1.78; those differ by exactly
0.138. And the 0.138 of set-point spread was added to a LEVEL budget, which is the
wrong kind of quantity: the level budget is 0.067 C, and the 0.138 belongs to the
spread, where it closes it (0.399 + 0.138 = 0.421, inside the 0.42-0.46 stable band).
So the "factor five in the tail" is not a second failure: level plus the spread the
suite is already known to be missing gives about 10.3 % against 15 %, 1.6 sigma on
300 and 227 samples. One problem, in the level. README issue 6 was stale at 4-5 %
and now carries 3.0 % with its Poisson band.

THE BIGGER FINDING, from reproducing the reviewer's probe a third time rather than
taking it. The reviewer matched the 12-22 decomposition closely (38.390/39.156
against 38.53/39.23) because BOTH set JOS-3's par to 10.6 directly. For that body
hestia_model.jos3_par() turns MET 10.6 into par 14.31. The probe ran at about three
quarters of a 15 km runner's workload. Driven correctly at the same 1.5 m/s the
inversion is GONE: 39.459 at clo 0.30 against 38.896 at 0.15, thinner clothing
cooler, as it should be. Every watt figure in the decomposition -- 9.9 W of dry gain,
28.1 W of lost evaporation, 45.1 against 143.7 L/h -- describes a body at par 10.6
and not the suite.

WHAT THE INVERSION ACTUALLY TRACKS IS WIND. Correct workload, floor off, sign of
(clo 0.15 - clo 0.30): -0.563 at 1.5 m/s, +0.788 at 3.0, +1.128 at 4.5, +1.337 at
6.8. It switches on between 1.5 and 3 m/s. The population sweeps are not wrong --
they use the correct par -- but they ran at wind_10m 9.0, which becomes 6.77 m/s at
1.5 m before the adult race path adds the runner's own speed through
compute_relative_wind(). They were deep in the inverted regime and the clothing axis
was reading out a wind effect. Veltmeijer reports 3.4 to 5.4 m/s, so the ambient wind
used is too high -- but the runner's own ~3 m/s keeps the relative velocity above the
threshold, so fixing the wind does not remove it.

So the clothing inversion is a WIND-BY-CLOTHING interaction, and its attribution to
the local gate has not been re-established at the right workload. The floor's
measured effects on the population and on both arms stand: those ran closed loop
through the suite. Nothing is renumbered.

ALSO RECORDED, both verified today. The threshold sits on a plateau, not a point:
0.25, 0.50, 1.00 and 1.50 K are bit-identical (core 38.747), and suppression returns
only from 2.0 K up. That is a better defence of 1.0 K than the Charkoudian reasoning.
And the warm arm is untouched structurally -- above set-point skin the gate already
exceeds 1, so max(gate, floor) cannot bite at any core error. Both are now in the
code comment, with the caveat above.

NOT DONE, on measurement: the reviewer's partition of the collapse into 37 % gate and
63 % reflex clds inherits the par error, so it is not written into any document.

A closed-loop wind sweep at the shipped configuration is running to see whether the
residue survives at population level.

Script: windsweep_2026-12-23.py.

## [2026-12-23b] The floor costs the calibration 0.27 % and nothing else

Boston rebuilt in full with the floor on, weather identical to the shipped arm on all
five editions. Median core -0.566 and -0.646 degC on the two cold editions, -0.006 to
-0.042 on the three warm ones, and EHS unchanged on every edition: arm mean 1.280 %
either way. Tested the way the cold-limit sweep should have been: the cases are the
SAME runners index for index, the 25 hottest move by a median of 0.001 to 0.003 degC,
and the nearest non-case sits 0.369 to 1.211 degC under the threshold, not 0.09. A
real invariance, not a near miss.

Falmouth probed at both ends, floor on against floor off on the same weather, which
is comparable whether or not that weather is the shipped one. 2015 (24.7 C): median
-0.0002, largest single runner -0.0014, 99 EHS and 108 EHE cases, the same runners.
2018 (20.2 C, coolest): median -0.0121, largest single runner -0.3584, 2 EHS and 5
EHE cases, the same runners. All eight editions lie between these two.

Refit preview on the shipped Falmouth arm with the new Boston arm: ehs -8.614766 ->
-8.612068, ehe unchanged. 0.27 % in the EHS odds, against 12 and 44 % earlier this
week. Shipping the floor is nearly free on the calibration side; what it changes is
the cool-weather behaviour, and what it costs is the Veltmeijer agreement the
artefact used to manufacture.

Nothing renumbered. The real Falmouth arm, the final fit, the golden reference, the
test suite and a zip wait on the coastal cache.

Figures and data: onderzoek_vloer_armen_2026-12-23.md, arm_boston_2026-12-19_vloer.pkl,
arm_falmouth_2026-12-19_proefaan.pkl, arm_falmouth_2026-12-19_proefuit.pkl.

## [2026-12-23a] The gate floor goes into the suite, and the arms turn out not to be reproducible

The author decided, with the measured consequences in front of him and against my
advice to wait, that BF_GATE_FLOOR_ERR_CR should ship. Default flipped from 0.0 to
1.0 in jos3_leeftijd.py, with the cost recorded at the constant itself: the inverted
left arm of the clothing U-curve goes, the right arm stays, and the median at the
as-worn clo falls 0.51 degC below a field observation it used to match.

Rebuilding both arms is required, because the floor acts at every core error above
set point and so touches the warm event as much as the cold one. ARMEN_2026_12_23
registered and made the default of fit_intercepts() and main().

THEN THE REBUILD TURNED UP SOMETHING WORSE, before any of its numbers were used.
Open-Meteo's shared daily quota was spent, and the ERA5 land-sea correction has a
second fetch that the weather cache never covered: haal_periode(), the land-cell
temperatures and the site wind direction for the race period, fetched live on every
single run. It failed, the correction fell away, and the build carried on without
recording that the weather had changed. Measured against the shipped arms, straight
from the weather cache: Falmouth 2013 -0.574 degC, 2014 -0.617, 2018 +0.023, the
other five editions exactly 0.000; all five Boston editions exactly 0.000, Hopkinton
being inland. So the Falmouth rebuild would have folded a 0.6 degC weather change
into what was meant to measure the floor alone, and nothing in the pickle would have
said so. kalibratie_armen.py's own docstring claims rerunning it reproduces both
arms; until today that was not true on any day the quota was gone. README issue 29.

Fixed rather than worked around: haal_periode() now caches per site and period, like
land_cellen() beside it, atomically and keyed on the land-cell count so a changed
cell set refetches; weercache_vullen.py fills that cache too, about 15 calls more,
and copies both halves into weercache/kust/ so the whole thing travels as one folder;
kalibratie_armen.py restores weercache/kust/ into the cache before it builds.

The Boston arm is being rebuilt now and is faithful. Falmouth waits for the cache to
be filled from a connection with quota left. No intercept is refitted and nothing is
renumbered until both arms exist on the same weather.

## [2026-12-22o] A floor under the skin gate: the artefact goes, and the anchor goes with it

Built BF_GATE_FLOOR_ERR_CR with _gate_floor_wrap in jos3_leeftijd.py. It replaces
JOS-3's local gate 2**(err_sk/6) in skin_blood_flow by max(gate, floor), where the
floor rises with the core error and reaches 1 at BF_GATE_FLOOR_ERR_CR above set
point. The wrapper calls the original and rescales by the ratio of the floored gate
to the original one, so every other term is untouched. Cold still constricts through
sig_stric inside the fraction; only the local multiplicative term is bounded. That is
the difference from COLD_SKIN_LIMIT_K, which clamps err_sk at the boundary and damps
the reflex signals too.

THE ESTIMATE IS 1.0 K, with a rationale and not a fit: a person a full degree above
set point is unambiguously heat-stressed, and the reflex vasodilator system carries
80 to 90 % of cutaneous control under heat stress, so a local cold signal should not
divide the result down there. Below 1 K it interpolates, so nothing changes for a
thermoneutral or cold person.

One reference body at 10.5 C, clo 0.15, 9 m/s: skin blood flow 18.1 to 33.0 L/h
(0.30 to 0.55 L/min), skin 24.51 to 27.01 C, core 39.61 to 38.65. Still far below the
6 to 8 L/min of hyperthermia: deliberately minimal.

ON THE U-CURVE, N = 300, seed 42. The left arm is gone: the tail falls 41.7 to 0.0 %
at 0.15 clo and 7.3 to 0.0 % at 0.20, and the median's inversion shrinks from 0.64 to
0.18 C. The right arm is untouched: 35.3 to 34.0 % at 0.50, 13.0 to 12.3 % at 0.40,
median moving 0.017 C at 0.50. Surgical, as the decomposition said it would be.

AND IT TAKES THE SUITE'S ONE COOL-WEATHER AGREEMENT WITH IT. At the table's 0.30 the
median falls 39.133 to 38.624 against an observed 39.2. The agreement I treated all
day as the solid cool-weather anchor was PRODUCED BY THE ARTEFACT. Remove it and the
suite is 0.58 C too cold where it had looked right. The tail at 0.30 does not move
(3.3 to 3.0 % against 15 %), so the factor of five was never the artefact's doing.
The spread improves, 0.328 to 0.399 against a stable target of 0.42 to 0.46.

So the cool-end problem is BIGGER than it looked. About 0.6 C of core and a factor
five in the tail have to be filled, and today's measured mechanisms give about 0.20 C
in total: pace 0.03, non-shivering 0.033, an individual set point 0.138, warm-up zero.

Default 0.0, which is JOS-3 unchanged. Nothing shipped moves and nothing is
renumbered. Switching it on should not be decided on this evidence alone: right in
mechanism, resting on an estimated threshold, and it makes the comparison with the
one cool-weather field study worse.

Figure: kledingsweep_vloer.png.

## [2026-12-22n] The clothing paradox decomposed: one term, and it is not credible

The author was not convinced the suite misrepresents reality and asked for the
decomposition before any compensation. Done open-loop: JOS-3 driven directly at
10.6 MET, 10.5 C, 87 % RH, 90 min, so the pacing feedback is out of the way.

At clo 0.15 against 0.30: production equal (867 against 863 W), dry loss 404.8
against 394.9 (so the thinner clothing gains only 9.9 W), evaporative loss 361.0
against 389.1 (it LOSES 28.1 W). Total skin loss 765.8 against 784.0 W: the thinner
clothing sheds LESS heat, and the core is 39.23 against 38.53 C.

Evaporation is not blocked by the clothing -- e_max is 651 W against an actual 361.
The body is not making the sweat, because the skin is 4.2 C colder and the skin
blood flow is a third: 45.1 against 143.7 L/h. The structural cause is the
multiplicative skin gate 2**(err_sk/6) in bf_skin, which sits OUTSIDE the fraction
carrying the core drive and so cannot be overridden by it.

WIND DOES NOT REMOVE IT. Checked at 1.5, 2.8, 4, 6 and 9 m/s: the paradox shrinks
from +0.81 to about +0.25 C but persists at every speed, because the thin clothing's
extra dry loss (+59 W at 9 m/s) is almost exactly cancelled by its lost evaporation
(-59 W).

AND THE TERM IS NOT CREDIBLE, BY A MEASURABLE NUMBER. At clo 0.15 and 9 m/s the
suite computes a skin blood flow of 18.1 L/h = 0.30 L/min with the core at 39.2 C --
4.5 % of its own cardiac output. Published benchmarks: about 250 to 300 mL/min
resting in thermoneutral conditions, as low as 100 mL/min in cold, and 6 to 8 L/min
in hyperthermia, up to 60 % of cardiac output (Charkoudian 2003, doi 10.4065/78.5.603,
verified; plus a 2023 review, DOI unchecked, for the cold floor). Exercise shifts the
vasodilation threshold higher and alters the slope, but does not abolish it.

So the suite puts a runner at 39.2 C core at the skin blood flow of a person resting
in comfort -- not even at the cold-exposure floor, which would at least be a
defensible reading. The paradox follows exactly from the balance and is no numerical
quirk, but it rests on a cutaneous shutdown the measured physiology does not support.

This licenses the SPECIFIC repair: bf_skin's skin gate needs a floor tied to the core
error, so it cannot hold the skin shut against a large core drive. That acts at every
condition, which is what the author's compensation idea needs in order to transfer.
It does not license output compensation fitted to a curve measured at one condition
whose sign flips between 10.5 and 17.6 C. And it does not settle how much of the
cool-end error the repair removes: that has to be measured, which is the error I made
six times today.

## [2026-12-22m] Clothing at the tail: a U-curve, with the table sitting at its bottom

Swept clothing by hand at Veltmeijer's conditions (15 km, 10.5 C, 87 % RH, N = 300,
seed 42, cold-skin limit off), 0.15 to 0.50 clo.

Median finish core: 39.771 / 39.530 / 39.303 / 39.133 / 38.977 / 39.425.
Share reaching 40 C: 41.7 / 7.3 / 1.0 / 3.3 / 13.0 / 35.3 %.
EHS criterion: 0 until 0.40 (0.33 %) and 0.50 (2.33 %).

BOTH CURVES ARE U-SHAPED. Median bottoms near 0.40 clo, tail near 0.25. The as-worn
table assigns 0.30 here, within 0.05 to 0.10 of both minima, so the suite is
configured at very nearly the clothing value that minimises the strain it predicts.

The upper branch matches the literature: overdressing in temperate air is a
deliberate heat-acclimation technique, and the 2025 trial
(10.1152/japplphysiol.00624.2025) is the direct comparison -- overdressing gave a
significantly higher peak core than normal clothing at 20 C. It is also the only
part of the range where the EHS criterion fires at all. The lower branch is the
cold-end inversion, and it is severe.

I WAS WRONG TO CALL THE FIRST RESULT ABSURD, AND WRONG ABOUT WHAT WAS ABSURD. A high
tail at this condition is observed -- Veltmeijer measured 15 %. What is suspect is
the DIRECTION on the lower branch, not the height.

AND THE FINDING IS NEITHER BRANCH BUT THE SENSITIVITY. The observation is matched on
BOTH: about 0.17 clo on the lower branch and about 0.42 on the upper give 15 %
reaching 40 C. Two clothing assumptions a quarter of a clo apart reproduce the same
field measurement through opposite mechanisms, so the observation cannot pick the
branch. And the endpoint moves by a factor of forty over a 0.15 clo range, on a table
resting on nobody's count of what runners wear. That makes the field count (issue 20)
the only measurement that can break the tie, not merely the cheapest one.

Smaller: the SD is flat at 0.30 to 0.33 up to 0.30 clo, then 0.628 and 0.970 -- the
inversion raises everybody together while insulation separates them, and the observed
stable spread of 0.42 to 0.46 is reached between 0.30 and 0.40, a third place the data
point to. And the hot group is the harder workers at every clo except 0.20, so the
explanation I gave after the cold-skin sweep holds broadly but is not a rule.

Also corrected in the document: I first wrote a DOI for the Ely paper that I had
composed rather than looked up, and it resolves to nothing. The correct one is
10.1249/MSS.0000000000001550.

Figure: kledingsweep_staart.png.

## [2026-12-22l] CORRECTION to [k]: the limit does reach the tail, weakly

The author said 3.0 % in every cell looked suspicious for an engineer. Checking the
stored runs rather than arguing: he is right.

The nine are the same nine in all seven cells, but NOT because the limit fails to
reach them. Their mean peak shifts -0.086 C at 0.5 K, -0.059 at 2.0 K, -0.026 at
5.0 K, where the median shifts -0.62. So the limit cools the hot runners seven to
twenty times less than the median, but not by nothing.

And the gap at the threshold is only 0.09 to 0.12 C: sorted peaks 40.25, 40.24,
40.16, 40.14, 40.05, then 39.95, 39.86. The 0.086 shift stays just inside it, which
is why the count holds. A near miss, not an invariance; another seed would move it.

So [k]'s "does not touch the tail at all" is WITHDRAWN. Correct: it reaches the tail
weakly and in a graded way, damped by how hot the runner already is.

Also, nine cases in 300 has a Poisson SD of three, so 3.0 % carries about one
percentage point of uncertainty. Reporting it to three figures and arguing from the
figures being identical claimed precision the sample does not support. The
qualitative conclusion survives on the measured shift, not on the count.

Bears on any tail measurement at this condition with N = 300: one or two cases is
noise.

## [2026-12-22k] Cold-skin limit swept: no value meets both targets, and the tail never moves

Swept HESTIA_COLD_SKIN_LIMIT_K at Veltmeijer's conditions (15 km, 10.5 C, 87 % RH,
clo 0.30, N = 300, seed 42) over off, 0.5, 1, 1.5, 2, 3 and 5 K.

Median finish core: 39.133 off, then 38.517 / 38.578 / 38.634 / 38.677 / 38.735 /
38.883. SD: 0.328 off, then 0.501 / 0.489 / 0.473 / 0.449 / 0.389 / 0.316.

Not a straight line, as the author expected. The level drops 0.62 C at the tightest
clamp and recovers only slowly: at 5 K, a very loose bound, it is still 0.25 C below
the unlimited value, because err_sk reaches about -12 K at the hands, so even a loose
clamp bites at the extremities. The spread moves monotonically the other way.

NO VALUE MEETS BOTH. Level: nothing reaches 39.2; the closest is the limit OFF at
39.133, and every limit undershoots by 0.25 to 0.68 C. Stable spread (0.42 to 0.46,
from the between-race correlation, NOT the total 0.70): reached at about 2 K, where
the SD is 0.449. They pull opposite ways over the whole range with no crossing.

AND THE COLUMN THAT SETTLES IT: the share reaching 40 C is 3.0 % IN EVERY CELL, to
three figures, across a seven-fold range of the limit and 0.62 C of median core. The
same nine runners of 300 reach 40 C whether the clamp is off or tightest. The limit
does not touch the tail at all -- the quantity the suite exists to predict. That
matches the arm result of 2026-12-21 (Boston +56 % to +55 %, intercept 0.002), which
I recorded then as "the limit reaches only the editions that produce no cases",
without seeing it holds runner by runner. The clamp acts on cold skin; the runners
who reach 40 C are the ones working hardest, whose skin stays warm.

Also: with the limit on, median finish core and median PEAK core are identical to
three decimals in every cell; off they differ (39.133 against 39.247). The limit
moves the peak from after the finish to the finish.

So COLD_SKIN_LIMIT_K stays off, for a stronger reason than before: switching it on
would renumber nothing. It buys the right stable spread at 2 K, costs 0.46 C of
level, and changes no endpoint.

The cool-end problem needs a mechanism reaching the runners who get HOT. Nothing
measured today does: pace 0.03 C after the reactive loop, non-shivering 0.033 C,
warm-up zero, this limit zero at the tail. Clothing is the only path so far that
moves an endpoint, and it moves it a lot.

Figure: koudelimiet_sweep.png.

## [2026-12-22j] Heat production in the cold: all of it ruled out, by one measurement

Asked what else produces heat in cool conditions that the suite might miss.

SHIVERING: ruled out by the control law. sig_shiv = 24.36*clds*(-err_cr), clamped
at zero, so it needs a core BELOW set point; a running athlete's was +1.80 K at the
10 C point. Zero throughout, post-finish included.

NON-SHIVERING: it does fire, because sig_nst = 2.8*clds has NO core term at all.
Capped at 1.80*bat + 2.43 + 5.62 W with bat = 10**(-0.10502*BMI + 2.7708). At the
measured clds of 5.22 the cap governs: 12.4 W over Veltmeijer's BMI distribution,
1.3 % of production, worth about 0.033 C. Small, but it adds about 0.008 C of
between-runner spread, with the right sign for the homogeneity problem, because bat
falls with BMI.

METABOLIC COST IN THE COLD: Ito et al. measured it directly (7 men, 70 % VO2max, 5 C,
with and without rain; doi 10.1055/s-0032-1331770, not read in full). Oxygen uptake
really is higher in cold wet conditions -- and oesophageal temperature is LOWER. The
extra production does not raise the core.

A FLAW IN MY OWN VELTMEIJER TEST: the suite's field finished in a median 89 minutes
against the real field's 77, so 15 % slower and 13.8 % less metabolic heat. I have
been treating that comparison all day as the suite's one solid cool-weather anchor,
and it compared two different fields.

BUT THE MEASUREMENT MAKES IT MOOT, AND TEACHES SOMETHING BIGGER. I estimated the
correction at 0.34 C. Measured: 0.03 C. Scaling the pace median by 13 % moved the
median time only 89 to 82 minutes, because the suite's own thermal and
cardiovascular pacing slowed the runners back down. THE REACTIVE LOOP ABSORBS ABOUT
NINE TENTHS OF THE THERMAL EFFECT OF A PACE INCREASE -- which is the measurement I
said this morning had to come before anything was built.

So the entire class of answers is ruled out: any mechanism working through heat
PRODUCTION in the cold is largely regulated away by a loop already in the model. The
0.52 C gap cannot be filled from the production side.

And the original reading stands after all: without the limit the suite matches the
observed level (39.17 against 39.2), with it 0.36 C too cold. The spread does improve
with the limit, 0.32 to 0.38 to 0.49 against 0.70 observed, so level and spread pull
opposite ways.

What remains is heat LOSS, where the clothing and vasoconstriction paths already are.

Sixth mis-estimated magnitude today. The first five read a size off a mechanism's
direction; this one ignored a feedback loop I had drawn myself two hours earlier.

## [2026-12-22i] El Helou in full: the pace path is calibrated, and it is too small

The author supplied the PDF. Table S3 is still a separate .docx and is not in it,
but the main text changes two things.

TABLE S3 MAY NOT BE NEEDED. The Discussion states that the ability dependence other
studies reported is NOT supported once the full range of finishers is analysed, and
that temperature causes its full effect whatever the initial capacity; Table 2's
correlations are similar across levels (women 0.31/0.30/0.35, men 0.48/0.40/0.44).
That contradicts Ely 2007 directly, and El Helou has the stronger design for this
question. If level-independence holds, the offset is one uniform shift.

Supporting that: the parabola's curvature derived two independent ways -- from the
paper's stated 0.03 % per C at the women's P1 optimum, and from reading men's Q1 off
Figure 3B -- gives 1.134e-3 and 1.136e-3 m/s per C^2. The second is my eye-read of a
reproduced figure, not a measurement; the agreement is a consistency check.

THE WITHDRAWAL CURVE, exactly as printed: %withdrawals = -0.59t + 0.02t^2 + 5.75
(r2 = 0.36). Minimum at 14.75 C with 1.40 %; 4.65 % at 2 C against 3.50 % at 25 C, so
here the cold arm is steeper. The withdrawal optimum is well warmer than the speed
optima of 3.8 to 9.9 C.

AND THE DECISIVE NUMBER. At 10.5 C the field runs about 5.0 % faster than at 20.2 C.
Converted at the suite's own measured sensitivity (one sd of %VO2max, 8.4 %, is worth
0.21 C of peak core), that is about 0.125 C. The cold-skin limit removes 0.52 C at the
same condition, so THE PACE PATH COVERS ABOUT A QUARTER OF IT. Over 2 to 18 C the pace
spread is 3.4 %, worth about 0.085 C. The conversion is an estimate, but its
uncertainty does not close a factor of four.

So the substitution argument in [2026-12-22h] and in the DAG note is WITHDRAWN.
Removing the inversion leaves a hole the pace path cannot fill. Three distinguishable
possibilities remain: the cold-skin limit damps too hard; something else supplying
cool-weather heat is also missing; or the Veltmeijer comparison has an unfound flaw.

Fifth time today that a measurement cut back a magnitude I inferred from a
mechanism's direction, after the 0.65 C cold bias, the warm-up, the set-point gain
and the 32 % clothing projection. The mechanism was right each time and the size
wrong each time.

## [2026-12-22h] A calibration point for the pace path, and the repair order overturned

Searched for the published anchor for the missing anticipatory-pace path. It
exists and is strong: El Helou et al., six marathons 2001-2010, 1,791,972 finisher
performances over 60 races (doi 10.1371/journal.pone.0037407, read in full apart
from Table S3). Air temperature averaged over the FIRST FOUR HOURS AFTER THE START,
the same windowing kalibratie_armen.py uses, and a range of 1.7 to 25.2 C that
covers the cool end the WBGT studies miss. Quadratic speed against air temperature
per performance level; optima from 3.8 to 9.9 C.

Ely 2007 quantifies the warm side (7 marathons, 140 race-years; top men 1.7, 2.5,
3.3, 4.5 % off the course record across WBGT quartiles) and gives the ordering that
matters here: slower runners are penalised MORE, so a recreational field takes the
100th/300th figures, not the leaders'. Ely 2008 gives the mechanism and so the
code location: the penalty comes from running slower start to finish, not from
decelerating harder late, so the weather belongs in the CHOSEN pace
(sample_recreational_pace_min_per_km), not in the Riegel exponent.

THIS OVERTURNS THE ORDER I GAVE IN [2026-12-22, the DAG note]. El Helou's
performance optimum of 3.8 to 9.9 C air sits exactly where the suite puts its
spurious core maximum (39.20 C at 10 C air), and that is not a numerical
coincidence: peak performance is peak metabolic heat production. So a real core
elevation near 4 to 10 C is expected, through the pace path.

That makes a trap. At Veltmeijer's 10.5 C the suite currently matches the field
(39.08 median against 39.2 observed). Adding the pace path with the inversion still
in would push that point up and break the one cool-weather agreement the suite has;
removing the inversion alone pushes it down to 38.68, already measured. The two
changes are therefore JOINTLY CONSTRAINED, not sequential, with the Veltmeijer
point as the anchor held while both move.

Named before it is created: if the pace path's size is chosen to hold Veltmeijer it
becomes a fitted parameter on the same ridge issue 20 records for clo and W_T2.
Calibrate it from El Helou and Ely independently, then CHECK Veltmeijer.

Could not reach, and both carry the per-level magnitudes: El Helou's Table S3 (a
supplementary .docx) and Ely 2007's per-place table (no PMC copy, paywalled).

## [2026-12-22g] SHIPPED: smoothed clothing table on by default, third renumbering

At the author's decision, KLEDING_GLAD now defaults to True and the refitted
intercepts ship with it, in this one commit.

  ehs  -8.637430 -> -8.614766   (Falmouth -12 % -> -10 %, Boston +56 % -> +44 %)
  ehe  -8.218657 unchanged      (fitted on Falmouth alone, which did not move)

Every EHS figure the suite reports therefore changes by a factor 1.0229. This is
the third renumbering of ehs since 2026-12-17 and the fourth change to shipped
figures this week; HESTIA_KLEDING_TABEL=1 restores the stepped table so the older
numbers can be recomputed.

Changed with it:
- The default arm pair is now ARMEN_2026_12_22 = the unchanged Falmouth arm plus
  arm_boston_2026-12-19_zachteclo.pkl. The 12-19 pair stays in the repository.
- test_plausibility gained four checks: the new intercept, that the table is
  smoothed by default, that all eight Falmouth editions still get exactly clo 0.20
  at the shipped transition width, and that the old table is still reachable. The
  Falmouth guard is the important one: widening KLEDING_OVERGANG_K past 2.2 K pulls
  Falmouth 2018 (20.2 C) into the band and would make that arm stale without
  failing anything.
- Golden reference regenerated: 48 of 14,749 fields moved, all of them the
  intercept and what follows from it, plus 11 new t_skin_mean fields from the
  2026-12-21 gradient work. No thermal output moved, and that is not reassurance:
  the golden scenarios set clo explicitly and never call the temperature-based
  lookup, so the reference does not cover the clothing table at all. The
  plausibility checks above are its only regression guard. Recorded in issue 28.

intercept_estimation.py reproduces -8.6147664 and -8.2186572 independently.
run_all_tests.py: ALL TESTS PASSED on the runner's own summary line, no failing
scripts.

## [2026-12-22f] Boston rebuilt with the smoothed table and refitted; [e]'s estimate refuted

All five Boston editions rebuilt with KLEDING_GLAD on, through the arm builder
itself so the configuration matches the shipped arm, and the intercepts refitted
against the unchanged Falmouth arm. kalibratie_armen.py was made resumable first
(ARM_JAREN, ARM_HERBOUW, and it now starts from whatever the pickle already
holds), because five marathon editions take nearly an hour and the environment
stops a background process once the reply that started it ends. Also fixed a local
'import os' inside bouw() that shadowed the module-level one and made the new code
above it raise UnboundLocalError.

Per edition, EHS under the suite's own criterion: 2015 0.40 -> 0.60 %, 2016 0.20 ->
0.80 %, 2017 0.00 -> 0.20 %, 2018 0.20 -> 1.00 %, 2019 6.00 -> 3.80 %.

THE ESTIMATE IN [2026-12-22e] IS REFUTED. I projected the arm mean falling 32 %
by holding the other four editions fixed and called that a lower bound. It is an
upper bound: the mean falls 1.360 to 1.280 %, a cut of 6 %. The four small editions
rose 1.80 pp together while 2019 fell 2.20 pp.

The reason is structural and I should have seen it before running: smoothing a
boundary RAISES the clo of an edition just above it and LOWERS that of one just
below. Four of the five Boston editions sit just above a boundary and only 2019
sits just below, so the smoothing raised four and lowered one.

Refit: ehs intercept -8.637430 -> -8.614766; Falmouth -12 % -> -10 %, Boston +56 %
-> +44 %. The ehe intercept is unchanged at -8.218657, being fitted on Falmouth
alone. So smoothing buys about a fifth of the Boston over-prediction; [e]'s "that
would leave about 6 %" was wrong by a wide margin.

What it does buy: Boston +56 to +44 %; 2019's share of the arm signal 88 % to 59 %,
so the arm no longer rests on one edition; and the discontinuity itself is gone, so
a tenth of a degree of hindcast error no longer flips an edition by 0.10 clo, which
matters for a tool meant for future events.

What remains: the residual +44 % is the cold-end inversion, not the step. Even
smoothed, the two coldest editions got WORSE, because smoothing gives them more
clothing and the suite's response to clothing dominates its response to air
temperature in the cool range. That is now the largest known defect in the cool
half of the model.

KLEDING_GLAD stays off: flipping it renumbers every shipped EHS figure a fourth
time this week for a 12-point gain on one arm, and that trade is the author's.

run_all_tests.py: ALL TESTS PASSED on the runner's own summary line, 36 scripts.

## [2026-12-22e] One lookup-table step carries most of the Boston over-prediction

KLEDING_PER_TEMPERATUUR steps from 0.30 to 0.20 clo at exactly 18.0 C air. Boston
2019 averages 17.58 C and lands 0.42 C below that edge, so it is dressed in 0.30
while 2016 (18.8) and 2017 (18.9) get 0.20.

Per edition in the shipped arm, under the suite's own EHS criterion: 2015 0.40 %,
2016 0.20 %, 2017 0.00 %, 2018 0.20 %, 2019 6.00 %. So 2019 alone supplies 88 % of
the whole Boston arm's EHS signal, and Boston is the arm over-predicted by 56 %.

Added kleding_zacht(): smooths only the four boundaries over a half-width of
KLEDING_OVERGANG_K = 2.0 K with a C1 smoothstep, returning the table value
unchanged away from a boundary. At that width it changes 5 of 13 editions, all
Boston, and leaves all eight Falmouth editions at exactly 0.20 (2.2 K is the
widest that does so). The alternative -- reading the table as samples of a smooth
curve through the band midpoints -- cuts the jump further but moves 12 of 13
editions and sets its warm end from an arbitrary anchor, so it was not taken.

Boston 2019 re-run at the smoothed clo of 0.2654: 15.8 % above 40 C against 25.2 %,
and an EHS rate of 3.80 % against 6.00 %. A 0.035 clo change cuts that edition by
37 %. Holding the other four fixed -- a lower bound, since all four move upward
under smoothing -- the arm mean falls 1.36 % to 0.92 %, a cut of 32 %, which on a
56 % over-prediction would leave about 6 %. The real figure needs all five
editions rebuilt and the intercepts refitted.

The step is not the whole story. Even smoothed, 2019 stays an outlier at 3.80 %
against 0.00 to 0.40 %, and the ordering is backwards: 2017 at 18.9 C gives 0.00 %
where 2019 at 17.6 C gives 3.80 %. Warmer air, fewer cases. That is the same
cold-end inversion measured on 2026-12-21, where the core peaked at 10 C air and
the clothing table's steps were already found to locate the spurious maximum. The
suite's response to clothing dominates its response to air temperature in the cool
range, so a table that adds clothing as it cools produces more strain in colder
weather.

KLEDING_GLAD defaults to False pending the rebuild and refit.

CORRECTION to my own earlier run the same day: the clothing sweep reported an EHS
criterion of 0.00 % at clo 0.20 and 0.25. Those two figures were VOID. The script
collapsed each trace's cardiac reserve with an inline minimum filtering only None
and not NaN, so one non-finite step gave NaN for the whole runner, and NaN <= 0.05
is False, printing as 0.00 % instead of failing. The arm builder's own _cormin()
filters with np.isfinite and is correct. The >= 40 C figures from that sweep stand,
since they use core temperature alone.

## [2026-12-22d] The set-point gain measured at 0.689, and this morning's estimate cut back

Measured at Veltmeijer's conditions, 15 km, N = 300 per cell, with
JOS3_REST_CORE_C at 36.6, 37.0 and 37.4 C. A control was built in first, because
a module-level global does not necessarily reach the worker processes (issue 25):
step 0 of the trace gives the starting core and must equal the set point. It does,
exactly, in all three cells.

Gain 0.689 on peak core, 0.671 on finish, linear over the 0.8 C span. The spread
WITHIN a cell barely moves (0.267, 0.251, 0.239), as it should: a uniform shift
changes the level, not the spread.

So the estimate in [2026-12-22c] is WITHDRAWN. At Sund-Levander's resting spread
(sd 0.20 C) an individual set point lifts the suite's 0.32 to 0.348, closing about
a quarter of the stable gap to 0.42 -- not the half to two thirds I wrote with an
assumed gain of 1.

And for the tail it does almost nothing: weighting the three cells as a normal
distribution of set points gives 3.40 % reaching 40 C at sd 0.20 and 3.48 % at
0.30, against 3.33 % at a fixed set point and 15 % observed.

Bounding what the tail would need, by arithmetic on the suite's output rather than
simulation: a race-specific sd of 0.384 to 0.424 C (the two values implied by
r = 0.59 and r = 0.50) gives 7.2 % and 8.5 %; with a set-point sd of 0.20 C on top,
9.3 %. That closes about half the distance from 3.33 % to 15 %. The remainder is
most likely right-skew beyond a normal term. The suite's level is not the problem:
its median peak of 39.31 sits against an observed mean finish of 39.2.

So the order is the reverse of what I proposed this morning. The race-specific
term is where the tail is, and it is the harder decision because it is not a
population parameter at all. The set point is cheap and defensible but buys a
quarter of the spread and none of the tail.

Also closed out: the clothing-step run was stopped by the environment partway
through, but the Boston 2019 row is complete between the run and the shipped arm
-- clo 0.20 gives 4.6 % above 40 C, 0.25 gives 13.2 %, 0.30 (shipped) gives 25.2 %.
One lookup-table step at 18.0 C air therefore moves that edition by a factor five,
and it is one of the two Boston editions carrying observed cases.

## [2026-12-22c] The field's spread measured, and the gap found smaller than it looked

The author asked whether the field is too homogeneous in %VO2max and sweat
capacity. Measured in a 15 km field of 3000: VO2max CV 15.8 %, sweat factor
18.9 %, pace 16.7 %, but %VO2max only 8.4 % -- narrow by construction, since it is
derived as vo2_at_event_pace / vo2max plus 0.04 of economy noise, so a fitter
runner runs faster and partly cancels his own advantage (VO2max against pace
r = -0.86). One sd of %VO2max is worth 0.21 C of peak core.

The field is not globally too narrow. Over the thirteen calibration editions the
suite's own spread in peak core runs from 0.25 C at WBGT 5.9 to 0.67 C at WBGT
26.3, matching the field studies at the warm end. I first read the rise across
both arms (r = 0.69) as a weather effect; it confounds weather with event, since
Falmouth is 11.26 km and Boston 42.195. Within Boston alone the rise is 0.25 to
0.38 over WBGT 5.9 to 18.7: real, but far weaker.

The decisive paper is the companion to the one the author pointed at: the same
runners over TWO editions of the same 15 km race (doi 10.1055/s-0034-1398676,
read in full). Finish 39.4 +/- 0.6 C in both, so an sd of 0.6 at this condition
is reproducible. And the variables that fail to explain it are the suite's own:
age, BMI and pre-race fluid intake were all non-significant in the multivariate
model, the warm-up rise only univariate, and the first race's own finish
temperature the strongest predictor.

That last point reframes the whole thing. Finish temperature correlated r = 0.50
between races (0.59 among speed-matched runners). With finish = stable + race
noise, sd(stable) = sqrt(r) x sd(total) = 0.42 to 0.46 C, and the race noise is
the same size. The suite is deterministic given a runner's parameters and has no
race noise, so its 0.32 belongs against 0.42 to 0.46, NOT against 0.60. The
missing stable spread is 0.28 to 0.33 C, not 0.51. The field is a quarter to a
third too homogeneous in its stable part, not half.

An individual core set point is the authors' own first guess and the one
mechanism that would persist -- the note at JOS3_REST_CORE_SHIFT records that
shifting the nodes alone is steered back while moving the set points holds. At
Sund-Levander's resting spread (sd near 0.2 C) and a gain of 1 it would lift 0.32
to 0.38 against a target of 0.42 to 0.46. The gain is ASSUMED, not measured;
measuring dT_peak/dT_setpoint is a small run and must come first.

The tail is a separate matter and cuts the other way. The race-specific half, an
sd of about 0.4 C, produces real cases every year that a deterministic suite
cannot generate from population parameters at all. So even a perfect
between-runner model will under-count the tail at this condition, and closing
that needs a within-runner stochastic term, not a wider population. That is the
author's decision: it would widen every prediction interval.

Also found, and still being measured: the as-worn clothing table steps from clo
0.30 to 0.20 at exactly 18.0 C air. Boston 2019 (17.58 C) lands just below and
gets 0.30 while 2016 (18.8) and 2017 (18.9) get 0.20. In the shipped arm that
edition carries sd 0.865 and 25.2 % above 40 C against 0.333 and 1.2 % for its
neighbour 1.3 C warmer. Re-run at clo 0.20 it gives 4.6 % above 40 C and 0.00 %
on the EHS criterion. A 1.3 C difference in air temperature therefore moves this
edition's outcome by a factor five, through one lookup-table step, and 2019 is
one of the two Boston editions that carry observed cases. This is a candidate for
the Boston +56 % over-prediction. The remaining cells are still running.

## [2026-12-22b] The warm-up built, measured and found inert

Built as a population parameter: WARMUP_CORE_RISE, warmup_rise(), apply_warmup()
and a warmup_rise_c field on the participant record, defaulting to 0.0 so that
existing pickles and the three construction sites outside
generate_base_population() keep working. The offset lifts the deep nodes and
leaves the core set points alone, which is what separates a warm-up from a
different resting core.

It changes nothing. Of 400 runners at Veltmeijer's conditions, the 97 who drew a
rise above 0.4 C, averaging 0.76 C, finish 0.004 C LOWER and peak 0.000 C apart;
the field's sd of finish core and its share reaching 40 C are identical to three
figures. Within that group the correlation between the size of the rise and the
change in peak core is r = -0.02, and the largest change anywhere is +0.065 C.

Traced: a 0.760 C head start falls to 0.456, 0.199 and 0.003 over the first
three 10-minute steps -- gone within 30 to 40 minutes of a 93-minute race,
decaying with the core time constant of about 17 minutes measured yesterday. The
error signal the head start creates is what spends it.

The comment at JOS3_REST_CORE_SHIFT has said since 2026-10-23 that shifting only
the initial state does not hold. It was read before this run and the run was made
anyway, which was right, but it predicted the outcome.

And the suite is probably correct here. The plateau measurement of 2026-12-18
found the core settling at the same level across 16 C of air at a given
%VO2max, which is Nielsen and Saltin. A model whose plateau is set by relative
workload cannot also carry a starting offset to the finish.

So this morning's reading is WITHDRAWN: the missing warm-up does not account for
most of the gap between 2.8 % and 15 % reaching 40 C. It accounts for none of it.
Veltmeijer's warm-up rise is a marker rather than stored heat -- their own data
shows no difference in race speed or finish time between the hyperthermic runners
and the rest -- and the tail gap stands unexplained, with too little individual
variation in the simulated field as the first candidate. That is a question about
the population, not the thermal model.

No refit: no shipped figure moved. The flag stays off, a tested and rejected
mechanism with its measurement recorded, as COLD_SKIN_LIMIT_K is.

## [2026-12-22] Veltmeijer's cool race checked against the suite, and a claim withdrawn

The author pointed to the Veltmeijer study for what it says about initial conditions.
It turns out to be a direct check on the operating point measured the day before:
227 runners with telemetric pills over 15 km at WBGT 11, air 10.5 C, 87 % RH, against
the suite's 10 C point.

The claim of 2026-12-21 that the suite runs about 0.65 C too warm in the cool range is
WITHDRAWN. Observed finish core 39.2 +/- 0.7; the suite gives a median of 39.08 with
the cold-skin limit off and 38.68 with it on. The level is right without the limit and
half a degree too cold with it. Yesterday's figure was inferred from the limit
flattening the core-versus-temperature curve, not measured, and I reported it as
though it had been. The reversal in the shape of that curve stands as measured and
remains unexplained.

What is wrong is the spread: sd 0.34 against 0.70, and 2.8 % reaching 40 C against
15 %. A factor five on the tail, which is where cases come from.

And the initial condition the author remembered is the explanation for much of it. The
strongest predictor was not resting core, which did not differ between the hyperthermic
and other runners, but the core rise during the warm-up: 33.3 % hyperthermia above a
0.4 C rise against 9 % at or below, odds ratio 5.1, and the largest standardised
coefficient in the regression. The suite starts everyone from rest, so it belongs in
the 9 % stratum rather than against the 15 % whole-field figure. A distribution of
pre-race core offsets is a population parameter, measured rather than fitted, and it
ties to the 1.6 C skin undershoot measured in the first quarter hour on 2026-12-21: a
runner who warmed up starts warmer and undershoots less.

On the second question, wet-bulb is not the better index. Havenith et al. found the
indices omitting wind and radiation -- air temperature, heat index, apparent temperature
and wet-bulb -- predicting inconsistently, with wet-bulb among the worst, and UTCI then
WBGT best. Computed here, the wet bulb also discriminates least exactly where the Dutch
calendar sits: 1.39 K below air at Veltmeijer's conditions, and a range of only 3.40 K
over 55-95 % humidity at 6 C against 6.42 K at 32 C.

The question matters less for this suite than for anyone else, because it uses no index
as a predictor: raw meteorology goes into JOS-3 and WBGT is a label and a regression
axis. Where it does bite is that axis, and there Bandiera et al. found mean radiant
temperature associating more strongly with EHS (R2 = 0.11) than WBGT (R2 = 0.04) across
80 World Athletics races. The Falmouth slope validation runs against WBGT; repeating it
against mean radiant temperature costs only a rerun.

## [2026-12-21c] The cold-skin limit tested, and it is not the cause

First of the three candidates left standing by the arm rebuild, and the cheapest.
Issue 9 says the model core runs 0.6 to 1.3 C too high when running in cool weather,
and all five Boston editions sit at WBGT <= 18.7, so the mitigation COLD_SKIN_LIMIT_K
looked like it should carry much of the +56 %.

It does not. The Boston arm was rebuilt in full with HESTIA_COLD_SKIN_LIMIT_K=2.0, the
documented diagnostic value, everything else identical, written to a separate file.
Boston goes from +56 % to +55 % and the ehs intercept moves 0.002 log-odds, a factor
1.002 on every figure.

The reason is worth keeping. The limit works exactly as documented and only where the
skin is genuinely cold: it takes 0.57 C off the median peak core at WBGT 6.45 and
0.77 C at 5.88, and nothing at all from 16.88 upward. The three editions that carry the
calibration are bit-identical. And the two cold editions it does reach are the ones
that produce almost no cases either way, so lowering a core that was never going to
cross 40.5 C changes no outcome.

Control first, because without it the comparison would not be clean: Falmouth 2015
(WBGT 28.83) and 2018 (20.22) were rerun under the limit and came back identical to the
shipped arm, so the warm arm stands and only Boston changed.

This eliminates issue 9 as the explanation and dismisses nothing else about it: a core
that runs too warm in cool weather still matters for cool-weather events, which is most
of the Dutch calendar, and for the cooler decades of every Klimatos projection. It just
does not matter for this fit. The default remains off, which is the author's standing
decision and was not touched.

Two candidates left, and Breslow 2021 points at one: EHS at Boston is concentrated
among runners under 30 and in the first two start waves, and Boston is a qualifying
field while the arm is built from the open field of profile 1. That test needs no new
data either.

## [2026-12-21b] Both calibration arms rebuilt, and the event offset turns out to be one-sided

The author fetched the thirteen race days with weercache_vullen.py on his own
connection and sent the cache. All thirteen were verified here against the recorded
configuration -- 48 hours each, coordinates and dates matching, coastal correction
applied -- before anything was built on them.

kalibratie_armen.py then rebuilt both arms from a configuration that lives entirely in
code. Falmouth comes out at WBGT 20.20 to 28.83 over its eight editions. Boston comes
out at 6.45 / 18.70 / 16.88 / 5.88 / 17.55 for 2015-2019, which puts the two
case-bearing editions inside the 17-20 C that Breslow 2021 reports for every edition
with EHS cases, and the two cold ones below it. The old unreproducible arm had all
five below 17. Clothing now comes from the as-worn table instead of being hand-set per
edition: 0.20 throughout Falmouth, 0.20 to 0.40 across Boston, one free parameter
fewer.

Refitted with the case weighting of issue 26: ehs -8.208898 -> -8.637430 and ehe
-7.801276 -> -8.218657. Every EHS figure the suite reports falls by a factor 0.651 and
every EHE figure by 0.659. intercept_estimation.py reproduces both independently.
Golden reference regenerated: 48 of 14,749 fields moved.

The result that matters is the per-event split. It is now Falmouth -12 % and Boston
+56 %: not the symmetric offset issue 18 has described since 17 December, but a
marathon over-predicted by half. That is a different problem from the short-race
penalty of issue 23, and it points at the Boston arm's own physiology rather than at
distance -- the cold-range core bias of issue 9 (all five editions sit at WBGT <= 18.7
and COLD_SKIN_LIMIT_K is off by default), the qualifying-field composition the suite
does not represent, or the marathon pace. Two of the three cost no new data to test.

One defect found while doing it: the CSV cache preserves the timezone, so tz_localize
raised on the first run. The synthetic cache entry used to verify the read path on
20 December was timezone-naive and walked straight past the one failure mode that a
cache crossing machines actually has.

run_all_tests.py: ALL TESTS PASSED on the runner's own summary line.

## [2026-12-21] The external review's necessary points worked through

Four of the reviewer's findings, taken in the order of how much they matter. Two were
verified by measurement here before being acted on; two are documentation honesty.

**1. The fit now weights by cases, not participants (issue 26).** Implemented and
shipped. The ehs intercept moves -8.417054 -> -8.208898, so every EHS figure the suite
reports rises by a factor 1.231, and the observed target that goes with it moves from
1.019 to 1.689 per 1,000. The per-event split moves from -28 %/+22 % to -11 %/+50 %:
Boston is badly OVER-predicted rather than the symmetric offset I read into it, which
removes much of the support for the short-race-penalty reading of issue 23. The
reviewer predicted -11 %/+51 % from an approximation; the refit gives -11 %/+50 %.

Found while doing it: the cost function existed TWICE, in fit_intercepts() and again
in main(), and my first edit was refused by its own exactly-one-match assertion. main()
now calls fit_intercepts() instead of repeating the fit -- the same drift between two
copies of one calculation that the project avoids elsewhere, and it had already begun.

This is the first of two renumberings. The second comes with the arm rebuild of issue
24, since this intercept is still fitted on a Boston arm that cannot be reproduced.
Shipping a correct weighting on the arms we have was preferred to leaving a known
statistical error in place while waiting on a blocked task.

**2. Non-physiological core temperatures inside the calibration range (issue 27).**
Measured here, and worse than the review framed it: it happens at the DEFAULT clothing,
not one step outside it. At WBGT 27.9 with the clo the as-worn table itself returns,
13.0 % of the field exceeds the critical thermal maximum of 42 degC; at WBGT 31.6,
51.7 %, with a median peak of 42.06. Falmouth 2015 ran at WBGT 29.0. Values are not
clamped -- that would hide the extrapolation while still reporting a rate. Instead
buiten_geldig_bereik() grades a run (warn from 1 %, unusable from 10 %) and the event
report carries a prominent warning above the key figure. Not handled for Klimatos,
which is the larger exposure and needs a change in Klimatos_ClimateShift.py itself.

**3. The slope validation counted one degree of freedom twice (issue 16).** Verified,
and more sharply than stated: section 3 of onderzoek_helling_2026-12-16.md solves for
the weight that reproduces the observed ratio and gets W_T2 = 0.04, while issue 16
called the resulting 2.69 "unfitted". Section 9 of that same document had already
retracted the strength of the claim and the retraction never reached the entry. Issue
16 now says so. The same correction was carried into the clothing comment in
hestia_model.py, which called clo 0.20 "not a guess" on the strength of the same eight
editions.

**4. Two retractions chased into the places still repeating them.** The clo claim above,
and a sentence in onderzoek_plateau_2026-12-18.md that kept the closed-loop gain of
0.9 L/min three paragraphs above the addendum that measured 0.70.

Golden reference regenerated (one field changed, the ehs intercept).
run_all_tests.py: ALL TESTS PASSED on the runner's own summary line.

## [2026-12-20b] External review, and three of its findings verified

The author had the whole suite analysed and judged by an independent agent, which
read the repository, ran the test suite (39 scripts, green on the runner's summary
line) and reproduced the shipped intercepts, and wrote
externe_beoordeling_2026-12-20.md. Its verdict in short: good engineering and
unusually honest documentation, carrying numbers whose absolute scale is not
trustworthy to better than a factor two or three, with the broken provenance of the
Boston arm as the single biggest problem -- which is issue 24, already open.

Three of its specific claims were checkable and all three hold.

1. The event fit weights the arms by PARTICIPANTS where a rate's information goes with
   CASES: Falmouth about 174 cases over eight resolved editions against Boston's 50 as
   one pooled figure, so Boston gets 1.62x Falmouth's weight where information says
   0.29x, a factor 5.6 onto the arm that is both less informative and unreproducible.
   A genuine statistical error in code written on 2026-12-17. Recorded as issue 26; not
   corrected yet because it moves every shipped number and belongs with the arm rebuild.

2. generate_event_report.py still told organisers "Heat exhaustion (EHE) has no
   calibration of its own yet", three days after EHE got its own fitted intercept, and
   described every outcome as resting on "one reference event". Corrected: the
   paragraph now states what each endpoint actually rests on.

3. CHANGELOG.md carried a duplicated banner and header block from the two entries
   prepended above the original on 19 December. Removed.

Also relayed and worth acting on separately: the slope validation counts one degree of
freedom twice (README issue 16 still presents the cool/warm ratio as independent of the
fit, while onderzoek_helling_2026-12-16.md section 9 already retracts that), three
written retractions never reached the places repeating the claim, and the reviewer
judges the nineteen 10 km races of Breslow 2019 the decisive untried test in the
repository -- which onderzoek_causaliteit_vervolg_2026-12-18.md section 3 had already
identified.

## [2026-12-20] The weather cache made portable, so the build stops depending on a shared quota

The Open-Meteo archive API allows 10,000 requests a day per address, and
X-RateLimit-Remaining read 0.0 on both 19 and 20 December, against 23 diagnostic
fetches made here and the 13 the build needs. The address is shared in this sandbox,
so the quota is not ours to spend or to wait for: Retry-After gave 15.4 hours and no
guarantee of a free window after it.

Rather than keep retrying, the dependency is removed. The cache is now CSV plus a
small JSON for the coastal flag instead of a pickle, so it can travel between
machines, and weercache_vullen.py fetches all thirteen race days from a machine with
its own connection. With weercache/ populated, kalibratie_armen.py makes no network
request at all. The read path was verified end to end against a synthetic cache entry
before asking for the real one.

## [2026-12-19c] Correction: the test suite was not green on 17 and 18 December

Four entries below report "run_all_tests.py: ALL TESTS PASSED" for work on 17 and 18
December. That was wrong. The string was read from an individual test script's own
output; the runner's summary line said "1 test script(s) failed" on every one of those
runs. test_leefbaarheid_uren.py had been failing since 2026-12-17.

The cause was the relabel of that day: generate_klimatos_report's section 6 heading
became "Berekende kans op ambulancevervoer" and the test still asserted
"ziekenhuisopname". One stale assertion, no defect in the suite itself, and every
other script passed throughout -- but the reporting was false and the entries below
stand uncorrected as a record of that. The test is fixed and the suite is now green on
the runner's own summary line, which is the line to read.


## [2026-12-19b] The Boston calibration arm does not reproduce

Setting out to regenerate the Boston arm for the Riegel repair (issue 24), it turned
out the Open-Meteo quota was never the obstacle. With the coastal correction working,
an ERA5 hindcast of the five race days gives WBGT 6.2 / 16.5 / 18.2 / 5.6 / 18.1
against the stored 11.49 / 14.94 / 15.16 / 5.97 / 13.09: a mean deviation of 3.0 C
and a different ordering of the editions. Three locations along the course and four
averaging windows were tested and none comes close. The stored values are not the
published ones either -- Breslow 2021 reports every EHS case falling at an edition
averaging WBGT 17-20 C, and all five stored values are below 17, while the fresh
hindcast is closer to the paper than the stored arm is.

The Falmouth arm, checked the same way, reproduces to a mean deviation of 0.85 C over
its eight editions in a 10-12 h window. So the failure is specific to Boston.

The shipped ehs intercept therefore rests on an arm that cannot be reproduced from any
recorded configuration. That is a reproducibility failure in the calibration chain, and
it is independent of the Riegel question that uncovered it. Rebuilding the arm is a
first build with documented provenance rather than a rerun, it would move every
endpoint number, and the Falmouth arm would have to be regenerated alongside it.
Recorded under issue 24; no numbers changed pending a decision.

## [2026-12-19] Issue 25 repaired, and the gain it was blocking measured

hestia_populatie_ui._pop_lid set hm.CV_CEILING_FORCED = True on every call, to stop a
shared worker process from carrying a stale value. The aim was right; pinning the
value unconditionally made the flag unreachable through that path. It now travels in
the task arguments, which is exactly the convention hestia_loper_ui.taak_argumenten
already used -- the two paths having diverged is how this arose. Verified: 12 of 40
forced reductions with the flag on, 0 with it off. Regression test in
test_cv_ceiling.py section 1b, which also checks that an older four-element call still
gets the suite default.

With the switch working, the question it blocked is answered, and the answer corrects
yesterday's inference. The open-loop duration gain is 0.70 L/min of reserve per
percentage point of body-mass loss against 0.71 closed-loop: the same. The duration
factor on the rate is x1.96 open against x1.92 closed. The feedback does not damp the
gain, because the ceiling leaves the median runner untouched (peak T 39.57 against
39.59, reserve 1.17 either way) and acts only in the tail, lifting the 5th percentile
of reserve from -0.59 to -0.02. What it changes is the level: 17.9 % fewer cases at
1.10 h and 19.6 % fewer at 4.45 h, roughly uniform across durations.

So the suite's gain is directly comparable with a laboratory protocol at constant
workload, with nothing to disable first. The Radboudumc ask stands as stated on
2026-12-18 and is now unblocked.

## [2026-12-18f] The ceiling feeds back, and its switch does not switch

The author pointed out that a reserve driven to zero forces MET down, which is the
feedback the plateau result leaves out. Measured: the forced reduction fires for
43.3 % of runners over 4.45 h and 24.2 % over 1.10 h at MET option 3, with reductions
up to 2.11 MET. The 2 x 2 of this afternoon therefore fixed the target intensity and
not the realised one, so its gain of about 0.9 L/min per percentage point is a
closed-loop gain and the open-loop gain is larger.

The feedback also explains the cancellation instead of leaving it a coincidence: the
core plateaus because the workload is pulled down as the reserve falls, so the two
channels are not independent. And it breaks the graph: an edge runs from the state
back onto intensity, so do(I = i) is not implementable, only do(I_target = i). The
acyclic reading is the time-unrolled one the simulation loop already is, in which
intensity is a policy rather than a treatment.

Found while testing this: setting CV_CEILING_FORCED = False has no effect through
hestia_populatie_ui -- 12 of 40 runners get a forced reduction either way and a whole
duration contrast came back identical to three decimals. test_cv_ceiling.py controls
the same flag through run_hestia.monte_carlo_adult, so it is path-specific. Recorded
as issue 25, not yet diagnosed, and it is why the open-loop gain could not be measured
tonight.

## [2026-12-18e] The core plateaus, and the duration channel is circulatory

The author predicted that in a cool run the rectal temperature should stabilise on an
elevated plateau. It does, and checking it corrected the falsification test named
earlier the same evening.

Two runs at fixed workload over 4.45 h: at 10 C the median core settles at 39.24 by a
quarter of the way in and drifts -0.040 C over the second half; at 26 C it settles at
39.17 and drifts +0.030 C. Same relative intensity, 16 C apart in air and 14 C in
WBGT, plateau heights 0.03 C apart. That is Nielsen 1938 and Saltin & Hermansen 1966,
including the part that matters: the plateau height tracks % VO2max and not the
environment. It had never been checked here.

The consequence is that the duration channel cannot be thermal, and the 2 x 2 read by
channel confirms it: at fixed intensity, 1.10 h to 4.45 h moves peak core temperature
by +0.12 to +0.13 C and cardiac-output reserve by -0.87 to -0.91 L/min, on a fluid
loss of 1.0 to 1.3 percentage points. Intensity moves both; duration moves almost only
circulation. The two channels come out the same size in the current parameterisation,
which is why they cancel, but they rest on different physiology and can fail
separately.

README issue 23 and the previous document both named the wrong test and have been
corrected. The discriminating number is the gain, roughly 0.9 L/min of reserve per
percentage point of body-mass loss, and the Radboudumc ask becomes stroke volume or
cardiac output over time against measured fluid loss rather than core temperature.

## [2026-12-18d] Riegel repaired, report warning, and the calibration read causally

Three things the author asked for.

Riegel. Vickers & Vertosick 2016, now read in full, tested Riegel against
recreational runners' own race times and found it well calibrated at 10 km and half
marathon (p = 0.9, p = 0.3) and poorly at the marathon alone (p < 0.0001), about ten
minutes too fast for half of runners. They publish no replacement exponent, and say
why: k = 1.08 helped only slightly and still overestimated velocity for about 75 % of
runners, and their working models needed weekly training mileage as a second
predictor. So riegel_exponent() keeps 1.06 up to the half marathon, where Riegel was
confirmed, and blends in log-distance to 1.104 at the marathon, a value DERIVED here
from their median error rather than taken from the paper. Verified: 21.1 km is
identical before and after, the marathon rate falls 18.7 %, and the suite's distance
exponent falls from +0.231 to +0.067 -- most of the wrong-signed distance response of
issue 23 was this artefact, and what is left is a flat response rather than an
inverted one.

The golden reference is unchanged in all 14,749 fields, which confirms the change is
scoped to distances beyond the half marathon: the reference runs at 16.1 km.

Consequence not yet discharged: the stored Boston calibration arm was produced with
the old exponent, so the shipped ehs intercept no longer matches the code. Recorded as
issue 24 with the estimated size of the pending shift (about 0.13 log-odds). Not
corrected by estimate. Regenerating the Boston arm needs ERA5 with the coastal
correction and the Open-Meteo daily limit was exhausted.

Report. The event report now warns, where the key figure is, that the suite's net
response to course length is close to zero and that two of its outcomes at different
distances are not directly comparable. That was in the README and not in front of the
reader.

Calibration. onderzoek_causaliteit_vervolg_2026-12-18.md turns the causal reading on
the suite's own fit: the event offset is a missing edge rather than a residual, so no
per-event intercepts; the level is fitted to a marginal while the slope is tested on a
conditional; Breslow 2019's nineteen 10-km races identify the weather edge cleanly and
have never been used, and their weak slope is what the suite's non-linear risk function
predicts for a cool range; and transportability has a scope that can be written down,
which is narrower than claimed and is what the new report warning states.

## [2026-12-18c] The distance question treated causally

The author asked for the same question in Pearl's framework. Doing so dissolves
yesterday's apparent contradiction and replaces it with a sharper claim.

Identification. The published slope is not confounded by weather so much as
unidentified. There are two explanations for the -0.83 distance-WBGT association:
a back-door path D <- climate -> WBGT -> Y, which {WBGT} blocks but which only
three of eight events report, and selection on publication, Y -> S, which is
conditioning on a descendant of the outcome and which no adjustment set repairs.
Eight events cannot tell the two apart. The front-door criterion through intensity
fails as well, because D -> exposure duration -> Y runs beside it, and that failure
is the substance of the disagreement rather than a technicality.

The ladder. The published r = -0.657 is seeing; the suite's four-distance run is
do(D = d), with weather, field and ascertainment fixed by construction and no
selection at all. They are a biased rung-one estimate and an unbiased rung-two
estimate of different estimands, so the suite is not convicted of error by differing
from the literature. What it still rests on is transportability.

The experiment. Intensity and exposure duration were set independently, 2 x 2, which
no event can do. Controlled direct effect of intensity x1.65 to x1.94, of duration
x1.66 to x1.95, superadditive. Equal strength, opposite sign along the distance axis,
so the short-race and marathon cells differ by a factor 0.99 and the total effect
cancels. That is why the suite shows no distance effect, and it makes the claim
falsifiable: either the intensity channel is too weak or the duration channel too
strong, and the latter is a laboratory question.

Written up in onderzoek_causaliteit_2026-12-18.md; README issue 23 extended.

## [2026-12-18b] Two events said more honestly, and a distance test

The author pointed out that calling the ehs calibration "two events" undersells
it: it is 13 editions (Falmouth 2012-2019, Boston 2015-2019, about 220,000
participants) under conditions that vary widely, WBGT 21.5 to 29.0 at Falmouth,
across which the observed rate moves a factor 4.4 for EHS and 6.8 for EHE. That
spread is what makes the slope testable at all; what two events cannot settle is
whether the systematic difference between them belongs to the events or to the
model. Of the 13 editions only the eight at Falmouth carry a per-edition series;
Boston contributes 62 % of the participants as a single pooled figure. Wording
corrected in the README, the model, the calibration script and the event report.

He also asked whether course length correlates with the number of EHS and EHE
cases. Across eight published event series the relation is real but not
significant (log-log r = -0.657, p = 0.077), and in the three events whose papers
report a mean WBGT it cannot be separated from the weather. Run at one fixed
weather across four course lengths, the suite produces no short-race penalty at
all: its rate rises with distance (exponent +0.23 against the literature's -0.87).
That gap has the same sign as the standing event offset, which makes a missing
short-race penalty its first mechanistic candidate. Written up in
onderzoek_afstand_2026-12-18.md and recorded as issue 23.

## [2026-12-18] The first-aid endpoint marked exploratory and taken out of the key figure

Following yesterday's relabel, the author confirmed that the 150 first-aid
contacts in 35,000 at Dam tot Damloop 2024 is his own estimate and not a count
the GHOR supplied. The label said 'DtD 2024 estimate', which read as if the GHOR
had estimated it.

This is the same class of mislabelling as the ambulance figure, but worse. There
the count was sound and only the name was wrong; here there is no count. The
intercept -6.812565 is fitted so the model reproduces the estimate, so the output
says no more than the assumption, and the assumption is probably high: 4.29 per
1000 against the 2.75 per 1000 for ALL medical encounters at the same race over
2017-2019 (Sewry 2022).

Taken out of the event report's key figure, where a reader cannot tell an
assumption from a calibration, with a note under the table saying why. Relabelled
EXPLORATORY in hestia_model.py and intercept_estimation.py. The endpoint, its
intercept and the sensitivity table over 100-250 stay in the code: the mechanism
becomes usable the moment the actual count arrives. Recorded as issue 22.

Also fixed while in there: the English endpoint name still read 'hospital
admission' where the Dutch had been changed, the ehs name still said calibrated
on Boston alone, and ehe was missing from both endpoint-name maps.

## [2026-12-17l] The DtD endpoint relabelled: ambulance transport, not hospital admission

The author confirmed that the 50 cases the GHOR supplied for Dam tot Damloop 2024
are ambulance transports, not hospital admissions.

That resolves a contradiction with the published series for the same race. As an
admission rate, 1.43 per 1000 sat above the 1.20 per 1000 serious or
life-threatening encounters Sewry et al. 2022 report over 2017-2019, and an
admission is a subset of those. The 2024 edition ran at a WBGT of 21.9, warm for
September in the Netherlands but not enough to explain it. As a transport rate
there is no contradiction: not every transport is for a serious encounter and not
every serious encounter is transported.

So the calibration target is sound and only the name was wrong. Relabelled in
hestia_model.py, intercept_estimation.py, generate_event_report.py,
hestia_loper_rapport.py and generate_klimatos_report.py. The van Loenhout ERF
sections of the Klimatos report, which are about general-population heat-related
hospital admissions, are a different thing and were left alone.

The dict key stays 'hospitalisation': Klimatos uses it as COLLAPSE_ENDPOINT, both
reports and the saved results carry it, and the golden reference records it.
Recorded as issue 21.

## [2026-12-17k] intercept_estimation.py brought in line: a third 'events' basis

The divergence flagged in 2026-12-17j is closed. intercept_estimation.py now has
a third reference basis beside boston and dtd: 'events'. Endpoints naming it are
not simulated against a synthetic scenario; the script calls
kalibratie_evenementen.fit_intercepts(), which holds that fit, so the shipped
numbers and the calibration tool have one source.

Running it now reports ehs -8.417054 and ehe -7.801276, the shipped values, beside
the unchanged reference-block calibration of hospitalisation and first_aid. The
printed COLLAPSE_ENDPOINTS block covers ehe as well, with ehs and ehe expressed per
1000 since they are fitted on editions rather than on a reference event; n_obs and
n_participants in hestia_model.py were aligned with that (ehs 4.5/10,000 -> 1.019
per 1000).

Golden reference regenerated. ALL TESTS PASSED.

## [2026-12-17j] EHS recalibrated on real editions; EHE given a calibration at all

The ehs calibration basis changed from the synthetic boston reference block to
the real editions of Falmouth 2012-2019 and Boston 2015-2019, weighted by
participants: intercept -9.099201 -> -8.417054, p_obs 4.5/10,000 -> 1.019/1,000.
Falmouth now gives 1.496 per 1000 against 2.071 observed (-28 %) and Boston 0.452
against 0.370 (+22 %), where the reference block was a factor 2.73 and 1.62 low.
That resolves issue 18.

ehe became a calibrated endpoint of its own for the first time, fitted on the
heat-exhaustion series Stearns 2024 Table 2 gives per edition: intercept
-7.801276, p_obs 2.76/1,000, five of eight editions within 25 %.

Both reproducible with the new kalibratie_evenementen.py from the shipped
per-runner pickles. hospitalisation and first_aid untouched: their reference block
replays real Dam tot Damloop weather, so the synthetic-day problem never applied.

Golden reference regenerated. ALL TESTS PASSED. Written up in
kalibratie_evenementen_2026-12-17.md, including what it costs: intercept_estimation.py
still computes a reference-block ehs value and has diverged from the shipped number.

## [2026-12-17i] CLOTHING REPAIR CARRIED OUT: absorptivity 0.95 -> 0.70, intercepts recalibrated

The first code change of the day. MRT as computed for a 0.15 m black globe was
going straight into jos3_model.tr, so every simulated runner wore clothing as
absorptive as the WBGT instrument.

Added: GLOBE_ABSORPTIVITEIT = 0.95, KLEDING_ABSORPTIE = 0.70, an option list from
0.35 white to 0.90 black, and mrt_lichaam(), applied at the four places where tr
is set. MRT itself is untouched so WBGT is unchanged; night-time cooling and
sunless hours pass through unmodified.

Recalibrated at N = 5000, seed 42: ehs -9.397447 -> -9.099201, hospitalisation
-8.172071 -> -7.918707, first_aid -7.065558 -> -6.812565, with its sensitivity
table. All three shift up by 0.25 to 0.30 log-odds, the expected compensation.

Also added: KLEDING_PER_TEMPERATUUR and kleding_bij_temperatuur(), an as-worn
table, with a warning in the population interface when the chosen clothing sits
more than 0.15 clo from it.

Verification at Falmouth over eight editions: slope 1.271 -> 1.242 against 1.217
observed, r2 0.919 -> 0.915, level 0.693 -> 0.758 against 2.071. The level stays a
factor of 2.7 low, which is issue 18 and untouched here. Golden reference
regenerated: 623 of 14749 fields, this time including the physiology.
ALL TESTS PASSED.

W_T2 was NOT changed. The ridge was measured: clo 0.15 with W_T2 0.80 and clo 0.20
with W_T2 0.00 fit the observed slope equally well. The point in use was chosen on
r2 and on the Veltmeijer evidence, not determined, and the whole ridge is recorded
in reparatie_uitgevoerd_2026-12-17.md.

## [2026-12-17h] The clothing value is not wrong after all, and a repair plan

The observed WBGT slope constrains the clothing value, and it does not depend on
the intercept. Over the eight Falmouth editions the observed slope is 1.26 per
degC; the model gives 1.12 at clo 0.10, 1.27 at clo 0.20 and 1.31 at clo 0.30. The
assumed value turns out to be the one the data implies, so issue 20's first half
is answered by recording the derivation rather than changing the number.

But W_T2 = 0.1 was derived from that same slope on 16 December. Two parameters
fitted to one observable are a ridge, not a point, and adding clothing
absorptivity makes it three. Issue 20 rewritten accordingly.

What remains demonstrably wrong is the implicit absorptivity of 0.95: a neutral
0.70 lowers the Falmouth 2015 endpoint by a factor of 1.4, which is a level shift
and needs the intercepts refitted with it.

Repair plan in voorstel_reparatie_2026-12-17.md: five ordered steps, of which the
temperature-dependent default and its warning is the only one that is safe on its
own. A field count of what runners wear would turn the refit from a ridge into a
point.

## [2026-12-17g] Check: clothing is a first-order input, and the 17:00 verdict was wrong

A verdict given at 17:00 held that the clothing proposal changes no validated
output because Falmouth runners wore 0.2 clo. Measured instead of asserted, at
Falmouth 2015 (n = 500, seed 42) the EHS endpoint goes 0.463, 1.767, 5.998 per
1000 for clo 0.10, 0.20, 0.30. A factor of 13 across 0.2 clo, larger at a single
event than W_T2 was.

The whole Falmouth validation is therefore conditional on a clothing value that
nothing in the repository justifies: the 2.07 per 1000 mean, the WBGT slope, the
r2 of 0.925 and the three-layer comparison were all computed at clo 0.2.

Colour, applied through the proposed MRT_lichaam scaling in the Data Engine, moves
the endpoint from 1.643 (black) to 0.768 (white), a factor of 2.1 and 0.65 degC of
core temperature, against the under 0.2 degC estimated from bare JOS-3. The suite
as it stands feeds the black-globe MRT to tr, so every simulated runner wears
clothing of absorptivity 0.95 -- the worst case, not a neutral one.

Recorded as issue 20 and in voorstel_kleding_2026-12-17.md section 5.

## [2026-12-17f] Clothing recomputed through the suite's own engine, and a proposal

Still a proposal; nothing was changed.

Entry 2026-12-17e used bare JOS-3 with MRT equal to air temperature, which is a
night race, and a model that does not drip sweat. Rerun through the suite's own
engine with and without sun: MRT runs 29 to 37 degC above air temperature in sun,
the usable clothing window is far narrower than bare JOS-3 suggested, and beyond
the optimum the core runs away (22 degC in sun: 39.11 at 0.05 clo, 41.78 at 0.40,
44.97 at 0.80).

Fluid loss cannot serve as an objective across the clothing range: it is flat or
falling because the runaway cases are past any survivable state. The ceiling rate
is monotone throughout and is the better secondary signal.

The optimum itself barely moves with sun: 0.40 clo at 10 degC, 0.05 at 22 and 30
degC, with and without. The suite's fixed 0.2 is close to right between 10 and 22
degC and wrong at both ends.

Proposal written up in voorstel_kleding_2026-12-17.md: two separate switches
(advice as output, simulation source defaulting to as-worn), a three-stage advice
with a survivable band and a hypothermia guard and no invented weights, and one
new constant KLEDING_ABSORPTIE feeding a body-level radiant temperature so that
MRT and WBGT stay untouched.

## [2026-12-17e] Clothing optimum, and the objective function it needs

Investigation only; nothing was changed.

An optimal clo exists as an interior minimum and depends on air temperature,
metabolic rate and wind. Against the fixed 0.2 clo the gain reaches -1.39 degC at
MET 14 and 2 degC. Below MET 8 the objective "minimise core temperature" gives
dangerous answers (0.05 clo at 2 degC while walking), so it has to be two-sided.

Humidity does not move the optimum but it governs the penalty for over-dressing:
at 22 degC the gap between 0.05 and 0.6 clo is 0.90 degC at RH 30 and 3.14 degC at
RH 90. An earlier claim in this session that humidity has no effect reported only
the position of the minimum and was misleading.

Mean radiant temperature acts on fluid loss, not core temperature: 25 degC of
extra MRT moves the core 0.19 degC at 22 degC air but fluid loss from 2.87 to 3.80
L over four hours. Dry loss collapses by 164 W and evaporation rises by the same.

Clothing colour is absent from the suite entirely; ABSORPTIVITY = 0.95 belongs to
the WBGT globe. Approximated as a scaling of the solar part of MRT, black against
white is worth about 0.45 L over a marathon and under 0.2 degC of core
temperature.

Written up in onderzoek_kleding_2026-12-17.md.

## [2026-12-17d] Correction: it is the clothing, not JOS-3, and the two-event test survives

Entry 2026-12-17c concluded the cold-end inversion is upstream in JOS-3. That is
wrong. Repeating the sweep across clothing values shows it is conditional on the
clo value: at 2 degC the core is 39.35 degC in 0.2 clo and 38.25 degC in 0.8 clo,
with chest skin at 18.05 against 32.68 degC. JOS-3's control law responds to cold
skin and does so correctly; the fault was the input.

The defect that remains is the suite's: CLO_OPTIONS_ADULT offers 0.1 to 1.0 clo,
the interface defaults to 0.2 (summer), and nothing adapts it to the event
temperature or warns for a cold event. Issue 19 rewritten accordingly.

The Boston editions were rerun at clo 0.5. With the defensible assignment -- 0.2
for 2015 to 2017 and 2019, 0.5 only for the cold wet 2018 edition -- the Boston
intercept moves from -8.299 to -8.580, a factor of 1.3 from Falmouth. W_T2 = 0.1
survives. But a uniform 0.5 clo moves it by a factor of 15, so the exact
three-decimal agreement reported on 16 December was partly luck and the strength
claimed for that test does not stand. Recorded in
onderzoek_helling_2026-12-16.md section 9.

## [2026-12-17c] Core temperature runs the wrong way below about 14 degC, and it is upstream

Investigation only; nothing was changed.

A controlled sweep at fixed pace and fixed clothing shows the modelled core
temperature is U-shaped in air temperature with a minimum at 14 to 18 degC: 39.95
degC at 2 degC against 38.95 degC at 14 degC. Pacing is not the cause (MET constant).

Bare pythermalcomfort JOS3 at par 9 reproduces the cold-end inversion without any
suite code, so it is upstream. The heat balance closes at every temperature
(residual 0.0 W); the cause is the core-to-skin pathway, with mean skin
temperature at 23.1 degC in 2 degC air. At par 6 the bare model behaves correctly,
so the inversion appears only at high metabolic rate, outside JOS-3's envelope.

Consequence: every Boston figure in this repository is affected, the intercept
calibration of issue 18 included. Falmouth, at 20 to 29 degC, is not.

Written up in onderzoek_koude_2026-12-17.md, with the one thing that could not be
settled: whether 23 degC mean skin temperature during hard running in the cold is
realistic.

## [2026-12-17b] Boston test: the three-layer proposal is not confirmed

The refutation test named the same day was run. The conversion factor does not
transfer: 12.0 at Falmouth against 22.9 at Boston. The ceiling event barely
tracks the weather at Boston (r = +0.29 against +0.88 at Falmouth) because over a
four-hour marathon it is reached through duration and dehydration instead.

A larger problem surfaced: the suite's Boston WBGT hindcast (5.5 to 15.1, mean
11.9) disagrees with Brillhart 2025 (mean 14) and with Breslow 2021 (17 to 20).
The published sources also disagree with each other. Until that is settled no
Boston comparison carries weight, the intercept calibration of issue 18 included.

Recorded in voorstel_drielagen_2026-12-17.md section 9.

## [2026-12-17] Three-layer proposal: the ceiling event outperforms the risk function

Measurement and proposal only; nothing in the model was changed.

All eight Falmouth editions were re-run at n = 1000 keeping every runner's full
trajectory, and the per-edition observed EHS and heat-exhaustion counts were
obtained from Stearns et al. 2024 Table 2, matching the simulated window.

The cardiovascular-ceiling event the suite already computes predicts observed
total heat illness with r2 = 0.925 (0.939 on the log scale) using no weights and
no intercept; the full risk function reaches 0.898. A fixed conversion factor of
9.8 gives a median absolute error of 17 % over the eight editions.

The severity split is condition independent: heat stroke is 0.446 +/- 0.073 of
all heat illness with no WBGT relation. The exclusive-band idea proposed earlier
the same day, splitting on core temperature at the ceiling, is refuted: it swings
the ratio by a factor of 20 to 30 where the observation is flat.

Written up with the proposal, the refutation and the limits in
voorstel_drielagen_2026-12-17.md. Trajectory data in falmouth_banen_2026-12-17.pkl.

## [2026-12-16c] Traced why the EHS intercept is a factor of three low on both real events

Measurement only; nothing in the model was changed.

Under the shipped `ehs` intercept both tested events come out a factor of three
low: Boston 0.150 against 0.45 observed, Falmouth 0.693 against 2.07. Each event
on its own demands -8.299; the shipped value is -9.397.

Rerunning the real Boston editions with the reference block's own field
(0.30 / 0.35) splits the 1.098 log-odds gap: 0.078 from the field assumption,
1.020 from the weather. `REF_CONDITIONS_BOSTON` assumes a dry bulb rising
18 -> 22 degC while the 2017 edition it names ran at 16.5 degC with a WBGT of
15.2, and all five editions behind the 4.5 / 10,000 target were cooler than the
block. A warmer reference forces the intercept down.

`hospitalisation` and `first_aid` are unaffected: their `dtd` block replays a
real weather file rather than a synthetic ramp.

Written up in onderzoek_intercept_2026-12-16.md, with the arguments for and
against recalibrating on the real editions. The decision is the author's.

## [2026-12-16b] Checked whether the Falmouth test ran with the ERA5 coastal correction

It did not, and the answer matters because Falmouth is on the open coast. All
eight years of the W_T2 investigation were run on uncorrected ERA5: the
neighbour-cell fetches the correction needs hit Open-Meteo's daily request
limit. A rerun got three of the eight years corrected before the limit closed
again; the correction adds about +0.5 degC at race hours and raises the
modelled rate by 2 to 7 per cent.

The calibrated intercepts are unaffected. `ehs` is fitted on the `boston`
reference block, which holds scalar conditions and no ERA5 data;
`hospitalisation` and `first_aid` are fitted on the Dam tot Damloop 2024
hindcast file, which reports 0 of 48 hours corrected (Amsterdam is classified
inland). W_T2 = 0.1 and the three new intercepts stand unchanged.

Recorded in onderzoek_helling_2026-12-16.md section 8, together with a separate
gap the rerun made visible: under the shipped `ehs` intercept the eight
Falmouth years average 0.693 per 1000 against 2.07 observed.

## [2026-12-16] W_T2 lowered from 4.0 to 0.1, and the whole suite recalibrated

Author's decision, after the first out-of-sample test of the suite.

**The finding.** The Falmouth Road Race (11.3 km, Massachusetts, August) was
simulated for 2012-2019 with ERA5 weather per race day and 2000 runners a year.
Observed: 2.07 heat strokes per 1000 over those years
(doi:10.4085/1062-6050-0065.23), with a cool/warm contrast of about 2.6 and an
essentially linear relation to WBGT (doi:10.4085/1062-6050-49.3.26). The model
gave a factor of 44.6 between the cool and the warm half, multiplying the risk
by 2.27 per degree of WBGT where the observation implies 1.13 to 1.31. Six of
eight years came out at 0.06-0.65 per 1000 and two at 17 and 33.

**The cause.** Decomposing the score showed 87% of the rise came from the two
temperature terms, and essentially all of it from one: W_T2 = 4.0 above a core
of 40.5 C. Holding the physiology fixed and varying only that weight gave
cool/warm ratios of 77 (4.0), 12 (2.0), 5.0 (1.0), 3.4 (0.5) and 2.5 (0.0).
Neither JOS-3 (core rises 0.21 C per degree of WBGT, physiologically ordinary)
nor the pacing loop (slowing of 1.3% to 3.9%, in line with Ely et al. 2007,
doi:10.1249/mss.0b013e31802d3aba) was responsible. Making the score conjunctive
without touching W_T2 still left the slope about twice too steep, which
corrects the first diagnosis of 2026-12-15.

**The decisive test.** Boston 2015-2019 was simulated too. At W_T2 = 4.0 the two
events demand intercepts 4.57 log-odds apart, a factor of 97; at 0.10 a single
intercept covers both, and the cool/warm ratio - which played no part in the fit
- comes out at 2.69 against 2.6 observed, with a linear fit of r2 = 0.81 against
0.90. Two levels and one slope from three independent observations, satisfied by
one two-parameter function.

**Literature.** A core temperature above 40.5 C is common in healthy finishers:
15% of 227 recreational runners in a 15-km race at WBGT 11 C finished at or
above 40 C with no heat illness and with race times no different from the rest
(Veltmeijer et al. 2015, doi:10.1016/j.jsams.2014.04.007), and 41.2 C has been
recorded without clinical signs of severe coagulation (Veltmeijer et al. 2017,
doi:10.1016/j.jsams.2016.01.007). Known issue 6 already cited the first of these
for the thermal tail; it bears on the risk weighting as well.

**Changes.**
- `W_T2` 4.0 -> 0.1. The four Z-weights were promoted from locals in
  `run_monte_carlo_adult` to module constants (`W_T1`, `W_T2`, `W_C`, `W_D`,
  `Z_WEIGHTS`), so a weight this consequential is testable and visible.
  W_T1, W_C and W_D are unchanged and remain expert judgement.
- Recalibrated, N=5000 (Boston seed 42, DtD seeds 42/43): ehs -9.397447 (was
  -11.131427), hospitalisation -8.172071 (was -10.832318), first_aid -7.065558
  (was -9.342792), and the first_aid sensitivity table with it.
  `EAC_LN_K` is unchanged at 3.913960: the EAC endpoint does not use the
  collapse score, which the golden diff confirms (eac_kans identical).
- Golden reference regenerated: 48 of 14749 fields changed, all of them the
  collapse probability.
- `test_cv_ceiling.py` unaffected; `test_plausibility_2026_10_14.py` extended
  with the new intercepts and a check on `Z_WEIGHTS`.
- README known issue 16 added; TECHNICAL_REFERENCE 4.4 rewritten: the shape of
  the dose-response is no longer untested, but rests on two events.

**What this does not settle.** Two events are two events, and 0.1 is derived
from them rather than proven by them. Absolute rates away from the calibration
point remain provisional, and the clinical weighting of temperature against
circulation still needs the Radboudumc data. Also noted: the Boston reference
scenario (4h, 18-22 C) is warmer than the actual 2015-2019 race days (WBGT 5.5
to 15.1), so the calibrated intercept and the intercept derived from the real
race days are not the same number.

## [2026-12-15f] The other reports: name the outcome, and the small sample in Klimatos

Author's decision, after checking all six report generators for the problem
fixed in the event report (a probability with no statement of what it is a
probability of).

**Klimatos report.** Section 6 was "Collapse-risico" with a column "per
1.000" that never said per 1000 of what, nor which endpoint; Klimatos runs on
`COLLAPSE_ENDPOINT = "hospitalisation"`, which no reader could know. It is now
"Berekende kans op ziekenhuisopname" (it follows the endpoint), with the
outcome in the opening sentence and in the column header.
The ratio column was moved in front of the absolute one, with a note to read
the ratio and not the standalone number: the absolute value rests on
`EHS_ENSEMBLE_N` x (2 x `EVENT_DAY_WINDOW` + 1) = 5 x 7 = 35 participant
draws, while the bootstrap of 2026-12-15d showed ±24% at 1000. The ratio is a
fair comparison because the seed is `42 + off` with no year term, so every
year is run with the same simulated participants in different weather. `meta`
now carries `collapse_endpoint`, `collapse_n` and `collapse_n_uitleg` so the
report can state this.
The comment at `EHS_ENSEMBLE_N` ("invariant to ensemble size and seed") holds
for the epidemiological EHS evolution in section 5, not for this collapse
column, which was added later; whether to raise n for it is a separate
decision (runtime in every Klimatos run).
Section 7 was "EHE / klinisch criterium"; "klinisch" became EHS across the
suite on 2026-12-15. Its thresholds were formulas ("T_rect>=40,5 EN COr<=0")
and are now words. The margin is measured to a reserve of 0 L/min while the
criterion allows 0.05 L/min; all three copies of the margin function use 0.0,
so the numbers are unchanged and a sentence now states the difference.
"Dichtstbijzijnde waargenomen combinatie" became "gesimuleerde", as in the
event report.

**Personal runner report.** "Collapsekans (model)" and "Collapsekans per
1000" / "(fractie)" now name the endpoint ("Kans op een hitteberoerte"),
following `ACTIVE_ENDPOINT`. The criterion rows were formulas and are now
words ("Grens hitteberoerte (EHS): kern boven 40,5 °C én het hart op zijn
limiet, op hetzelfde moment"); likewise the Roberts and TCF rows.

**Work report.** The line listing what is not modelled said "een EHS-kans"
without saying why; it now states that the probability exists in the runners'
event report but is calibrated on running events, and that no such
calibration exists for a working day.

**PYROX report.** Checked, nothing to change: it reports a load index
(Piekbelasting, Waarschuwing, Gevaar, Noodgeval), not a probability per
participant, and its labels are already plain.

**Clinic report.** Left alone: a validation document comparing model with
measurement, for a different reader, with no probability per participant.

Tests extended: `test_loper.py` (the outcome is named, no bare "Collapsekans",
criteria in words) and `test_leefbaarheid_uren.py` (section 6 names the
outcome, ratio column first, small-sample warning, EHS instead of "klinisch").
No numbers changed anywhere.

## [2026-12-15e] Section 5 and the risk charts say which outcome the probability is about

Author's decision: an outsider could not see what "berekende kans" was a
probability of. Section 5 now names the chosen endpoint in its heading
("Berekende kans op hitteberoerte, per deelnemer"), in the opening sentence,
and in every row of the table ("Gemiddelde kans op een hitteberoerte"). It
closes with what such a number means in people: a probability of 0.2% is two
expected cases in 1000 such participants, and says little about one person.
The same name now appears on the axes, colour bar and titles of the risk
charts (4, 5 and 6); charts 5 and 6 read it from the `collapse_endpoint`
column, which they already carried. No numbers changed.

## [2026-12-15d] Sampling margin of the key figure, and larger default runs

Author's decision, after a six-seed test showed that the key figure is not
steady at n=1000. Dam tot Damloop at 14:00, seeds 42–47, 1000 participants:
expected heat strokes per 1000 came out as 2.05 / 1.85 / 1.71 / 0.88 / 2.17 /
2.17 before the body-size fix and 1.63 / 1.54 / 0.56 / 0.97 / 2.17 / 1.26
after it — a factor 2.5 and 3.9 between lowest and highest. The body-size fix
(2026-12-15c) did reduce the concentration (highest participant's share of the
summed probability 31% → 25% on average, highest individual chance 57% → 36%,
bootstrap spread within one population 39% → 24%), but the spread across seeds
is unchanged in absolute terms (sd 0.49 → 0.56 per 1000, six seeds): at this
population size one or two expected cases simply cannot be a steady number.

- `run_monte_carlo_adult` now also reports, per endpoint in
  `stats['endpoints_per_1000']`, a bootstrap over the participants of that run
  (`BOOTSTRAP_N` = 2000 resamples, fixed `BOOTSTRAP_SEED`): `steek_lo`,
  `steek_hi` (90%), `steek_sd` and `n_deelnemers`. This is a different kind of
  uncertainty from the lo/hi range (a fixed ±0.5 log-odds sensitivity of the
  calibration) and is reported beside it, never merged with it.
- Event report: a column "Steekproefmarge (90%)" in the key-figure table, a
  paragraph "Hoeveel deelnemers?" that says what the margin belongs to, and a
  warning when the run has fewer than `STEEKPROEF_MIN_N` (4000) participants.
- Population window: the margin is on the tiles, the plain explanation says it
  is separate from the range, and the same warning appears below 4000.
- Default participant numbers raised (`SNEL_N` 100 → 1000, `VOLLEDIG_N` 1000 →
  5000), so a full run matches the calibration population size. Required
  sampling precision for the key figure, by bootstrap: 1000 participants ±24%,
  4000 ±12%, 16000 ±6%.
- `test_cv_ceiling.py`, `test_plausibility_2026_10_14.py` extended.

## [2026-12-15c] Body size and VO2max: fat-free-mass scaling and a BMI-fitness link

Author's decision, after the independent review asked why one simulated
runner carried a third of the calibrated heat-stroke expectation.

**The error.** Relative VO2max (mL/kg/min) was drawn independently of body
weight and then multiplied by weight, so absolute VO2max grew in proportion
to body mass: 20% heavier meant 20% more aerobic capacity at the same
fitness. The DtD test run (n=1000, 14:00) therefore contained heavy, very
fast runners — the top case 84.7 kg with VO2max 78, i.e. 6.6 L/min at a
3:22/km pace — whose heat production drove the tail of the risk.

**The fix** (TECHNICAL_REFERENCE 4.6.2a; runners only, walkers unchanged).
Step 1 `BODY_SIZE_VO2`: the drawn VO2max is read as the value for a
reference body of the same age and sex and rescaled with
`body_size_vo2_factor()` as (FFM/FFM_ref)^0.90 × (W_ref/W), fat % from BMI,
age and sex. Sources: Lolli et al. 2017 Sports Med 47:1405
(doi:10.1007/s40279-016-0655-1, meta-analysis n=6514, fat-free-mass exponent
0.90, 95% CL 0.83–0.96); Takken et al. 2022 (doi:10.1007/s42978-021-00143-z,
LowLands registry n=8470: BMI adds nothing to age, height and sex);
Deurenberg et al. 1991 Br J Nutr 65:105 (doi:10.1079/bjn19910073, fat %).
Step 2 `BMI_FITNESS_RHO` (−0.15 men, −0.45 women): fitter runners draw a
lower BMI, tuned to an overall r(BMI, VO2max per kg) of −0.31 / −0.48, as
reported by Ehrman et al. 2013 Nutr J 12:12 (doi:10.1186/1475-2891-12-12).
Step 2 rests on weaker evidence (general population, estimated VO2max) and
is marked as the author's assumption.

**Effect** (n=5000, DtD): medians unchanged; r(BMI, VO2max per kg) 0.0 →
−0.31 (men) / −0.48 (women); highest absolute VO2max 6.76 → 6.30 L/min;
oxygen uptake at race pace above 4.5 L/min in 34 → 16 men; men with VO2max
> 65 and weight > 75 kg 58 → 33.

**Recalibrated** (N=5000; Boston seed 42, DtD seeds 42/43):
ehs −11.131427 (was −10.844525), hospitalisation −10.832318 (was
−10.425385), first_aid −9.342792 (was −9.028366), EAC_LN_K 3.913960 (was
3.912308); the first_aid sensitivity table was re-run with it. Calibration
population P50 peak T_rect: Boston 39.47, DtD 39.68/39.65 °C.

**Risk is less concentrated.** DtD test run (n=1000, 14:00, seed 42): the
single highest participant carried 35% of the summed collapse probability
before and 18% after; the ten highest 76% → 59%; highest individual chance
72% → 29%. Expected per 1000: heat stroke 2.05 → 1.63, hospital admission
2.72 → 2.13, first aid 6.89 → 7.25. Raw counts EHS 32 → 26, EHE 68 → 66.
The seed sensitivity of the key figure, which the review also raised, is not
resolved by this and still needs a multi-seed run.

Golden reference regenerated: engine_df, engine_stats and engine_trace0
change because the sampled population itself changes, and in loper_per_run
p_collapse and eac_kans because of the new intercepts; the weather
pipelines, Klimatos, HEAT-Lim, radiation, PYROX and clinic entries are
identical. In `test_cv_ceiling.py` the three test runners were reselected
from the same population (82, 531, 976; were 731, 813, 279): at the old
indices other people are now drawn and one of them no longer reached the
ceiling. The mechanism under test is unchanged.

## [2026-12-15b] Event report: stopped share removed

Author's decision. The report row "Gestopt wegens uitputting" always showed 0%.
Cause: in the heart-rate based Borg path the training modifier scales the whole
6–20 value, so a person's maximum is 20 x (1 - 0.15 x training factor); at
training factor 0.5 that is 18.5, below the stop threshold of 19.5. Above a
training factor of about 0.17 nobody can stop. A test run without the modifier
(300 participants, DtD 2024 at 14:00) gave 14% stopped and an EHS expectation
of 0.25 instead of 2.05 per 1000, so changing the stop model shifts the
calibration and needs a reference (actual dropouts). Until then the row is removed
from the report and the "% gestopt" line from plot 1. The model itself is unchanged;
the population window keeps its existing warning and the CSV export keeps the value
for model checks.

## [2026-12-15] Reports: "model report" instead of "fact report"

Author's decision. The word "feitenrapport" and the line "bevat uitsluitend
feitelijke, door het model berekende waarden" suggested a certainty and accuracy
the model cannot deliver. The badge now reads MODELRAPPORT, and the opening line
of the HESTIA, PYROX and Klimatos reports says plainly that these are model
calculations, not measurements, with a wide uncertainty, meant for comparing
situations and not as a prediction of actual numbers. The advisory report refers
to "modelrapporten". No calculations changed.

## [2026-12-14b] Charts and report texts in plain Dutch

- All HESTIA charts (population, individual, pediatric) now have Dutch titles,
  axis labels and legends (English via `THERMOPOULOS_TAAL`). Captions under the
  charts in the report are rewritten in plain language.
- Plot 5 (peak core temperature against lowest cardiac reserve) redesigned in the
  same style as the scatter in the population window: warm/hot bands, a grey strip
  for "heart at its limit", colour = calculated chance per participant. The two
  long text boxes are gone.
- Fixed: the plot 7 title said 10 min after the finish; the active post-finish
  model (JOS-3) uses 30 min. Removed the vertical "finish" lines in plots 8–11,
  which showed only the finish of the first participant drawn. Plot 11 legend now
  shows age and sex, like the other cohort plots.
- Report sections 1–5 in plain language (e.g. "Hoogste kerntemperatuur, 90% van
  de deelnemers tussen", "Krappe hartreserve", "Berekende kans per deelnemer").
  Weather rows without data are left out instead of showing "n.b." three times.
  The endpoint's source, target and intercept moved to appendix B6.
- Fixed: finish times could show as "1:60" (rounding of minutes); now rounded
  before splitting into hours and minutes.
- "Klinische drempel" renamed to "EHS-drempel" in the report appendix and in the
  runner window, matching the EHE/EHS naming used everywhere else.

## [2026-12-14] Event report and population window: calibrated expectations as the key figure

- **Author's decision:** the key figure is now the calibrated expectation per
  1,000 participants for each endpoint (heat stroke / EHS, hospital
  admission, first-aid contact, collapse after the finish / EAC), with the
  range (intercept ± 0.5) and in plain language what each is and what it is
  calibrated on. The raw criterion counts (EHS/EHE), which are not tuned to
  observed numbers and come out 10–20× higher, moved to a technical appendix.
  Heat exhaustion (EHE) has no calibration of its own; first-aid contact is
  the closest, but also counts other incidents (said in the report).
- **Model:** `run_monte_carlo_adult` adds `stats['endpoints_per_1000']`: every
  calibrated endpoint on the same per-participant score (only the intercept
  differs, so the endpoints move in a fixed proportion).
- **Report (`generate_event_report.py`):** new key figure; main text sections
  1–5 plus charts (6); technical appendix B1 (raw counts, Falmouth,
  dose–response, margins), B2 post-finish, B3 dose, B4 tail group, B5
  one-sided profiles, B6 provenance; cross-references renumbered. Location
  now with province and country (a report had been made for Amsterdam, New
  York, by a wrong choice in the place list). The same-year note now says
  that only under the calibration conditions the model returns the observed
  number by construction (DtD 2024 was calibrated at an 11:30 start; a 14:00
  run gives more).
- **Window (`hestia_populatie_ui.py`):** header line "Expected per 1000: heat
  stroke · hospital · first aid"; tiles show the calibrated expectations
  (the > 42 °C tile only when it occurs); raw counts in the text, labelled
  "for model checking". Scatter plot redesigned: zones "warm" and "hot", a
  grey strip "heart at its limit", the criteria as the corners where they
  meet, with the number of participants; the "closest to threshold" circles
  are gone (margin analysis stays in appendix B1).
- **`report_to_docx.py`:** '> ' quote lines were printed with the marker;
  now ordinary paragraphs.
- Checks added to `test_plausibility_2026_10_14.py`.

## [2026-12-12] Fixes from the independent review (bugs 1–4)

1. **Drinking advice, coverage:** the report said the limits were met "in X %
   of the runs" with the advice, but X was the share of runs that could pass
   with their OWN schedule. Every run is now rerun with the advised schedule
   (median per half hour) and that share is reported (`fractie_advies_ok`),
   next to the share feasible with an own schedule. Sahara stage 2: advice
   3.7 L unchanged; covered by the advice itself 43 % of the runs, feasible
   with an own schedule 93 %. Synthetic tests: 50 % against 100 %.
2. **Drinking advice, search:** when the fast check failed at maximum
   drinking but the JOS-3 rerun passed, the run kept f = 1 (drink the whole
   sweat loss). It now bisects with reruns between 0 and 1.
3. **Report text:** an f-string prefix was missing (the reader saw
   `{_k(...)}`), and a leftover of the dropped quantile method ("het gekozen
   niveau") is gone.
4. **`toets_hartslag_herstel.py`:** it took the VO2max of the first
   `hartslag()` call (entered → Garmin → HESTIA); it now uses the source the
   report uses (entered → HESTIA → Garmin → population).

Tests added to `test_drink_advies.py` (no literal braces, no "gekozen
niveau", coverage of the advice reported).

## [2026-12-12] Heart-rate recovery with two time constants (FIT/clinic reconstruction; exploratory)

- **Found:** the reconstruction fed the MET per minute to the cardiovascular
  module without lag, so the model heart rate fell to rest at every stop.
  Sahara (3 days, 12 stops): watch ~94–97 /min in pauses, model ~60.
- **Author's request:** a proposal with two time constants, set for now on
  one runner and to be checked when more FIT files arrive.
- **Version 1** (slow branch always active) also removed the ~10 /min
  under-estimate while moving, because it held the peaks of a varying pace;
  that under-estimate is a useful diagnostic. **Version 2** (author's idea):
  while moving a symmetric lag (1.5 min); only after a stop 30 % falls with
  10 min and 70 % with 120 min, starting from the level just before the stop.
  Heart rate only; CO_reserve unchanged. Mean absolute error 25 / 19 / 18 →
  16 / 11 / 10 /min; pauses −43 / −36 / −28 → −7 / +3 / −5; while moving
  unchanged. tau_fast is poorly determined (3–15 min nearly equal). Details
  TECHNICAL_REFERENCE §4.6.5.1, README Known issue 2.
- **New:** `toets_hartslag_herstel.py` (estimate per FIT file and median,
  plus the bias while moving, VO2max, load as % VO2max, longest stop, and
  from 4 runners the Spearman correlation with VO2max and % VO2max), `test_hartslag_herstel.py`; the FIT report
  states the setting is exploratory and single-person. Golden reference:
  only the clinic heart rate changed.

## [2026-12-12] Net fluid deficit acts on JOS-3 thermoregulation

- **Author's decision** (research doc "Vochttekort en kerntemperatuur:
  onderbouwing voor HESTIA", points 1–6 accepted): the net deficit (sweat −
  drinking) now shifts the JOS-3 core thresholds for sweating and skin
  vasodilation by 0.06 °C per % above 1 % (cap 5 %) and lowers sweat
  sensitivity by 6 % per %, scaled from 0 at a mean skin of 28 °C to full at
  34 °C. Literature values (Montain & Coyle 1992; Montain et al. 1995, 1998;
  Kenefick et al. 2010), not fitted. Details TECHNICAL_REFERENCE §4.1.4.
- **Where:** `jos3_leeftijd.py` (wraps the evaporation and skin-blood-flow
  functions; shivering untouched); engines call `set_deficit()` each step
  (event engine, finish zone, child path, work mode, clinic/FIT
  reconstruction); `maak_jos3()` resets it. `DEHYD_ENABLED = False` restores
  the previous results bit-identically. New test `test_jos3_vochttekort.py`.
- **Drinking advice:** drinking now also lowers the core, so schedules are
  checked by rerunning JOS-3 with the schedule; "not feasible because of the
  core" now means: even with the most drinking allowed. The report shows the
  core with and without the advice.
- **Found:** the realised effect is smaller than the literature value: about
  0.08 °C per % above 1 % in moderate warmth, and only 0.02–0.03 °C per % in
  hot conditions, where the model skin is at maximum wettedness and a shifted
  threshold changes little. The literature finds the effect largest in the
  heat. Recorded as README Known issue 15, not tuned. Daan's Sahara days
  (central run): core +0.07 / +0.06 / 0.00 °C, lowest reserve −0.13 / −0.14 /
  −0.04 L/min. The research doc had estimated +0.2 to +0.4 °C; that estimate
  was too high.
- **Golden reference and intercepts:** regenerated / recalibrated
  (§4.4.6); only HESTIA-based entries changed (weather pipelines, Klimatos
  weather processing and PYROX identical). Not rerun: the Klimatos
  EHS-evolution analysis, which calls the HESTIA engine and so shifts with
  the coupling (most in long exposures with deficits above 1 %).
- **Fixed:** `intercept_estimation.py` stopped with an EOFError at its final
  bootstrap question when run without a terminal, before writing its JSON;
  it now skips the question then.

## [2026-12-12] Drinking advice in advance (new window)

- **Author's request:** for a runner who enters body data, a GPX, start time
  and expected speed, estimate the minimum drinking spread over the course
  that keeps CO_reserve > 0, heart rate < max and T_rect < 40.5 °C, given the
  weather along the course. Author's decisions: VO2max usually unavailable
  (population value), heart rate as a warning, advice per half hour.
- **New:** `drink_advies.py`, `drink_advies_ui.py` (seventh start-screen card),
  `test_drink_advies.py`; details TECHNICAL_REFERENCE §4.6.6.
- **Added during the build:** a guideline limit on the net fluid deficit
  (2 %, ACSM; adjustable or off), because without it the model allowed a 7 h
  desert stage with no drinking; and the advice as a median with a range for
  low and high sweaters, because one number that covers 90 % of the runs is
  already more than a low sweater loses (risk of hyponatraemia). Both are
  stated in the report.
- The forecast endpoint could not be reached from the development
  environment; the archive path and the "weather of" path are tested, the
  forecast path on the author's PC.

## [2026-12-11] FIT · route: the route on a real map

- **Author's request:** a real map with the route in the reports, and in the
  summary the whole course with the stage points.
- **New `kaart_tegels.py`:** fetches map tiles (default OpenStreetMap;
  option OpenTopoMap) for the area of the route, stitches them and returns an
  image in Web-Mercator metres; tiles are cached in `kaart_cache` next to the
  output, at most 64 tiles per map, with a recognisable User-Agent and the
  attribution "© OpenStreetMap-bijdragers" on every map (OSM tile policy:
  light, non-commercial use). Without internet the map falls back to a plain
  background with a note; nothing else fails.
- **Day report:** the route on the map directly under "In het kort",
  coloured by WBGT, start (green) and finish (red), full hours marked, scale
  bar. Also a tab "Kaart" in the window.
- **Overview report:** the whole course in the summary, one colour per stage,
  stage points S1, F1/S2 … (a finish and the next start within 2 km merge),
  total distance, and per stage start and finish time and position.
- Tile maths tested (a point lands at the right fraction of its tile), the
  fallback and the cache too (`test_fit_route.py`). Real tiles could not be
  fetched in the development environment (map servers blocked there), so the
  first run with real tiles is on the author's PC.

## [2026-12-11] FIT · route: the repeated runs explained in the report

- **Author's question:** does the report say that the model runs the same
  runner several times to absorb chance? It said so in one short sentence
  only. Chapter 4 now explains in plain words that the same runner, route and
  pace are run N times with small random shifts in local air temperature
  (SD 1 °C), humidity (5 %-points), sun/shade, wind direction, extra clothing
  at rest and sweat rate; what the central run and the 95 % band mean; what is
  not varied (the runner, the measured speed, the stated drinking); that heart
  rate, cardiac reserve and net deficit come from the central run; and the
  95 % range of sweat loss over the runs. The summary and the multi-day
  overview point to it. No calculation changed.

## [2026-12-11] FIT · route: summary, heat zones, sweat versus drinking, multi-day overview

- **Author's request** (four additions to the reports):
  1. "In het kort" on the first page: six factual lines (stage, heat, body
     according to the model, fluid, heart rate, what was measured and what
     computed).
  2. Time in heat: minutes per WBGT flag (ACSM road races, Armstrong et al.
     2007: green < 18, yellow 18–23, red 23–28, black >= 28 °C, black as
     elsewhere in the suite) and per model core zone (< 38, 38–38.5,
     38.5–39.5, >= 39.5 °C), as horizontal bars.
  3. Sweat (model) versus drinking per clock hour, with the cumulative net
     deficit (drinking spread evenly, as the CVR module assumes; a surplus is
     not counted as deficit). The text says that metabolic water and water
     from glycogen are not included, so the real deficit in long events is
     smaller.
  4. Overview report for several days (`maak_overzicht`): Word, figure and
     Excel with time per WBGT flag, peak core with 95 % band, lowest cardiac
     reserve and fluid per day. States that each day is computed separately
     (no carry-over of fatigue or fluid deficit). In the window it is made
     automatically after analysing two or more files; buttons to remake and
     open it.
- Also: a free-text field "Toelichting op de invoer" that is printed in the
  report; tabs "Hittezones" and "Zweten/drinken" per day. No calculation
  changed. Tests added to `test_fit_route.py`.

## [2026-12-11] FIT · route: figure of the cardiac reserve, with an explanation

- **Author's request:** the reports get a figure of CO_reserve with an
  explanation for the reader. Figure 3 shows the cardiac-output demand
  (muscles, skin, rest) against the ceiling in the heat (which falls with
  warming and fluid deficit) and the reserve between them; 5-minute running
  mean, the lowest minute as a dot. The report explains in plain words what
  demand, ceiling and reserve mean and how to read green, near zero and red.
  Also a tab "Hartreserve" in the FIT · ROUTE window.
- `hestia_reconstructie.hartslag` also returns CO_demand and CO_max (as the
  CVR module computes them); no calculation changed.

## [2026-12-11] FIT · route: sweat loss and net fluid deficit shown apart

- **Fixed (label):** the report and screen called the sweat loss "fluid loss"
  and said drinking was included. The number is the sweat loss (as at the
  clinic, where weight loss plus drinking is compared); drinking only entered
  the cardiovascular model. Report, tile and table now show the sweat loss and
  the net deficit (sweat − drunk, spread evenly as in the CVR). No calculation
  changed.
- **Found (Sahara days, exploratory):** without drinking the model heart rate
  pointed to a higher VO2max (45); with 4.5 L per stage the model heart rate
  falls 10–20 /min and the clinic value 38.7 fits best. In the model heart rate
  responds more to the fluid deficit than to VO2max, so without a known fluid
  intake VO2max cannot be read from heart rate. The model core temperature does
  not change with the fluid deficit; recorded as open.

## [2026-12-10] FIT · route: supplied watch files with the weather along the GPS route

- **Author's request:** the visual interface must analyse supplied FIT files,
  with the GPS route linked to the ERA5 hindcast along that route. First case:
  the three-day Sahara run of a Thermo Clinic participant.
- **New:** `route_weer.py` (weather per minute from the 0.1° cell the runner
  was in; cache per cell; land-sea correction skipped without sea within 30 km;
  retries for dropped connections), `fit_route.py` (effort with surface factor
  and uphill term, HESTIA with weather per minute, figures, Excel, Word report,
  report package `fitroute`), `fit_analyse_ui.py` (sixth start-screen card
  "FIT · ROUTE": several files at once, one tab per day, overview table),
  `test_fit_route.py`. Details: TECHNICAL_REFERENCE.md §4.6.5.
- **Changed:** `fit_lezer.lees_fit` gets `met_gps` (default off: clinics
  unchanged) and keeps the watch temperature as `horloge_temp` (not an air
  temperature). `hestia_reconstructie.reconstrueer_varianten` gets
  `weer_minuut` and uses an entered VO2max first; without these arguments
  runners, walkers and clinics are bit-identical (all tests pass).
- **Found:** a distance spike on the last minute of a day (316 m in one minute
  at heart rate 81) gave a cardiac reserve of −26.8 L/min; such minutes are
  now replaced and counted. In the Sahara days the model sits at its maximum
  heart rate for up to 47 min in the afternoons while the watch did not, and is
  10–30 /min too low at rest; reported, not fitted. The time-zone database
  and the watch both give Morocco UTC+0 for November 2026; the clock in the
  figures follows that (the weather is matched in UTC, so the physics is not
  affected).

## [2026-12-08] Start screen: logos bound to their own window

- **Fixed:** in Spyder, a second `runfile` of `thermopoulos_ui.py` stopped
  with `TclError: image "pyimage7" doesn't exist`. The logos were made without
  a `master`, so Tk attached them to its default window, which after an earlier
  run in the same console is an old window. `_logo()` now takes `master=root`.
- Display only; nothing recomputed.

## [2026-12-07, evening] Klimatos land-sea transfer: leave-one-year-out check, threshold, fallback fixed

Author's decision, after the independent review's points on the transfer.

- **Leave-one-year-out check** (`klimatos_kustcorrectie.toets_weglaten`), run
  with every calibration at no extra Open-Meteo cost: each of 2018-2022 is
  predicted by a table of the other four years and compared with its full
  correction. Limits fixed before any real result: warmest day <= 0.5 degC mean
  |difference|, daily maxima <= 0.3 degC. Stored in the table, printed in every
  run and in the metadata text.
- **Fallback fixed** (found with that check): the last fallback level used the
  heat class alone and averaged the correction over the whole day, so the
  warmest day lost its afternoon correction (-2.0 degC on synthetic data).
  Every level now keeps the local hour; the last merges the heat classes into
  three. Cell values are means instead of medians.
- **No correction below the ramp**: 0 on days whose raw day maximum lies below
  the lowest day maximum with a non-zero full correction in the calibration.
- **Trend shown**: the scenario output prints the trend per decade of the
  annual maximum with and without correction, since the transfer gives warmer
  years more correction.
- Tests: the earlier transfer test was partly circular (the fake correction
  used the table's own keys); new checks show that the leave-one-year-out check
  passes such a correction (warmest day 0.45 degC, the cost of binning into
  five heat classes) and fails one driven by something the table cannot see
  (daily cloud cover, 1.65 degC). The check has not yet run on real data: the
  Open-Meteo daily limit was used up; it runs at the first calibration of each
  site. Cached tables are rebuilt (method version 2026-12-07b).

## [2026-12-07, later] Fixes after an independent review: time zone, WBGT, wind at 1.5 m, tropical rule; HESTIA recalibrated

Author's decision to carry out points 1-4 of the review summary. An independent
reviewer (a separate agent that had not seen the project) found these; each was
checked in the code before it was changed.

- **Time zone of the weather requests (Data Engine).** Open-Meteo applies one
  fixed UTC offset (the one on the day of the request) to a whole answer and
  ignores daylight-saving changes inside it; the Data Engine read the times as
  local wall-clock time, so a summer hindcast requested in winter was one hour
  early and results depended on the date of the run. All requests (archive,
  forecast, gap fill) now ask for GMT and convert (`_utc_naar_lokaal`); the
  archive is asked one UTC day extra on each side and trimmed to the local
  dates. New `test_tijdzone.py` (a hindcast across the end of summer time);
  `test_hindcast_gat.py` fake now answers in GMT. The DtD 2024 calibration file
  (requested in summer for a summer date) is not affected.
- **WBGT with the natural wet bulb.** Every WBGT (Data Engine, Klimatos,
  `thermal_env.actualiseer_straling`, HESTIA event, children, runner and WBGT
  export, work mode incl. shade) used the psychrometric wet bulb, while ISO 7243
  and pythermalcomfort's `wbgt()` expect the natural wet bulb. New
  `thermal_env.natuurlijke_natte_bol()` after Liljegren et al. (2008),
  re-implemented from the equations of the authors' C code `Twb()`; new column
  `T_wetbulb_natural`; `T_wetbulb` stays the psychrometric wet bulb. In sun WBGT
  rises by roughly 1.5-3.5 degC. Liljegren's C code itself could not be run
  here; new `test_wbgt_liljegren.py` checks physical properties and frozen
  reference values.
- **Wind at 1.5 m.** `wind_speed_at_height()` now follows the power law of
  Liljegren / EPA-454/5-99-005 (urban exponent for z0 >= 0.5 m, rural
  otherwise, neutral class D, minimum 0.13 m/s) instead of a neutral log law
  without displacement height, which kept only 10.5 % of the 10-m wind in dense
  urban terrain (z0 1.2 m). Urban 1.5-m wind now 0.62 x the 10-m wind (was
  0.105 x), rural 0.75 x (was 0.59 x). `hestia_model.py` had its own log-law
  `wind_speed_at_height()` that shadowed the shared one, so the HESTIA engine,
  the runner, work mode and the clinic reconstruction kept the log law; it is
  removed, every path now uses `thermal_env.wind_speed_at_height()`. Globe model renamed
  `liljegren2008_iso7726h_nwb_powerwind`: Data Engine files written before are
  recomputed on loading (globe, MRT, 1.5-m wind, WBGT, UTCI).
- **Tropical zone rule limited to the tested range.** The tropical terms
  (f_land + 1.5 degC, island term 0.4) now apply only with sea within 10 km
  (`alleen_kust_km` in `era5_zoneregels.json`, `zoneregel_plek()`); further
  inland the frozen model by day with no correction at night, marked untested.
  Before, a homogeneous inland tropical site got about +1.8 degC on every hot
  daytime hour.
- **HESTIA recalibrated** (the wind and radiation change the core temperature
  distribution): N = 5000 (Boston seed 42, DtD seeds 42/43):
  ehs -10.777930 (was -11.082597), hospitalisation -10.414497 (was
  -10.660990), first_aid -9.016232 (was -9.264148; sensitivity table
  refreshed), `EAC_LN_K` 3.905535 (was 3.972239). Population T_rect max P95
  DtD 40.99 -> 40.93 degC, Boston 40.55 -> 40.46 degC; > 40.5 degC DtD
  15.2-16.1 -> 13.4-14.1 %, Boston 5.66 -> 4.54 %. Raw results
  `intercept_controle_2026-12-07.json`; TECHNICAL_REFERENCE section 4.4.5.
  The clinic validation numbers were not rerun.
- Tests: `test_globe_liljegren.py` adjusted (recomputed wind, natural wet
  bulb); golden reference regenerated.

## [2026-12-07] ERA5 land-sea correction: rules per climate zone; Klimatos calibrates and transfers

Author's decisions, from the worldwide THALASSA test (versions 1.13-1.16) and
the design document "Ontwerp: ERA5-kustcorrectie in Klimatos" of 7 December 2026.

- **Rules per climate zone** (`era5_zoneregels.json`, applied by
  `era5_kustcorrectie.corrigeer_dataframe`, keyword `zoneregels`, default on):
  Gematigd (incl. the Netherlands) the frozen model unchanged; Subtropen,
  Mediterraan and Droog the frozen model by day and no correction at night;
  Tropen f_land + 1.5 degC and island term 0.4, no correction at night; Koude
  kust no correction and a warning that ERA5 is unreliable on the warmest day;
  Arctisch and locations without a zone the frozen model as before, marked as
  untested. The values are provisional (THALASSA run 1.14) until the run of
  version 1.15 confirms them.
- **New `klimaatzone.py`**, shared by the Data Engine and Klimatos: the
  Köppen–Geiger class (Beck et al. 2023, `data/koppen_geiger_0p1.tif`, checked
  by SHA-256) and the cold-coast boxes, exactly as THALASSA (0 differences on
  3,000 random points). On THALASSA's test world the suite with the zone rules
  gives the same correction as THALASSA's own core for Tropen, Mediterraan,
  Gematigd and Koude kust (maximum difference 0.0 degC).
- **The Netherlands are unchanged**: the Gematigd rule is the frozen model
  (checked bit for bit on the reference set and in the Data Engine test);
  the frozen parameter file is unchanged.
- **HESTIA and PYROX** get the rules through `process_weather_data`; nothing
  else in them computes the correction. At a cold coast
  `coastal_correction_reason` names the zone and the warning.
- **Klimatos: calibrate and transfer** (`klimatos_kustcorrectie.py`, setting
  `KUSTCORRECTIE` = "uit" / "scenario" / "aan", default "scenario"): the full
  correction for the calibration seasons 2018-2022, summarised per local hour
  x sea or land air x stable night x heat class (fixed limits in degC), with a
  fallback to coarser keys and no extrapolation above the top class; water
  vapour held fixed. In "scenario" the results stay uncorrected and the
  annual maxima are also given with the correction (`*_kc`); the metadata
  record which. The yearly fetch now includes `wind_direction_10m`. The table
  is cached per site. Target: the land reference, not a station.
- **Klimatos UI**: the suite run stays uncorrected; the coastal-correction
  run now uses the transfer by default (one calibration per location), with
  the full correction per year as an option to check it. The climate zone is
  shown with the location. A cold coast no longer stops the full run as if
  the archive had failed.
- Tests: `test_era5_kustcorrectie.py` part 9 (zone rules, zones of known
  places, cold coast without requests); new `test_klimatos_kustcorrectie.py`.
- Not changed: THALASSA's own copy of the suite (it tests the suite of commit
  e9bcdf2 and applies the zone rules in its own code).

## [2026-12-06] ERA5 land-sea correction: local hour instead of UTC hour outside the Netherlands

- The hourly standard correction of the land reference (f_land) was fitted per
  UTC hour on Dutch stations, where the UTC hour is close to local solar time.
  The suite applied the same UTC-hour coefficients everywhere, so far from the
  Netherlands the coefficients of the Dutch night were used in the afternoon:
  on a hot clear afternoon (14 h solar time) f_land was about +0.9 degC in the
  Netherlands but -0.5 degC at 120 E, -2.4 degC at 150 E and -3.4 degC at
  120 W. Found in an independent review of THALASSA.
- Now the hour of f_land, and the day of the daily maximum and daily mean of
  T_land, are shifted by whole hours to the same local time as in the Dutch
  fit: shift = round((longitude - 5)/15) (`uur_verschuiving`). Between 2.5 W
  and 12.5 E the shift is 0: **the Netherlands are unchanged** (checked on the
  reference set, difference 0.0 degC). `correctie()` has a new keyword `lon`
  (None = no shift); `corrigeer_dataframe` passes the site longitude.
- Fitted parameters and the parameter file are unchanged.
- `test_era5_kustcorrectie.py` part 8: shift values, Netherlands unchanged,
  a site at 120 E equals the Dutch calculation at the same local time, and
  without the shift it differs (the old error, up to 3.2 degC in the test).
- Consequence: ERA5 coastal values from the suite outside Europe and Africa
  made before this date can be off by a few degrees on hot afternoons near
  the coast.

## [2026-11-27] ERA5 land-sea correction: gradual transition instead of a hard switch

- The correction switched on abruptly when the daily maximum of the land
  reference (T_land) reached 24 degC, which gave a sudden jump between nearly
  equal days (found by the author). Now a day weight rises linearly from 0 at
  20 degC to 1 at 24 degC and multiplies the whole correction. On those days
  the heat term of f_land is taken as 0, as at 24 degC, so the hourly
  regression (fitted on hot days only) is not extrapolated. New setting
  `ramp_start_C` = 20 in `era5_kustcorrectie_params.json`; fitted parameters
  unchanged. On hot days (>= 24 degC) nothing changes, so the strict-test
  results stand; days between 20 and 24 degC now get part of the correction,
  which is outside the range the model was fitted and tested on.
- New checks in `test_era5_kustcorrectie.py`: day weight 0 / 0.5 / 1 at
  20 / 22 / 24 degC, no jump at 24 degC, no correction at 20 degC. The
  reference set (identical to `buurcel_toets.py`) still matches.

## [2026-11-26] Word reports without Node.js; key-figure section restored in the Word file

- **Why:** on a fresh Windows copy the "Event report (Word)" button failed:
  the Word file was built by a Node.js script (`build_report_docx.js`) that
  needs a one-time `npm install`, which is not part of the release. The same
  applied to the PYROX Word report and the report package.
- **Author's decision:** build the Word file in Python with python-docx (already
  a requirement and used by the personal runner report), so the buttons work
  without Node.js, also for others using the suite.
- **What changed:**
    - `report_to_docx.export_report_docx()` renders with python-docx by
      default (same block list and theme as before: badge, title, shaded
      disclaimer, accent headings, tables with header row, bullets,
      captions, images at full width, header and page number; A4, body
      text 11 pt). The Node renderer stays available with
      `THERMOPOULOS_DOCX_ENGINE=node`.
    - **Error found and fixed:** the parser read everything before the first
      `---` rule as the title block. Since the key-figure section was placed
      there (earlier today), the Word copy of the event report lacked the
      key-figure table and texts, in both renderers; only the interval note
      survived, shown as the subtitle. The title block now also ends at the
      first `## ` heading, and only the first italic line is the subtitle.
      The Markdown report was always complete.
    - Population window: when the Word export fails, the message says where
      the Markdown report was saved.
    - Event report, figure 5 caption: the lines are the EHS criterion's
      limits (≤ 0.05 L/min, not ≤ 0), the corner of interest is upper left
      (it said bottom right), and peak temperature and lowest reserve need
      not occur at the same moment.
    - `test_pyrox_report.py` always tests the Word export (tables and
      number of images); the Node route is tested too where `npm install`
      was done (CI).
- **WBGT in the event report from the population window (author's request).**
  Table 2 showed "n/a" for WBGT, UTCI and rural air temperature: the weather
  file has them, but `hestia_bridge.build_interp_data` does not pass them on
  (the command-line route does). `hestia_populatie_ui.interp_voor_rapport()`
  now adds them, interpolated the same way, to a copy of the time steps used
  only for the report. The simulation keeps the original time steps, so no
  result changes (WBGT drives no physiology). Rural globe, MRT, WBGT and UTCI
  stay "n/a" in this route. Option not taken (author's decision): passing
  the fields through the bridge itself, which would also change the stored
  WBGT and the worker window's ISO 7243 check.
- Display and export only; nothing recomputed.

## [2026-11-26] Key figure: participants in trouble (EHS and EHE side by side)

- **Why:** a check of one run in the population window against its event
  report showed numbers that look alike but differ in definition (three
  "per 1000" figures, two "EHS" names, a screening share and an EAC figure
  measured differently). No calculation was wrong; the naming was.
- **Author's decision:** the key figure is the share of simulated
  participants in trouble by two criteria side by side, each with its 95%
  Clopper-Pearson interval and a short explanation of what EHS (exertional
  heat stroke) and EHE (exertional heat exhaustion) mean:
    - EHS criterion (severe): core ≥ 40.5 °C and cardiac reserve used up
      (≤ 0.05 L/min) at the same moment, during the run or in the 30 minutes
      after the finish;
    - EHE criterion (in trouble): core > 39.5 °C and cardiac reserve used up
      at the same moment, during the run.
  The interval covers sampling only, not model quality; the counts are the
  model's and are not tuned to observed numbers.
- **Event report:** new section "Key figure: participants in trouble" at the
  top; section 5 (calibrated collapse risk) and section 11 (Falmouth EHS)
  marked "for comparison"; "clinical criterion" renamed "EHS criterion".
- **Population window:** header line and first two tiles show the EHS and EHE
  criteria with intervals; the risk bar is titled "for comparison"; the
  dose-response EHS range is no longer labelled "95%" (it is a lower bound
  on the uncertainty, per `uncertainty.py`).
- **Follow-up the same day (author's request):**
    - **Post-finish window corrected to 30 minutes in all texts.** The suite
      simulates the finish zone for 30 minutes with JOS-3
      (`PF_JOS3_DUUR_MIN`), and the EHS criterion and the post-finish peak
      use that window; several texts (event report, personal report,
      criterion definitions) still said 10 minutes. Remaining "10 min"
      mentions are in the old `simulate_post_finish()` path
      (`PF_JOS3 = False`) and the retired Streamlit pages.
    - **Decimal comma** throughout the Dutch event report and in the margin
      lines (`hestia_bridge.format_margin_lines`, now °C instead of degC).
    - **Screening flag** shown as the same pair in window and report: at the
      end of the run (last time step) and the highest share during the run.
    - **EAC** shown in both as "EAC criterion (count)" and "EAC probability
      (model, per 1000)".
    - **Comparison estimates** the same in both: calibrated collapse risk,
      Falmouth EHS and dose–response EHS (the latter now also in the report,
      section 11, labelled as a lower bound on the uncertainty).
    - **Cardiac-reserve limit** written the same everywhere ("used up,
      ≤ 0.05 L/min").
- **Same checks on the other reports (author's request):**
    - **Decimal comma** in the Dutch PYROX and Klimatos reports (`_fmt`,
      daily heat loads, slopes, margin lines, tables); °C instead of degC in
      the Klimatos report. PYROX group names stay as they are (author's
      decision).
    - **Runner window and report:** the conjunctive count is named
      "EHS criterion during the run" and EHE is written as "cardiac reserve
      used up (≤ 0.05 L/min)", as in the population window; the running time
      is shown as h:mm in window and report alike.
- Texts shared between window and report via
  `generate_event_report.criteria_betekenis()` and `pct_interval()`.
  Display only; nothing recomputed.
- **TCF dose shown with its own limits (author's request).** The TCF dose
  (`HESTIA_ControlFailure_Module`) uses T_rect > 40.5 °C and CO_reserve
  < 0 L/min, which is stricter than the EHS criterion's ≤ 0.05 L/min.
  Reports did not state this, so a reader could assume the same limit, and a
  participant counted as an EHS case could show "no episode" in figure 8
  (4 of 200 in a Dam tot Dam 2024 run). Now:
    - personal report: the TCF row states its limits and that they are
      stricter than the EHS criterion;
    - event report figure 8 renamed "TCF dose", with the limits in the
      title and caption, the note about EHS cases and "experimental, not
      validated";
    - event report section 7 renamed "Temperature dose and thermally
      critical limit" (it holds Roberts' AUC and the 42 °C limit, not the
      TCF dose);
    - risk-zone figure (plot 5): the reserve line and the title now use
      the criteria's 0.05 L/min instead of 0, and the zones are drawn left
      of that line in data coordinates (they were drawn over the left half
      of the axes regardless of where the line was).
  The TCF definition itself is unchanged until data are available (author's
  decision); a comparison of variants (limit 0 / 0.05 / 2 L/min, relative to
  start or to CO_max, %HRR, degree-minutes) for a Dam tot Dam run and the
  Utrecht street-paver runs is kept outside the suite.

## [2026-11-25] Word reports from the HESTIA interfaces; personal report corrected and bilingual

- **Author's decision:** a Word report button in the HESTIA runner and
  population windows.
- **Runner window:** "Word report" makes the suite's personal report
  (`hestia_loper_plots.maak_alle_plots` + `hestia_loper_rapport.maak_rapport`)
  from the result in the window; not for rest mode.
- **Population window:** "Event report (Word)" makes the suite's event report
  (`generate_event_report.generate_report` + `report_to_docx`) with the same
  inputs `run_hestia.py` passes (plots from `hestia_plots`, bridge summary from
  `build_bridge_summary` on this run's weather window). Nothing is recomputed.
  The Word copy needs `npm install` once.
- **Personal report corrected** (independent review, recommendation 1):
  "research software, not validated" on the first page; the claims that
  JOS-3 and the CVR heart rate are "validated" replaced by what was done
  (compared with ten runners on one cool day, partly fitted on it); the stale
  note that the collapse calibration predates 4 October and must be redone
  replaced by the current status (base level set on one reference event,
  weights expert judgement).
- **Reports bilingual:** the personal report and its figures, the event
  report (`generate_event_report.py`) and the margin lines it takes from
  `hestia_bridge.format_margin_lines` follow the language chosen on the
  start screen (`vt(nl, en)`; "n.b." becomes "n/a"). Display only; the
  console scripts still default to Dutch.

## [2026-11-24] PYROX: the middle regime is bistable, not a stable equilibrium

- **Found by** the independent review of 2026-11-24 and confirmed over all
  19 groups: every interior root of `equilibrium_strain()` is unstable (a
  tipping point with hysteresis), so the "stable accumulation" regime does
  not exist. A stable root would need L·P·κ < 0.1·b; no group meets it.
- **Sensitivity test (author's request):** `initial_strain` 0–0.5 gives
  identical age-gradient results for Paris 2003 at CV 0.20/0.30/0.40;
  starting on the first hot day moves F by at most 0.07.
- **Author's decision: text and labels only (option A).** Corrected the
  `pyrox_model.py` docstrings, TECHNICAL_REFERENCE §3.1 and §3.4, the
  PYROX report text and the regime plot (`plot_three_regimes`: safe /
  bistable with tipping point / runaway; Dutch and English labels; the
  "safe" example load now lies below the bistable band). No number changed;
  `equilibrium_strain()` is unchanged.

## [2026-11-24] English version of the interfaces

- **Author's decision:** the start screen opens in Dutch; a British flag opens
  the English version of the start screen and of the five interfaces, including
  the charts, Word reports and briefing made from them. Glossary approved by
  the author first (British English, decimal point, date input YYYY-MM-DD in
  both languages, PYROX zones safe/caution/danger/emergency, "cardiac
  reserve", "sweeper bus"; names, models, symbols and "seed" not translated).
- **New:** `taal.py` (language layer) and `tests/test_taal.py`. All interface
  texts are written as `vt(nl, en)`; numbers and dates follow the language.
- **No calculation changed:** drop-down keys for the suite are taken from the
  list position or a key table, not the text; the test confirms identical work-mode and
  PYROX results in both languages. The console menu and console reports stay
  Dutch. Details: TECHNICAL_REFERENCE.md §2.5.

## [2026-11-24] HESTIA work mode: outdoor workers over a working day

- **Author's decision — changed:** the worker group in HESTIA is built now,
  not after PYROX option B has been shown to work well (decision of
  2026-11-23). The independent PYROX test stays open.
- **Author's decisions (source study 2026-11-24, all points approved):** ISO
  8996 classes plus occupations from the 2024 Adult Compendium as presets; a
  work–rest schedule with breaks entered by the user; no voluntary pacing;
  occupational limits (ACGIH, NIOSH, ISO 7243 via the Health Council 2011)
  instead of an EHS probability; a separate screen; age 18–67 from CBS; body
  build and fitness as the walkers; vapour-barrier PPE left out; PHS (ISO
  7933) as a check; Specht et al. 2025 as the first test.
- **New:** `hestia_werk.py` (own time loop calling the suite's building
  blocks; `hestia_model.py` unchanged, runners and walkers bit-identical),
  `hestia_werk_ui.py`, `hestia_werk_rapport.py`, `tests/test_hestia_werk.py`.
  Start screen: fifth card "HESTIA · WERK"; the cards now lower their font
  size, and finally drop the description, when the window is small.
- **Model choice for review:** the after-glow on slowing is off for workers
  (it would add heat at every break).
- **Found:** with a heavy Compendium value (digging 7.3 MET) for a full day
  the group runs far above 42 °C, because the model lets nobody stop; the
  screen and report say so, and warn when most workers are above 50 % of their
  VO2max. Details: TECHNICAL_REFERENCE.md §4.6.4.

## [2026-11-23] PYROX: groups heterogeneous (option B); athletes and outdoor workers removed

- **Author's decision — removed:** the PYROX groups `endurance_athletes`,
  `elite_athletes`, `recreational_athletes` and `outdoor_workers` (19 groups
  remain). PYROX models the ambient multi-day heat load of daily life; the risk
  of athletes and outdoor workers comes from exertion, which PYROX does not
  represent, so these groups showed as the safest of all. Athletes belong in
  HESTIA; outdoor workers get a separate study for a HESTIA work mode with
  ISO 8996 metabolic classes. `RUNNER_LEVELS` keeps only the beginner preset.
  Their former parameters remain in the git history.
- **Author's decision — changed (option B):** every group is simulated as an
  ensemble of 41 members with a lognormal resilience factor (median 1, CV 0.30)
  on capacity, recovery threshold and recovery rate together
  (`pyrox_model.PyroxPopulation`, used by `run_pyrox.assess_population`, the
  PYROX plots and the outcome calculations of `pyrox_ui.py`). Reason: with one
  member per group the model behaved as a switch (Paris 2003: 5 / 5 / 100 /
  100 % of critical for 18–45 / 45–65 / 65–85 / 85+, against a measured
  gradual rise in excess mortality). A soft threshold alone was tried and did
  not remove the switch. `PyroxModel` is unchanged (typical member;
  `verify.py` passes).
- **Tested (pre-registered):** age gradient of Paris 2003 (Fouillet 2006),
  plan committed before the run. Ordering, non-zero young response and
  time-shape criteria met; ratio criterion not met for 15–44 y (model 0.07,
  measured 0.26 relative to 65–84 y). Test as a whole **not passed**. CV 0.40
  would pass all criteria but was not chosen afterwards. Details:
  TECHNICAL_REFERENCE.md §3.6.
- **Planned (author's decision):** a separate worker group in HESTIA (work
  mode with ISO 8996 metabolic classes). Started only after this PYROX version
  has been shown to work well; until then outdoor workers are not covered.
- **New:** `toetsplan_pyrox_leeftijdsgradient_2026-11-23.md`,
  `toets_pyrox_leeftijdsgradient.py`, `toets_pyrox_leeftijdsgradient_resultaat.json`,
  `tests/test_pyrox_populatie.py`.
- **UI (`pyrox_ui.py`):** overview table and warning tiles show the largest
  share of members in the emergency zone; the tabs Terugkoppeling, Regimes and
  Uitleg: kantelpunt are labelled as the typical (median) member.
- **Author's decision — zones:** zones stay on the group mean (50/75/90 % of
  critical). With the ensemble that mean is close to the share of members in
  the emergency zone; the interface and the Word briefing now say so, and the
  margin plot shows the share of members in emergency next to "no danger".
  Margin plot: labels on the bars instead of a legend that covered the text;
  "Nawerking" legend moved below the graph so it no longer hides lines.
- **Golden reference regenerated:** only the `pyrox` entries changed; all other
  entries were checked to be identical.

## [2026-11-22] Interfaces: readability and transparency

- **Changed:** the four interfaces (presentation only). After an outside
  review of screenshots, the author adopted these points:
  - the main outcomes are shown as large tiles with a one-line
    interpretation, above the graphs (runner: peak core temperature, lowest
    CO reserve, first time a reference value is reached, running time, model
    signal; event: collapse risk per 1000, EHS count with its sampling
    interval, participants above 42 °C, peak T_rect, lowest CO reserve;
    PYROX: see below; Klimatos: window anomaly, trend, event trend, reference
    period, coastal correction). The result text below the graphs is larger;
  - event risk bar: number of simulated participants, criterion and endpoint
    are shown next to it, and the tiles state that the black bar is the
    sensitivity to the calibration intercept, not the sampling margin;
  - PYROX warning explained: deciding group (paper or extrapolated),
    exceeded limit as a share of that group's critical strain, first date and
    whether that date is past weather or forecast, peak, and the build-up or
    the emergency date. Groups are listed under "from the paper" and
    "extrapolated", following the suite's evidence status. A button opens the
    briefing tab;
  - input sections are labelled required, optional, model setting, actions or
    notice only; Klimatos inputs are split into location, analysis period,
    event, analyses to run (each with what it does) and fixed suite settings;
  - every interface has a provenance line: data source, suite version,
    status (simulation on historical or forecast weather, calculation,
    historical analysis, assessment) and what the result is not;
  - every tab starts with a short explanation.
- **Fixed (Klimatos interface):** the event table looked for projection
  columns named `proj_YYYY`, but `build_event_summary` writes
  `projected_YYYY` and `projected_YYYY_vs_baseline`. The outlooks for the
  target years (2030, 2035, 2040) were therefore missing from the table.
  They are now shown per target year as value and difference from the
  baseline, drawn in the event graph as a dotted extension with diamonds,
  and the last target year appears as a tile. Labelled as Klimatos' linear
  extension of the trend, not a climate scenario.
- **Changed (HESTIA runner and event interfaces):** on a 1920 × 1080 screen
  with Windows display scaling the tiles, the result text and the provenance
  line left almost no height for the six graphs. The right-hand side now has
  two tabs: "Uitkomst" (risk bar, tiles, full result text, provenance) and
  "Grafieken" (the six graphs at full height). The risk-bar title is shorter;
  the intercept range stays in the tile.
- **Changed (all four interfaces, checked at 1920 × 1080 with Windows display
  scaling):** windows open maximised; the input column widens with the
  display scaling; tiles, provenance line and tab explanation are more
  compact (provenance on two lines); the text below each PYROX and Klimatos
  graph is a collapsible "Toelichting" (closed by default); tables are only
  as high as their rows. PYROX briefing: fewer date labels, legend no longer
  over the dates, shorter panel titles. Klimatos: smaller tab labels so all
  ten fit, shorter liveability title.
- **Fixed (HESTIA runner and event interfaces):** a long header or status
  text pushed the "Scatter T_rect–CO_reserve" and "Extra grafieken" buttons
  out of the top row, so the extra graphs could no longer be opened. The
  buttons are now placed first and the status text has its own line below
  the header.
- **Fixed (HESTIA event interface, "Extra grafieken"):** in the "Top 10
  T_rect" tab only four of the ten table rows were visible at display
  scaling; the table now keeps all ten rows and the graph takes the rest.
  The extra window opens maximised, and opening it no longer replaces the
  main window's tab reference. The "Uitkomst" explanation names what the
  "Extra grafieken" button opens (including the top 10). Table row heights
  in all interfaces follow the display scaling.
- **New:** `ui_gemeen.py` holds these shared presentation parts.
- **Checked:** every function outside `_start_ui` in the four interface files
  is unchanged (syntax-tree comparison), so the calculation path is the same
  as on 2026-11-21. Screenshots checked for all four interfaces, including
  the HEAT-Lim rest mode.

## [2026-11-21] Visual interfaces and start screen

- **New:** `thermopoulos_ui.py` (start screen) and four Tkinter interfaces:
  `hestia_loper_ui.py`, `hestia_populatie_ui.py`, `pyrox_ui.py` and
  `klimatos_ui.py`. They sit next to the suite and only call existing suite
  functions; no calculation file was changed. Checked: runner member 0 and
  the event population equal direct engine and `run_monte_carlo_adult` runs;
  PYROX equals `assess_population` on the same Data Engine file (every group,
  nocturnal recovery on and off, three start values); the Klimatos
  year-by-year fetch equals one `build_annual_maxima` call over the whole
  period, including event slices and HEAT-Lim raw hours.
- **Klimatos interface, assessment mode:** an optional second run applies
  `era5_kustcorrectie.corrigeer_dataframe` to every year, in the same way as
  the Data Engine (dew point kept, RH recomputed, before UHI). It is shown
  separately and never mixed with the suite results; Klimatos itself still
  does not apply the correction (Known issue 14). Quick exploration (last 30
  years) uses the first 10 fetched years as reference period, because
  1951-1980 falls outside the data; this is shown in the interface and in the
  report.
- **Found while building the PYROX interface:** `equilibrium_strain` returns
  the zero of the daily change without checking its stability. Where the
  daily change is negative at zero strain and positive at the critical
  limit, that zero is an unstable threshold (bistable, with hysteresis), not a
  resting state; `plot_three_regimes` draws it as an equilibrium. The PYROX
  interface determines stability and the tipping zone with
  `PyroxModel.simulate`; the suite itself is unchanged.
- `.gitignore`: output folder `klimatos_ui_uitvoer/`.

## [2026-11-19] ERA5 land-sea correction in the Data Engine (author's decision)

- **New: `era5_kustcorrectie.py`** with frozen parameters in
  `era5_kustcorrectie_params.json` (from `buurcel_toets.py`, version of
  18-11-2026, run of 19-11-2026 by the author on 26 KNMI stations,
  May-September 2018-2022). Model: T = T_cel + w(F) (T_land + f_land - T_cel)
  + c G, with T_land the mean of the ERA5 land cells within 30 km, F the km of
  land against the ERA5 wind (global-land-mask), w = 0.895 (1 - exp(-F /
  4.21 km)), f_land an hourly correction of the land reference fitted on
  inland stations (at night only applied inland), and an island term
  (c = 0.68 degC per 100 W/m2) for islands narrower than the grid cell. Only
  hot days (daily maximum of T_land >= 24 degC) are corrected. Strict test
  (station and stations within 50 km left out): stations on the water TXx
  -3.51 -> -1.91 degC, hot afternoons 1.99 -> 1.35 degC, nights 1.31 -> 1.05
  degC mean absolute error; inland TXx -1.18 -> -0.58, nights 1.40 -> 0.59
  degC. The night error near the coast moved between stations rather than
  disappearing; narrow islands keep large errors. Not yet tested outside the
  Netherlands (analysis plan of 18-11-2026; NC State data expected January
  2027). The author chose to put it in the suite before those tests,
  accepting the uncertainty.
- **Data Engine v3.2:** every ERA5 archive dataset (hindcast, custom
  historical period, `individual_engine` history) goes through the new
  correction in `process_weather_data`, before UHI; dew point kept, RH
  recomputed. New columns `T_air_era5` (uncorrected) and
  `coastal_correction_reason`; `coastal_correction_degrees` and
  `coastal_correction_applied` keep their names. Hours filled from the
  forecast API are not corrected. **Removed:** the provisional coastal
  correction (fixed 3 degC peak scaled with solar elevation, validated on one
  station and one day), the distance check that switched it on
  (`GEO_THRESHOLD_KM`, `COASTAL_CORRECTION_PEAK_C`) and the console question
  whether the course is coastal (`KUSTLOCATIE`). Hindcasts change on rerun,
  inland too: nights after hot days typically 1-1.5 degC cooler, coastal
  afternoons warmer. Without the package global-land-mask, or when Open-Meteo
  does not deliver, nothing is corrected and a warning is printed. Per site
  the first hindcast fetches the ERA5 cells within 30 km for five summers
  once (about 2,000 call units, cached in `ERA5_KUST_CACHE`).
- **Klimatos:** the correction is not applied (it would need 10,000-30,000
  Open-Meteo call units per site for ~75 years). Every run prints and logs a
  warning (`era5_correctie_waarschuwing`), stronger at the coast; the
  Klimatos report states it in its data table.
- New dependency `global-land-mask` (requirements.txt, pyproject.toml). New
  test `test_era5_kustcorrectie.py` (no network): parameters, the same result
  as the development script on a reference set
  (`testdata/era5_kustcorrectie_referentie.csv`, difference < 1e-6 degC),
  hot days only, night rule, island term, cache, failing archive, Data
  Engine integration. README Known issues 5 and 14, TECHNICAL_REFERENCE §2.4
  and §5.1, MANIFEST and DATA_SOURCES updated.

## [2026.10.27] Release

Second public release. Contains everything since 2026.10.25 (entries below), and:
- **Recent days in the hindcast no longer missing** (author's decision,
  2026-11-12). ERA5 (`models=era5_seamless`) runs about 5 days behind real
  time; a live request on 2026-11-12 for De Bilt returned 29 Oct-6 Nov but
  nothing for 7-11 Nov. The 14-day hindcast before a forecast (and any
  Historical_Custom or `individual_engine` period ending in the last days)
  therefore had about 5 empty days, and `thermopoulos_loader` turned a day
  without temperature into heat load 0.0 without a message: PYROX saw those
  days as cool (acclimatisation too low; a heatwave that had already begun
  was missed). `fetch_historical_data` now fills hours that are missing
  within 10 days of today from the forecast API's recent analyses
  (`past_days`), the same model chain as the forecast: `knmi_seamless`
  (HARMONIE) where available, otherwise Open-Meteo's default model.
  Filled hours are marked `from_forecast_api` and get no ERA5 coastal
  correction. If the forecast API fails, the gap stays and a warning is
  printed; the loader now also warns for any day without temperature data.
  New test `test_hindcast_gat.py` (no network). Older gaps (more than 10
  days ago) are not touched.
- **Klimatos: one fixed reanalysis source** (author's decision, 2026-11-06).
  The archive request now sends `models=era5_seamless` and
  `cell_selection=land` (`ARCHIVE_MODEL`). Without `models=` Open-Meteo serves
  "Best Match": measured on seven locations for 2007-2025
  (`klimatos_bronnen_test.py`, run by the author), that was exactly
  ERA5-Seamless up to 2016 and a different, finer grid from 2017, with a step
  of -0.3 to +1.5 degC in the mean July daily maximum and about +1 degC per
  decade of spurious trend at Den Helder and Falmouth. Results up to 2016 are
  unchanged; Klimatos results that include 2017 onwards should be rerun.
  New test `test_klimatos_bron.py`. Data Engine: outdated code note on the
  archive default corrected (no change in results). README Known issue 14:
  temperature too low near large water surfaces (Den Helder annual maximum
  4-6 degC below the finer source); comparison with KNMI stations planned.
  TECHNICAL_REFERENCE §5.1.
- **Maximum skin wettedness and dripping sweat as in HUTAS** (author's
  decision, 2026-11-04, after a comparison of HESTIA with HUTAS, N. Ravanelli,
  nicholasravanelli.ca/hutas). In JOS-3's evaporation (`jos3_leeftijd.py`):
  the whole-body skin wettedness is capped at w_max 0.72 unacclimatised,
  0.84 partly and 1.0 fully acclimatised (linear over the factor; JOS-3 had
  1.0 for everybody); sweat that does not evaporate (sweating efficiency
  1 - w^2/2, required sweat = required evaporation / efficiency; guards from
  the ISO 7933 PHS model in pythermalcomfort 4.6.2) drips and is added to the
  fluid loss in the main engine, the finish zone and the clinic
  reconstruction; it does not cool. `HUTAS_SWEAT_ENABLED = False` restores
  JOS-3. Emmen clinic (B3, cool): core unchanged, fluid loss -0.07 ->
  +0.09 %-point (model median 0.82 -> 1.04 % against 1.00 % measured),
  heart rate +0.4 -> +0.5 /min. Reference events (humid enough for the cap to
  bind): population T_rect max P95 DtD 40.52 -> 40.99 degC, Boston
  40.04 -> 40.55 degC; > 40.5 degC DtD 5.3-5.5 -> 15.2-16.1 %, Boston
  0.44 -> 5.66 %.
  Recalibrated (N=5000): ehs -11.082597 (was -9.130380; seed 42),
  hospitalisation -10.660990 (was -8.490417), first_aid -9.264148 (was
  -7.262350; sensitivity table refreshed), `EAC_LN_K` 3.972239 (was
  3.891821); DtD seeds 42/43. Raw results `intercept_controle_2026-11-04.json`.
  New test `test_hutas_zweet.py`; golden reference regenerated. Four tests
  adjusted to the change: `test_zweet_fix.py` now counts the dripped sweat;
  `test_hittegewenning.py` checks the sweat gain in humid heat with the cap
  off and adds the w_max effect (acclimatised 41.75 -> 40.42 degC);
  `test_cvr_freeze_fix.py` seeds both runs (the runner now drinks, randomly
  120-180 g); in `test_cv_ceiling.py` one non-drinking runner reaches the end
  of the 6.5-h weather window at 41.8 km.
  TECHNICAL_REFERENCE §4.2.2 and §4.4.4; README Known issue 13 (the cap is
  not yet checked against measurements in humid heat).
- **Walkers' population** (author's decision, 2026-11-02, after a population
  run of the Four Days Marches day 1, 18-07-2006, with the runners'
  population: nobody over 65, runners' fitness and BMI).
  `generate_base_population(population="wandelaars")` and a question in
  `run_hestia.py`: sex 58 % men and the finishers' age bands of the
  Vierdaagse 2019 (18-90 y, 35 % over 60); BMI of Terink et al. 2018;
  body fat from Deurenberg et al. 1991; VO2max from the LowLands Fitness
  Registry up to 65 y and from de Wild et al. 1995 (Four Days walkers
  69-87 y) above, SD 0.19 x mean. The runners' population is bit-identical;
  calibration unchanged. The event report states the population. New test
  `test_wandelaars.py`. TECHNICAL_REFERENCE §4.6.3.
- **Walking rows of the activity table aligned with the 2024 Compendium of
  Physical Activities** (author's decision, 2026-11-02). Rows 13-16 were one
  speed step too high: 4.0 km/h 3.5 -> 3.0 MET, 4.8 km/h 4.3 -> 3.8,
  5.6 km/h 5.0 -> 4.8, 6.4 km/h 6.0 -> 5.5 (codes 17170, 17190, 17200,
  17220). Four Days Marches walkers (4.6-4.8 km/h, Terink et al. 2018): row
  14, 3.8 MET. Rows 17-18 (uphill, backpack) not re-checked. Runs that chose
  a walking row from the table give lower heat production than before.
- **Heat acclimation in JOS-3 sweating and in the cardiac model** (author's
  decision, 2026-11-01, after a group run in which the two heat-acclimatised
  runners had the highest fluid loss and heart rate). Until now acclimation
  raised only the fluid bookkeeping (sweat factor 0.8 -> 1.1, +37.5 % water
  loss) and JOS-3 sweated the same: more water lost, no cooling. Now the
  JOS-3 sweat signal is x (1 + 0.20 x acclimatisation)
  (`jos3_leeftijd.ACCLIM_SWEAT_GAIN`; Buono et al. 2009: +20 %), and the CVR
  module raises stroke volume by 5 % x acclimatisation (plasma volume;
  `CVRModel.ACCLIM_SV_GAIN`; Snape et al. 2026 +7.3 %, Loeppky 2015 +2.9-5 %,
  1:1 onto stroke volume as a model choice); an equation-based resting heart
  rate falls by the same factor, a measured one is left alone. The sweat
  factor is 0.8 for everybody. Non-acclimatised runners are bit-identical.
  Group run (45 km, dry heat), the two acclimatised runners: core -0.12 degC,
  heart rate -10 /min, lowest reserve +1.6/+2.0 L/min, fluid loss 3.0/3.3
  -> 1.5/1.6 %. Emmen clinic (B3, six of eleven acclimatised): peak core
  +0.35 -> +0.34 degC, heart rate +0.9 -> +0.4 /min, fluid loss +0.09 ->
  -0.07 %-point (model median 0.98 -> 0.82 % against 1.00 % measured), chest
  skin -0.6 -> -0.9 degC.
  Recalibrated (N=5000): ehs -9.130380 (was -9.567524; seed 42 only, author's
  decision), hospitalisation -8.490417 (was -8.677948), first_aid -7.262350
  (was -7.471756; sensitivity table refreshed), `EAC_LN_K` 3.891821 (was
  3.970524); DtD seeds 42/43. DtD population T_rect max P50 39.64 degC,
  > 40.5 degC 5.3-5.5 %. Raw results `intercept_controle_2026-11-01.json`.
  New test `test_hittegewenning.py`; golden reference regenerated.
  Not modelled: lower sweat onset and set point, sweat sodium, decay and
  build-up of acclimation over days.
- **Globe temperature by the Liljegren et al. (2008) energy balance; urban
  humidity with urban temperature** (author's decision, 2026-10-31, after
  the question whether JOS-3 receives the correct globe temperature). JOS-3
  received the ISO 7726 MRT from a simplified globe model that was too low
  in strong sun. `thermal_env._globe_liljegren` now solves the full balance
  (direct, diffuse and ground-reflected short-wave; sky and ground
  long-wave; direct fraction from the clearness index), with the ISO 7726
  h_c for the 0.15 m globe; checked against the authors' compiled C code
  (wbgt.c, 0.001 °C on six cases). MRT clip Tg+15 → Tg+30, `calculate_mrt`
  limit 70 → 90 °C. `T_air_urban` is now paired with `RH_urban` in all
  loaders and the bridge (was the rural RH). The Data Engine writes
  `globe_model` in Metadata; older Data Engine files are recomputed on
  loading (`thermal_env.actualiseer_straling`); `DtD2024_Amsterdam_hindcast.xlsx`
  rewritten. Effect, sunny hours: DtD 2024 MRT 36.5 → 56.3 °C, WBGT
  19.4 → 21.5; Emmen clinic (B3, 10 runners) peak core error mean
  +0.46 → +0.35 °C, chest skin against CORE −2.9 → −0.6 °C, fluid loss
  −0.02 → +0.09 %-point, heart rate −0.3 → +0.9 /min.
  Recalibrated (N=5000, mean seeds 42/43): ehs −9.567524 (was −8.892508),
  hospitalisation −8.677948 (was −7.922109), first_aid −7.471756 (was
  −6.771391; sensitivity table refreshed), `EAC_LN_K` 3.970524 (was
  3.803705). DtD population T_rect max P50 39.75 °C (was 39.46), > 40.5 °C
  6.7–6.9 % (was 2.4 %). Raw results `intercept_controle_2026-10-31.json`.
  New test `test_globe_liljegren.py`; golden reference regenerated.
  Not modelled: ground hotter than air, cloud in the sky emissivity, shade.
- **Klimatos humidity default confirmed** (author's decision):
  `LIVEABILITY_PROJ_HUMIDITY = "constant_rh"`. Briefly set to
  `constant_vapour` the same day; reverted after checking the KNMI'23
  scenarios, in which summer relative humidity falls only 1-4 percentage
  points while the water-vapour content rises about 5-30 %. Constant vapour
  is right for the same air warming (urban heat island, daily cycle), not for
  a warmer climate. `constant_vapour` remains available as a lower variant.
- **Runner and group reports: much more data and the weather in full**
  (author's request, 2026-10-31). The display weather now carries humidity,
  wind at 1.5 and 10 m, solar radiation, cloud cover, globe and wet-bulb
  temperature, rural air temperature and pressure, plus the whole day around
  the run (`individual_engine.meteo_timeseries`, display only; the physiology
  inputs are unchanged and the golden test is identical). New figures per
  runner: weather during the run in three panels, weather over the whole day
  with the run shaded, a dashboard of all model quantities over time (core,
  heart rate, cardiac reserve, MET, pace, dehydration, RPE, net fluid loss in litres,
  with WBGT), every single run as a thin line, distributions of eight outcomes,
  and peak core against lowest reserve per run. The runner report gets a
  weather table and an appendix with all figures; the runner Excel gets
  sheets Weer_loop (per 10 min) and Weer_dag (per hour). The group report
  gets a weather chapter (figures and table), a figure with every runner's
  median over time, and per runner an Excel file as well. The core-temperature
  figure no longer says "gevalideerd voor sport".
- **Correction (second independent review, 2026-10-30):** the README and
  `criteria.json` called the 1.21 °C Emmen result "prospective" and the
  version "frozen before the clinic". That was wrong: the version dates from
  2026-10-21, four days after the clinic (17 October); it was computed after
  the clinic but before any adjustment to these data, and the peak-core
  measure is exploratory in `criteria.json`. Wording corrected in README,
  TECHNICAL_REFERENCE and `criteria.json` (drafting error of the AI
  assistant).
- **Group run: measured pace** (author's remark, 2026-10-30: all runners had
  the same pace because the sign-up list gives one estimated pace for
  everyone). New pace choices: `m` = the pace measured in the main part of
  the runner's earlier run (fit_uitvoer), `m+25%` = measured and 25 % slower;
  runners without a measurement keep the list pace and are marked "(lijst)".
- **Second run in Spyder failed** (author's report, 2026-10-30): Spyder reloads
  changed user modules between runs; `jos3_leeftijd` then took the already
  patched JOS-3 functions as "originals", could not read their source and
  stopped ("the JOS-3 age patch could not be built -- could not get source
  code"); the cardiac-index factor could also have been applied twice. The
  originals are now kept on the pythermalcomfort module, so re-importing is
  harmless. New test `test_herladen.py` (three reloads, identical result).
- `groep_lopers`: pace input "+25" (without %) is now read as 25 % slower,
  as are "+25%" and "25%"; an unreadable pace asks again instead of ending
  the run (it stopped with a ValueError).
- `aanmelding.py` (2026-10-30, after the author's first real use): e-mail
  cells with "mailto:" are recognised; matching also accepts one address
  contained in the other; a FIT file without a matching address can now be
  linked by hand to a row without a FIT file (the menu asks). `groep_lopers`:
  the computing-time estimate now grows with the distance (45 km, n = 100:
  about 5 min per runner; it said 7 min for 10 runners).
- `CORE_SENSOR.md`: Verdel et al. 2021 limits of agreement corrected to the
  values in the article (19 °C −0.38 to +0.72; 31 °C −0.62 to +0.59 °C;
  previously summarised as ±0.55–0.61).
- **`aanmelding.py`: sign-up list + FIT files to codes automatically**
  (author's request, 2026-10-29). FIT files arrive with names or e-mail
  addresses in their file names and the organiser keeps their own sign-up
  list. The module recognises the list's columns by their headings (Email,
  Leeftijd, Gender (M/V), Gewicht voor de start, Lengte, Verwacht tempo, ...),
  skips absent runners, links each FIT file to its row via the e-mail address
  in the file name ("-at-" = "@"), asks when two runners share an address,
  and gives codes tied to the Garmin set (Garmin001 -> G001; no FIT file ->
  N01). It writes the codelist `deelnemers.xlsx` (suite format, no names or
  addresses), `fit_uitvoer/` (fit_lezer exports under the code) and a local
  `PRIVE_koppeltabel.xlsx` (code -> row, e-mail; never in a report). Missing
  required values are asked for; kleding/hitte_gewend default to licht/n with
  a notice. A sign-up list named `deelnemers.xlsx` is renamed to
  `aanmeldlijst_PRIVE.xlsx` after confirmation. Menu 4 -> G, and
  automatically when such a list is chosen in 1 -> 3. Group run (1 -> 3) now
  also asks the pace and heat acclimatisation for the chosen run (one pace
  for all, or +x % slower than the list). New test `test_aanmelding.py`
  (invented data); checked end-to-end with generated FIT files.
- **Start menu working folder** (author's request, 2026-10-28): the working
  folder is now always the folder the menu was started from (in Spyder the
  script folder); `W` changes it for the session only. Previously it was
  remembered in `~/.thermopoulos_start.json`, so output could land in an old
  suite folder. Only the clinic folder is still remembered. The menu shows a
  warning when pythermalcomfort is not 4.6.2, and a clinic step that fails on
  a missing or wrong package now prints the install instruction instead of
  ending the menu.
- **Emmen reporting** (independent review, finding M1; author's decision):
  the README now reports the prospective result first (frozen 2026-10-21
  version +1.21 °C, outside the pre-registered 0.5 °C) and splits the
  improvement into the two corrections: rest core 37.0 °C (literature norm,
  no free parameter; +1.02 → +0.80 °C median) and the fitness-scaled age
  effect (literature-based, anchors chosen after the Emmen analysis;
  → +0.40 °C). `criteria.json`: primary variant B3 (the suite definition
  since 2026-10-19), with the history.
- **`CORE_SENSOR.md` §5 "Real-time display and safety"** (author's request,
  2026-10-28): live display of estimated core temperature on watches and
  workplace alert systems, why the error is largest at high core
  temperature, the manufacturer's disclaimer, scarce validation of alerts,
  and consequences for clinics, events and the suite's own colour signal.
- **`CHECKSUMS.txt`** now lists only the files in the release (it previously
  also listed local `__pycache__`/`.pytest_cache` files; found by the
  independent review).
- **`CORE_SENSOR.md`** (author's request): the CORE sensor as field
  reference: how it works, validation studies and their bias, the Emmen
  analysis, interplay with the model's cold-skin error, recommendations for
  the clinics. README: caveats in the Emmen section, Known issues 9 (cold
  skin in cool weather) and 10 (CORE reference error).
- **Main menu** (`start_thermopoulos.py`, author's request): one clear choice
  between HESTIA (event or one runner), PYROX, Klimatos and FIT files (one run
  recomputed with HESTIA, or the Thermo Clinic chain), plus weather and R =
  report from an earlier calculation.
- **Reports for every part:** after each calculation the suite asks whether to
  make the report now; the report data are always kept as
  `*_rapportpakket.pkl` (`rapportpakket.py`) so the report can be made later.
  `run_hestia.py`, `run_pyrox.py`, `Klimatos_ClimateShift.py` and
  `run_loper.py` save the package; the report text itself is unchanged.
- **`fit_loop.py`:** one run from a FIT file (or a fit_lezer export) with the
  weather of that day: HESTIA recomputes it with the measured pace (variants
  B3 and B4) and compares with measured heart rate, core and skin
  temperature; Excel, figure and a short Word report. New test
  `test_fit_loop.py`.
- **`groep_lopers.py`** (menu 1 -> 3): a list of known runners (the Deelnemers
  sheet of a clinic) sent through a chosen run (place, date, start, distance,
  Data Engine weather: archive for the past, forecast for the next ~16 days),
  each with own body, pace and fitness (test value, else derived from an
  earlier FIT run as in the Emmen/Dam tot Damloop report, else estimated).
  Overview in Excel and Word, optional per-runner reports, report package.
  Checked against the Emmen -> Dam tot Damloop 2024 hindcast: L05 39.68
  (was 39.68), L10 38.65 (38.67), L12 39.06 (39.09) degC; the small
  differences come from passing the measured HR max. New test
  `test_groep_lopers.py`. The overview shows the end-of-run slowdown from the
  model's pacing loops (core above 38.5 degC, cardiac reserve below 2 L/min
  with integral term, RPE stop).
Also:
Klimatos liveability floor and hours-per-year projection by temperature
shift; JOS-3 cold-skin limit as a setting (off by default); clinic variant
B4 and the skin-temperature measure; corrected calibration note in the
Klimatos report. With default settings all model results are identical to
2026.10.25 (golden-output test). Calibration unchanged.

## [2026-10-27] Cold-skin limit as a setting; clinic variant B4; skin measure

Author's decision after the CORE literature review and the deep-dive into
the model in cool weather (report "Hoe nauwkeurig is de CORE-sensor bij
hardlopen?", 27-10-2026, chapter 7).
- **Finding.** In JOS-3 (Stolwijk) a skin colder than its set point strongly
  suppresses skin blood flow and sweating. When running in cool weather the
  model skin ends up ~9 K below set point and the core runs too hot: at 70 %
  VO2max 39.9 degC at 5 degC against 39.2 degC at 20 degC, whereas measured
  core temperature during exercise hardly depends on ambient temperature
  over a wide band (Nielsen 1938; Lind 1963). JOS-3 was validated only at rest
  (Takahashi et al. 2020). In Emmen 17-10 the model chest skin was 2.9 degC
  colder than the CORE skin reading. The error is below 0.1 degC from WBGT
  about 18 at race intensity (about 20 for slow running), so heat-risk
  results at events are hardly affected.
- `jos3_leeftijd.COLD_SKIN_LIMIT_K` (default **None = off**, bit-identical),
  `set_cold_skin_limit()`, environment variable `HESTIA_COLD_SKIN_LIMIT_K`
  for worker processes: limits the skin error to >= -x K in JOS-3's
  skin-blood-flow and sweating functions only. The value 2.0 K is the
  diagnostic value, not fitted; with it the Emmen model chest skin is 0.5
  degC colder than the CORE reading and the model peak core 0.06 degC above
  the CORE.
- `hestia_reconstructie`: variant **B4** = B3 with the limit at 2 K
  (exploratory, added after the clinic). `clinic_validatie` runs B1-B4 by
  default; the clinic report shows B4 and the measure `huid_borst_bias`
  (model chest skin minus CORE skin; CORE measures under the sensor).
  `criteria.json` version 2026-10-27: B4 and `huid_borst_bias` added as
  exploratory, existing limits unchanged.
- **Calibration check** (N=1000, seed 42, same populations, limit off vs 2 K):
  intercepts EHS (Boston) -8.93195 vs -8.93160, hospitalisation (DtD 2024)
  -8.11977 vs -8.11963, first aid -6.89633 vs -6.89617, EAC ln K 3.80310 vs
  3.80308; mean peak T_rect 39.2246/39.2246 (Boston) and 39.5073/39.5073 degC
  (DtD). Both reference events are warm, so the limit does not shift the
  calibration; no recalibration needed if it is switched on.
- New test `test_koude_huid.py`. Golden-output test unchanged (limit off).

## [2026-10-26] Klimatos liveability hours: projection by temperature shift

Author's decision: project the liveability hours to 2030 and 2040 with the
same method as the EHS-evolution module instead of extending the counts.
- `build_annual_maxima()` stores, for each 1995-2025 year, the raw hours that
  could become a liveability hour after warming (rural T >= 25 - 6 (UHI) - 12
  degC), and a new yearly value `T_air_warm_season` (`warm_season_tmax()`:
  mean daily maximum of the 25% warmest days, rural).
- `run_liveability_projection()`: every stored year is warmed by
  slope x (target year - year), with the Theil-Sen slope of
  `T_air_warm_season` over 1995-2025 (central; low and high from its 95% CI);
  `process_weather_data()` recomputes UHI, globe/MRT and wet-bulb, and
  `liveability_year_metrics()` counts the hours again; the result is the mean
  over the years (also the 10th/90th percentile). Unwarmed, it reproduces the
  observed mean exactly (tested).
- Humidity under warming is a setting, `LIVEABILITY_PROJ_HUMIDITY`:
  `constant_rh` (default, same as the EHS module: relative humidity
  unchanged, water vapour rises) or `constant_vapour` (RH falls). HEAT-Lim's
  evaporation limit depends on the vapour pressure, so the choice matters;
  constant water vapour gives fewer hours.
- `plot_liveability_hours()` shows this projection (diamonds with the
  low-high bar, square = mean of the unwarmed years); the least-squares
  extension remains only as a fallback. New Excel sheet
  `Liveability_Hours_Projection`; report section 9 describes the method and
  gives the table.
- Not yet run on real data in this environment (the ERA5 archive is not
  reachable from here); `test_leefbaarheid_uren.py` covers it on synthetic
  summers.

## [2026-10-26] Klimatos liveability: rest floor made visible; hours per year projected

Found by the author while reading the worst-hour liveability plot ("older
adults will have a very hard time after 2030").
- **What was wrong.** HEAT-Lim computes Mmax as rest plus the heat that can
  still be lost, so Mmax cannot fall below the resting rate (1.8 W/kg =
  1.47 MET). An hour that is worse gets Mmax = NaN ("not liveable") and
  dropped out of the yearly minimum (`nanmin`). For older adults the
  worst-hour Mmax has sat on that floor in 13 of 72 years (Amsterdam,
  most of them since 1990), so the plot could no longer show further
  worsening, and its trend line and projection ran below rest, which has no
  physical meaning.
- `plot_liveability_timeseries()`: floor drawn (shaded, "rest = floor"),
  trend line and projection clipped at the floor (`add_trend_projection(...,
  floor=)`), note under the plot with the number of years at the floor.
- New `rest_floor_met()`, `liveability_hours_trend()` and
  `plot_liveability_hours()`: hours per year below 3 MET and hours not
  liveable (even rest not sustainable), per profile, with a least-squares
  trend over 1995-2025 (same anchor as the event window) extended to 2030
  and 2040 with the 95% band of the slope, clipped at 0 h. Theil-Sen was not
  usable: the "not liveable" hours are zero in most years and Sen's slope is
  then 0 although Mann-Kendall finds an increase (p = 0.026); a log-linear
  (Poisson) fit was rejected for extrapolation (2040 band up to ~270 h).
  New Excel sheet `Liveability_Hours_Trend`; report section 9 has the floor
  note, the hours table and the projection table.
- Amsterdam (author's run of 25 Oct 2026), older adults, outdoors in the sun:
  hours below 3 MET 29 per year (1951-1980) -> 79 (1995-2025 mean) -> 107
  (2030) and 120 (2040); hours not liveable 0.5 -> 3.2 -> 8.8 and 11.6.
  Straight-line extrapolation, not a climate scenario; the trend in hours
  below 3 MET is not significant (Mann-Kendall p = 0.11).
- New test `test_leefbaarheid_uren.py`. No other result changed (golden test
  passes).

## [2026.10.25] Publication release

Prepared for public release after an independent review of the frozen
calibration version of 2026-10-24. **No model result changed**: a golden-output
test (`tests/test_golden.py`) compares weather pipelines, event engine, runner
module, clinic reconstruction, calibration reference weather and PYROX with
the 2026-10-24 version (relative tolerance 1e-9).

Code
- `thermal_env.py`: one shared implementation of the wind profile, Oke UHI,
  solar position, ISO 7726 globe temperature and MRT, geocoding and location
  choice, used by the Data Engine and Klimatos (each had its own copy; the
  copies differed only in input guards and were verified numerically identical
  on valid inputs before merging; the merged version keeps all guards).
- `hestia_model.py` split: the interactive console moved to
  `hestia_console.py`, the console figures to `hestia_model_plots.py`
  (old imports keep working). The physics core stays in one module because
  other modules patch its module-level settings at run time.
- No `input()` in library code: `load_weather_from_thermopoulos_excel()` takes
  a `timezone` argument instead of asking; `thermal_env.select_city()` takes a
  `choice` and asks only in an interactive terminal; the calibration script
  asks about a cached population only in a terminal.
- Reproducible by default: seed 42 at the user-facing entry points
  (`run_hestia`, console), `random` for a fresh draw.
- `jos3_leeftijd.py`: pythermalcomfort must be exactly 4.6.2; any other
  version stops with a clear error (a silently unpatched JOS-3 would change
  every result). Docstring corrected: functions are replaced in memory.
- Reports: absolute collapse probabilities rounded to 2 significant digits
  with the calibration band, and a note that they suit relative comparison.
- Wording: the Boston endpoint is "calibrated", not "validated"; all endpoint
  statuses PROVISIONAL.
- Portable paths: no fixed `/home/...`, `/mnt/...` or `/tmp/...` paths; tests
  write to temporary folders only.

Tests and packaging
- pytest (`tests/`), slow scripts marked `slow`, GitHub Actions workflow;
  `requirements.txt` is an exact lock of the tested set, `pyproject.toml`
  holds metadata, compatible ranges and pytest settings.
- Not shipped any more: `node_modules/` (run `npm install` for Word export),
  test images, superseded calibration result files, Word copies of the
  documentation, the assistant instruction file and the Dutch change summary
  of 2026-10-14.

Documentation
- `generate_klimatos_report.py`: outdated note "calibrated on reduced N"
  replaced by "calibrated on one reference event, N=5000".
- README: new section *Authorship and the role of AI assistance* (the author's
  ideas and decisions; Claude as programming and research assistant).
- README, TECHNICAL_REFERENCE, CHANGELOG and MANIFEST in English and up to
  date; new `DATA_SOURCES.md` (Open-Meteo CC BY 4.0, Copernicus ERA5,
  calibration targets) and `CITATION.cff`.
- Names of people from personal communications replaced by their institution;
  no personal data of runners or of the author; field results at group level
  only. Dam tot Damloop 2024 incident numbers credited as "data provided by
  GHOR Noord-Holland Noord and Le Champion".
- Third-party code: `HEATLim.py` is ASU/USYD HEAT-Lim (Guzman-Echavarria,
  Vanos et al.), CC BY 4.0, Zenodo doi:10.5281/zenodo.15642387; attribution
  in `THIRD_PARTY_LICENSES.md` (an earlier note in the code called it MIT).
- After a second independent review: the collapse-score weights are now stated
  as expert judgement (only the intercept is calibrated); remaining first names
  removed from docstrings; one switch `HESTIA_NONINTERACTIVE`; tests clean up
  their temporary files; pickle warning; Open-Meteo free-API terms
  (non-commercial) in `DATA_SOURCES.md`; SHA-256 checksums.

## [2026-10-24] Measured/forecast solar radiation first; DtD reference = real weather; recalibration (author's decision) — FROZEN VERSION

Details: `TECHNICAL_REFERENCE.md` §4.4 and §4.4.1.
- `hestia_model.radiation_series()`: Data Engine radiation/globe/MRT →
  measured or forecast ghi (globe and MRT computed from it) → cloud estimate
  only as last resort. Used by both simulation paths, `analyze_met_thresholds`
  and the 5-day WBGT export. `interpolate_weather` tolerates entries without
  the optional dicts.
- `load_weather_from_thermopoulos_excel` carries `solar_radiation`,
  `solar_elevation`, `T_globe`, `MRT`, `T_wetbulb`, `WBGT`, `UTCI`;
  `get_weather_forecast` requests `shortwave_radiation_instant`.
- Runner module, event reports and clinic reconstruction already used the
  Data Engine radiation: their results are unchanged (Emmen clinic and the
  per-runner DtD expectations included).
- `intercept_estimation.REF_CONDITIONS_DTD` replays
  `DtD2024_Amsterdam_hindcast.xlsx` (Data Engine hindcast 22-09-2024, raw,
  new file in the suite folder) through `hestia_bridge.build_interp_data`,
  instead of the synthetic 19.5→21.5 °C ramp without radiation. ERA5 gave
  89–99 % cloud, measured radiation was 450–550 W/m²; the cloud estimate
  gave ~145 W/m².
- Recalibrated (N=5000, mean seeds 42/43): hospitalisation −7.922109 (was
  −7.510106), first_aid −6.771391 (was −6.402039; sensitivity table
  refreshed), `EAC_LN_K` 3.803705 (was 3.786865). ehs unchanged
  (−8.892508): the Boston reference has no weather file; a 60-runner
  Boston calibration gives bit-identical results with the 23-10 and 24-10
  code.
- Check through the production path (`run_hestia.monte_carlo_adult`, real
  DtD file, N=2000, seed 42): hospitalisation 1.48/1000 (target 1.43),
  first aid 4.36/1000 (target 4.29), EAC 1.50/1000 (target 1.50).
- Warm test day (smoke-test weather −4 °C, WBGT 28.1), same population
  N=300, 23-10 code vs 24-10 code: collapse 40.7 vs 38.9 per 1000, EAC
  26.8 vs 23.3 per 1000.
- Test: `test_straling.py` (16 checks), added to `run_all_tests.py`;
  `test_plausibility_2026_10_14.py` intercept updated.
- Open (author decides): Data Engine `shortwave_radiation` is the mean of
  the preceding hour (Open-Meteo), stored at the hour stamp (~30 min lag).

## [2026-10-23] Rest core 37.0 °C and fitness/heat-dependent age decrement (author's decision)

Following the ThermoClinic Emmen of 17 Oct 2026 and two core analyses
(Word reports "Kernverschil_ThermoClinic_Emmen_2026-10-22" and
"Kernverschil_tweede_analyse_2026-10-23"). Details:
`TECHNICAL_REFERENCE.md` §4.1.2–4.1.3.
- `JOS3_REST_CORE_SHIFT`, `JOS3_REST_CORE_C` = 37.0, `_shift_rest_core()`:
  `maak_jos3()` shifts the deep nodes and core set points so that the pelvis
  core at rest is 37.0 °C (was 37.2–37.7 for the clinic runners).
- `jos3_leeftijd`: `FITNESS_CURVE_ENABLED`, `FIT_FULL_DECREMENT` 0.80,
  `FIT_NO_DECREMENT` 1.00, `HEAT_ACCLIM_REDUCTION` 0.5, `vo2max_norm()`,
  `person_factor()`, `set_person()`, `reset_person()`. `weight()` and
  `ci_factor()` scale with the person factor.
- Hooks: `calculate_indices_jos3_adult` (VO2max, age, sex, the event's
  acclimatization_factor); paediatric path `reset_person()`;
  `hestia_reconstructie.reconstrueer_varianten` (HESTIA/Garmin VO2max,
  hitte_gewend).
- Clinic, real weather, 9 runners: median peak +0.40 °C (was +1.02).
- Tests: `test_loper.py` adapted to the new rest behaviour (two checks
  rewritten, one added); `test_jos3_leeftijd.py` section 5 (8 checks).
- Recalibrated (N=5000): ehs −8.892508 (was −9.210416), hospitalisation −7.510106 (was −8.080096), first_aid −6.402039 (was −6.926663), EAC_LN_K 3.786865 (was 3.808518). Amsterdam test: median peak T_rect 39.18 (was 39.38), collapse 0.199/1000 (was 0.200). Hot test day: collapse at WBGT 22.6 / 26.3 / 28.1 now 0.60 / 5.1 / 32.6 per 1000 (was 1.19 / 10.8 / 46.4); EAC unchanged within 10 %.

## [2026-10-20, late] EAC-staan: core counted up to 38.3 °C, heat-independent base (author's decision)

Following the second EAC analysis (Claude Docs "EAC bij hitte — tweede
analyse"): the EAC curve was 5–10× too steep against field data. Details:
`TECHNICAL_REFERENCE.md` §4.3.6.
- `EAC_CORE_CAP = 38.3`: `eac_tolerance()` counts the core only up to the
  highest core temperature tested by Pearson 2017.
- `EAC_BASE_P = 0.0010`: `eac_probability()` = base + (1 − base)·Φ(…). EAC is
  principally postural (Asplund 2011); Naidoo 2022 found no WBGT effect at
  12–18.
- `EAC_LN_K` recalibrated to 3.808518 (seeds 42/43: 3.808401 / 3.808634;
  was 4.234274). `calibrate_eac_ln_k()` includes the base share.
  Hospitalisation and first_aid intercepts reproduced exactly (regression
  check); ehs not affected.
- `EAC_WBGT_VALID_MAX = 28`: new statistics `wbgt_race_max_p50` and
  `eac_buiten_bereik`. Above 28 °C the console and the event report
  (section 6, now "30 minutes after the finish") show "zeer hoog" ("very high")
  instead of a number (no field data). Below 28 °C the number carries
  "voorlopig: gekalibreerd op één referentiepunt, niet gevalideerd"
  ("provisional: calibrated on one reference point, not validated"); the
  runner report says the same. [2026-10-21] Wording corrected at the author's
  remark: the first version said "outside the validated range", which
  suggested the range below 28 °C was validated.
- Tests: `test_cv_ceiling.py` section 8, three new checks. `test_zweet_fix.py`
  now counts race records only (the finish zone runs on in the same JOS-3
  model).
- Results: Amsterdam test 1.22 EAC per 1000 (was 0.13). Hot test day by WBGT: 15.4 → 1.28, 19.0 → 1.88, 22.6 → 4.03, 26.3 → 12.4, 28.1 → 24.4 ("zeer hoog"), 31.7 → 97.7 ("zeer hoog"); before 0.36 / 2.8 / 19 / 107 / 231 / 615.

## [2026-10-20, evening] Finish zone with JOS-3 and EAC-staan (author's decision)

Following the study "Collaps na de finish" (option B). Full description:
`TECHNICAL_REFERENCE.md` §4.3.6.
- `PF_JOS3`, `simulate_post_finish_jos3()`: 30 min of JOS-3 after the finish
  or RPE stop in the finish-zone weather. Timeline: 5 min walking at 2.8 MET
  (`PF_WALK_MIN`, `PF_MET_WALK`), 5 min standing (`PF_STAND_MIN`), then
  sitting or lying. Sweat and drinking continue; after-glow on each drop in
  load; lagged heart.
- The 3 % standing deficit on CO_reserve was removed.
- EAC-staan: `eac_tolerance()`, `eac_probability()`, `EAC_K_SKIN`
  0.176 and `EAC_K_CORE` 0.387 (Pearson 2017), `EAC_K_DEHY` 0.20 (Schlader
  2015), `EAC_SIGMA` 0.35 (model choice), `EAC_LN_K` 4.234274 (calibrated
  to 1.5/1000, Naidoo 2022, on the DtD reference). Export `eac_kans`,
  `eac_staanbelasting`, `eac_tolerantie_min`; statistic `eac_per_1000`.
- The old EAC criterion is replaced in `individual_engine` (`eac_hit`,
  `eac_dose`, `eac_fraction` read EAC-staan) and kept as
  `eac_hit_legacy` / `eac_dose_legacy`. `hestia_loper` exports `eac_kans`.
- `intercept_estimation.py`: `calibrate_eac_ln_k()`, written to
  `intercept_estimation_eac.json` on every DtD run.
- Intercepts re-estimated: ehs −9.210416 (Boston, N=5000 seed 42; was −9.428980), hospitalisation −8.080096 (was −8.553130), first_aid −6.926663 (was −7.355230); the last two are the mean of DtD seeds 42/43.
- Amsterdam test (N=1000): 0.13 EAC per 1000, 0.20 collapses per 1000. Hot test day (N=200, warming steps): 22 °C 2.8, 26 °C 19, 30 °C 107, 36 °C 615 EAC per 1000. Above about 26 °C this is an extrapolation and not credible as an absolute number; bounding it is open for the author's decision.

## [2026-10-20] Collapse risk counts the finish zone (author's decision)

- `COLLAPSE_INCLUDES_POSTFINISH = True`, `collapse_extremes()`: the collapse
  logistic reads max T_rect and min CO_reserve over race + post-finish window;
  `intercept_estimation.run_calibration_simulation()` uses the same function.
- Export column `cvr_co_reserve_min_incl_postfinish`.
- At the old intercepts: Amsterdam 2.20 → 2.24 per 10,000 (200 runners); hot
  test day 29.5 → 40.8 %.
- Intercepts re-estimated (N=5000): ehs −9.151532 → −9.428980 (Boston, seed 42); hospitalisation −7.899772 → −8.553130 and first_aid −6.764406 → −7.355230 (Dam tot Damloop, mean of seeds 42/43). The Dam tot Damloop intercepts move most: on a short, fast course with a warm finish the finish zone carries a large part of the risk.
- Heart-rate level gap and cardiovascular after-glow: left until data from
  an event on a paved surface (author's decision).
- `test_cv_ceiling.py` section 7.

## [2026-10-20] Heart lags the load (author's decision)

- `CV_LAG_ENABLED`, `CV_TAU_RISE_MIN` = `CV_TAU_FALL_MIN` = 3.0 min (clinic 11 Oct;
  pilot 5.6 min as sensitivity), `cv_met_lag()`: the CVR module gets a
  first-order lagged MET; start at `PF_MET_RUST`.
- `simulate_post_finish(met_cv_finish=…)`: the lagged MET decays to rest after
  the finish or RPE stop instead of jumping.
- Amsterdam: post-finish CO_reserve median 1 min after the finish 11.1 → 4.3
  L/min. Hot test day (36 °C, 16.1 km): post-finish EHS conjunction 2.5 →
  11.5 %, EAC 1.0 → 1.5 %. Race values and `cvr_p_collapse_pct` unchanged;
  intercepts not re-estimated.
- `test_cv_ceiling.py` section 6. Full description: `TECHNICAL_REFERENCE.md`
  §4.3.4.

## [2026-10-19, night] Foundation repair, drinking bug, RPE from the CVR heart rate (author's decision)

After the suite assessment. Full description: `TECHNICAL_REFERENCE.md` §4.3.3.
- Foundation = clinic variant B3: `JOS3_PAR_FROM_BMR` (par = MET × 58.2 /
  BMR), `T_RECT_FROM_PELVIS` (pelvis core), `CHSI_CORE_FROM_PELVIS` (same core
  in the CVR module, beyond B3). The no-op `t_core[:] = 37.0` is removed.
  Helpers `jos3_par`, `jos3_t_rect`, `jos3_core_for_chsi`.
- Drinking bug: after the first drink nobody drank again (0.04 L/h). Now a
  thirsty runner drinks every step (`DRINK_EVERY_STEP_WHEN_THIRSTY`); intake
  0.42 L/h, net loss 1.8 % (Zouhal 2011: 2.3 %; Beis 2012: 0.55 L/h).
- `RPE_FROM_CVR_HR`: `calculate_adult_rpe_from_hr()`, Borg 6 + 14 × %HRR with
  the CVR heart rate; no separate heat penalty.
- Motivation sign bug in both RPE formulas fixed (motivated runners stopped
  earlier).
- Stop limit `rpe_stop_threshold()` = 19.5 + `RPE_STOP_MOTIVATION_SPAN` (2.0)
  × max(0, mf − 0.5) (domain choice).
- `WIND_ANGLE_AVERAGED = True` (model choice): the convective effect of the
  relative wind is averaged over all headings. A fixed per-runner angle let a
  runner with a tailwind equal to his speed run for hours at ~0.1 m/s air
  flow; with the repaired heat production this gave runaway T_rect at 13 °C
  (40.1 → 42.9 °C in 70 min). Amsterdam share > 40.5 °C 4.0 → 1.3 %.
- Boston calibration now with sampled pace over 42.195 km
  (`intercept_estimation.py`), like the event runs.
- Amsterdam 2026-10-18 (N=1000): start T_rect 36.6 → 37.2 °C; > 40 °C
  3.6 → 5.7 %; net fluid loss 2.7 → 1.8 %; RPE stops 65 (median 30 min) →
  27 (150 min); forced to slow 35 → 0; mean collapse risk 2.86 → 2.11 per
  10,000.
- Intercepts (fresh, N=5000): ehs −9.356118 → −9.151532 (Boston, sampled
  pace); hospitalisation −7.238066 → −7.899772 and first_aid −6.135430 →
  −6.764406 (Dam tot Damloop, mean of seeds 42/43).
- `test_cv_ceiling.py`: section 2 uses runners made to reach the ceiling (no
  drinking, no pacing, full motivation); new section 5 (37 checks in
  total).

## [2026-10-19, evening] Race length, RPE stop and after-glow on slowing (author's decision)

The three open points of the forced-ceiling entry below. Full description:
`TECHNICAL_REFERENCE.md` §4.3.2.
- `RACE_DISTANCE_MODE = True`: with a planned pace the race ends at the
  distance (Daniels & Gilbert speed from the current MET), not at the planned
  time; the last step is shortened to the minutes needed.
  `run_monte_carlo_adult` passes the whole window.
- `RACE_SWEEP_FACTOR = 1.25` (domain choice) with `race_window_hours()`, used
  in `run_hestia.py` (2×), `intercept_estimation.py` and
  `generate_event_report.py`.
- `RPE_STOP_ENDS_RACE = True`: the race ends at the RPE stop; the post-finish
  module follows the runner (no frozen rows).
- `SLOWDOWN_AFTERGLOW = True`: each MET drop adds
  `PF_DELTA_T_NAGLOED × ΔMET / (MET_initial − PF_MET_RUST)` to the JOS-3 core
  (model choice).
- New result fields `afterglow_c`, `distance_km`, `dt_min`; last-row fields
  `race_*`, `dnf_cutoff`, `stop_min`, `afterglow_*`; export columns
  `race_actual_h`, `race_extension_min`, `race_distance_km`,
  `race_finished`, `dnf_cutoff`, `gestopt_rpe`, `stop_min`,
  `nagloei_vertraging_totaal_c`, `nagloei_vertraging_max_c`.
- Amsterdam 2026-10-18 (N=1000, seed 42): 35 runners forced; race longer
  than planned median 1.8 min, P95 3.8, max 11.6; none swept; 65 RPE stops
  (median 30 min, now followed post-finish); after-glow median 0.005 °C, max
  0.40 °C (one runner in the crossed regime). Mean collapse risk 2.53 → 2.86
  per 10,000 (each at its own calibrated intercepts; 2.44 before 19-10).
- Finding: 6.5 % early RPE stops in mild weather, previously hidden by the
  freeze; to be reviewed by the author.
- Intercepts re-estimated: ehs −9.410130 → −9.356118; hospitalisation −7.244301 → −7.238066; first_aid −6.141658 → −6.135430.
- `test_cv_ceiling.py` section 4 (27 checks in total).
- Side finding, not changed: `jos3_model.t_core[:] = 37.0` is a no-op (the
  property returns a copy); runs start at T_rect ≈ 36.5 °C.

## [2026-10-19] Forced pace reduction at the cardiovascular ceiling (author's decision)

Author: CO_reserve has a hard limit at 0; a runner who reaches it slows down
whether he wants to or not. Full description: `TECHNICAL_REFERENCE.md` §4.3.1.
- `HESTIA_CVR_Module_v2.py`: new `CVRModel.met_at_ceiling()` (MET where
  VO2 = heat-reduced VO2max, i.e. CO_reserve = 0; 0 in the crossed regime
  where resting CO exceeds the reduced maximum).
- `hestia_model.py`: `CV_CEILING_FORCED = True`, `CV_CEILING_ANTICIPATE = True`
  (feed-forward on the ceiling's fall). MET is capped each step after the
  voluntary pacing terms. New result field `met_forced_reduction`; export
  columns `cv_plafond_stappen`, `cv_plafond_max_met`.
- **Domain choice to confirm:** `CO_RESERVE_CEILING_TOL = 0.05` L/min, helpers
  `at_cv_ceiling()` and `ceiling_depth()`. Used in every race-window
  conjunctive test (EHS race + post-finish, EHE, conjunction export,
  already-flagged check, `pct_true_ehs_criterion`, `pct_zero_or_negative`,
  `individual_engine` EHS/EHE and dose-scatter zone, Klimatos scatter). Deficit
  doses measure depth from this line. EAC and the post-finish TCF dose are
  unchanged.
- Amsterdam 2026-10-18 (N=1000, seed 42): 26 runners forced, largest cut
  1.13 MET; runners below −0.05 L/min 26 → 2; EHE 1.2 % → 0.3 %; mean
  collapse risk 2.44 → 2.33 per 10,000 at the old intercepts.
- Intercepts re-estimated (N=5000, seed 42): ehs (Boston) −9.492313 → −9.410130;
  hospitalisation −7.255277 → −7.244301 and first_aid −6.151324 → −6.141658
  (Dam tot Damloop; paired shift seed 42 ceiling on − off, added to the
  previous values). Amsterdam mean collapse risk at the new intercepts:
  2.53 per 10,000 (2.44 before the change): the ceiling lowers the tail, the
  recalibration to Boston restores the absolute level.
- New test `test_cv_ceiling.py` (19 checks), added to `run_all_tests.py`;
  test weather `testdata/Thermopoulos_TestAMS.xlsx` (Amsterdam forecast for 2026-10-18).
- Open limitations: slowing does not lengthen the race; the RPE stop freezes
  the state; JOS-3 shows no T_rect overshoot after slowing; one-step lag
  when the ceiling falls fast.

## [2026-10-17, late evening] Nocturnal recovery ON by default (author's decision)

Author: "The night is not something you simply switch off; night-time
conditions must always count."
- `run_pyrox.assess_population(use_nocturnal_recovery=True)` by default; the
  b/u/a console question and the side-by-side comparison of the previous
  entry are removed; the console prints the nights instead.
- `generate_pyrox_report.py`: section 1 states that the night counts;
  section 2b lists night minimum and sleep quality per day; all report plots
  (trajectories, feedback race, heat map, uncertainty band) get the same
  sleep-quality series (`sleep_quality=` parameter added in `pyrox_plots.py`;
  the uncertainty band shifts daytime temperatures only).
- Paris validation plot: solid = with nocturnal recovery, dashed = the
  paper's full recovery.
- `use_nocturnal_recovery=False` remains for `verify.py` (paper reproduction)
  and the conceptual three-regime plot (constant load).
- `test_nocturnal_recovery.py` updated (13 checks).

## [2026-10-17, evening] PYROX nocturnal recovery: offered, timing fixed, Paris 2003 re-checked

**Finding.** `use_nocturnal_recovery` existed but no script ever switched it
on (start menu, `run_pyrox.py`, reports, Klimatos): PYROX always assumed full
recovery every night. Effect on the smoke-test week (night minima 18→28 °C),
group 65–85 y: peak strain 0.92 → 1.50.

**Timing.** Day *d* in PYROX = exposure then recovery, so q[d] belongs to the
night after day *d*. The loader used the calendar-day minimum (mostly the
night before). New `t_night_min` = min over 18:00 d → 08:00 d+1 local;
fallback to the day's own minimum for the last day.

**Changes.**
- `thermopoulos_loader.py`: `t_night_min`, `NIGHT_WINDOW_*`, sleep quality
  from the night after.
- `run_pyrox.py`: console choice b/u/a (default both); `print_night_comparison`;
  `assess_population` records `nocturnal_recovery`, `sleep_quality`,
  `t_night_min`.
- `generate_pyrox_report.py`: section 1 states the variant; new section 2b
  (night minima, sleep quality, peak/danger/emergency without vs with);
  emergency text 95 % → 90 % (the code uses 0.90 × Σ_critical).
- `paris2003.py`: measured Paris-Montsouris Tmin and Tmax 1–20 Aug 2003
  (Météo-France station 07156 via meteociel.com; Tn of day J ≈ night before
  J), `paris_2003_night_min()`, `paris_2003_sleep_quality()`.
- `pyrox_plots.py`: Paris plot drew strain one day late (x = index + 1) —
  fixed; dashed lines with nocturnal recovery added.
- New `test_nocturnal_recovery.py` (12 checks); added to `run_all_tests.py`.

**Paris 2003.** 65–85 y: emergency 9 → 8, critical 10 → 9; 85+: day 5 both;
correlation with excess deaths 0.83 (65–85) in both. Baseline unchanged.
Making it the default is the author's choice (TECHNICAL_REFERENCE §3.5).

## [2026-10-17, afternoon] Follow-up of an external review (version 2026-10-16c)

An external written review (AI-assisted; received via the author) was checked
point by point against the suite. Confirmed and fixed:
- **PYROX DOI in README** was `rs-6826369`; the code and TECHNICAL_REFERENCE
  use `rs-8626369`, which Crossref resolves to the author's preprint ("A
  Control-Theoretic Framework for Dynamic Heat Risk Assessment…", posted
  2026-02-10). README corrected (two places).
- **"One weather pipeline feeds three models"** overstated: Klimatos fetches
  its own climate series. README reworded.
- **pytest**: `test_fit_lezer.py` called `sys.exit()` at module level, which
  aborts pytest collection. Now guarded by `if __name__ == "__main__"`, plus a
  `test_fit_lezer()` entry point.
- **Reproducible test procedure**: new `run_all_tests.py` (dependency check,
  each script in its own process, summary table; `--quick`).
- **Model risk vs diagnosis**: `generate_event_report.py` section 5 now states
  that the collapse risk is a calibrated model quantity and that the threshold
  criteria are screening criteria. Endpoint label `ehs` → "Model risk
  calibrated on clinical EHS (Boston Marathon, Breslow 2021)".
- **Calibration vs validation data**: Sewry 2017–2019 is reserved for the
  hindcast and is not used for calibration (the Sewry summary document was
  changed accordingly; the figures are already known, so the test is not blind).
- **Pace–VO2max correlation** re-measured: −0.835 (marathon), within sex
  −0.81/−0.78, against the copula's −0.63 (documented −0.764 was from before
  the ceiling). Documented in TECHNICAL_REFERENCE §4.6.2 as open; no change.
- **Version naming**: the suite folder is renamed to the release date
  (`HESTIA-PYROX-Suite-2026-10-17`); it still carried 2026-08-29.

Already fixed before the review arrived: the Boston EHS target (entry below).
Agreed but not changed now (planned after the clinic, or author's choice):
JOS-3 `par` = MET and the T_rect definition (variants B1–B3), heart-rate
dynamics, hindcast DtD 2017–2019, PYROX evidence status per group,
Klimatos ensemble size of 5, sensitivity to nocturnal recovery.

## [2026-10-17] Boston EHS target corrected: 9.0 → 4.5 per 10,000; reference fixed

**Finding (reported by the author, checked in Crossref and Semantic Scholar).**
The `ehs` endpoint — the default `ACTIVE_ENDPOINT` behind every HESTIA and
runner-module collapse risk — used p_obs = 9.0/10,000 with the reference
"Breslow RG et al. (2021) Am J Sports Med 49(10):2696–2703, Boston Marathon
2012–2019 pooled (8 editions), per finisher".
- That reference does not exist: in Am J Sports Med 49(10) pages 2689–2696
  and 2697–2706 are two ankle-surgery papers (Crossref).
- The real paper: Breslow RG, Collins JE, Troyanos C, Cohen MC, d'Hemecourt
  P, Dyer KS, Baggish A. Exertional heat stroke at the Boston Marathon:
  demographics and the environment. Med Sci Sports Exerc 2021;53(9):1818–1825,
  doi:10.1249/MSS.0000000000002652, PMID 33756522.
- It reports Boston 2015–2019 (5 editions, no 2012), 50 EHS in 136,161
  starters = 3.7/10,000 (exact Poisson 95 % CI 2.7–4.8). All cases occurred
  at races with mean WBGT 17–20 °C; higher risk under 30 y and in the first
  two start waves; sex not associated; ~1/3 hospital transport; 29 %
  post-treatment hypothermia; no deaths.
- 9.0/10,000 appears nowhere in it. The rev11 docstring (April 2026) also
  called 2017 "cool, low incidence", contradicting the suite's own reference
  scenario for 2017 (18→22 °C). The reference was listed under "Verified core
  references" in PROJECT_INSTRUCTIONS without having been looked up.

**Decision (author).** Target 4.5/10,000. Reasoning: the reference scenario
is one warm edition (Boston 2017), so the rate under those conditions exceeds
the 5-year mean; if all 50 cases fell in the 3 warmer editions (~81,700
starters) the rate is ~6.1/10,000 (95 % CI 4.5–8.1; own inference — the
per-year table of the full text has not been read). 4.5 lies at the top of
the pooled interval and the bottom of the warm-edition interval. To be
replaced by the 2017 rate once the per-year table is available.

**Changes.**
- `hestia_model.py`: `COLLAPSE_ENDPOINTS['ehs']` p_obs 4.5/10,000, label,
  source, notes; correction notes in the rev11 docstrings (history kept);
  reference list fixed; "Breslow's time-integrated thermal dose" (AUC
  comment) no longer attributed to Breslow (not in the paper).
- `intercept_estimation.py`: target, label, source, reference block.
- `pyrox_groups.py`: the "118–170 per 1,000 finishers (Breslow et al., cited
  above)" comment is marked as a wrong attribution (source still to be
  identified; no number depends on it).
- `generate_event_report.py`: docstring example of `documented_reference`.
- `hestia_model.py`: "Ronneberg K et al. (2021) Br J Sports Med 55(1):9-16" (EHS ≈ 10–20 % of
  heat incidents) marked NOT verified — not found in a literature search; only
  used as explanatory text, no number depends on it.
- Recalibration (Boston, N=5000, seed 42): ehs −8.795967 → −9.492313
  (expected shift ln(4.5/9) ≈ −0.69; measured −0.696 on the identical population). Raw values:
  `intercept_controle_2026-10-17.json`.
- Tests: `test_plausibility_2026_10_14.py` +2 checks (target, source); 32.
- Docs: README (recently fixed), TECHNICAL_REFERENCE §4.4, PROJECT_INSTRUCTIONS
  (facts; reference list with a look-up rule), MANIFEST, WIJZIGINGEN; Word
  versions regenerated.

**Effect.** Every absolute collapse risk based on `ehs` halves (factor
9/4.5); comparisons between days, start times or groups are unchanged; the
Dam tot Damloop endpoints (hospitalisation, first_aid) are unaffected.
Earlier reports (including the Amsterdam 2026-10-18 runs) used the old value.

## [2026-10-16, late evening] NSAID: no thermal effect (K_P_NSAID_FACTOR 0.50 → 1.0)

**Why.** A Radboudumc exercise physiologist (pers. comm. 2026-10-16) questioned the mechanism
"NSAID suppresses PGE2 and dulls the perception of heat, so the runner keeps
pace". Literature check (details in TECHNICAL_REFERENCE §8a):
ibuprofen, naproxen or aspirin alone do not change exercise core temperature
(Emerson et al. 2021 systematic review, 7 of 9 studies; naproxen at 35.7 °C
no effect); RPE and thermal sensation are unchanged (Veltmeijer, Bongers et
al. 2016; Nieman 2006). A ~0.3 °C *lower* Tc, consistent with a lower set
point, is shown only for rofecoxib (Bradford 2007) and ibuprofen +
paracetamol (Veltmeijer 2016). The documented NSAID risks are non-thermal:
gut barrier injury (van Wijck 2012) and hyponatraemia (Wharam 2006).

**Model test (Amsterdam synthetic weather, n=1000, seed 42, identical
participants).**

| | factor 0.50 | factor 1.0 |
|---|---|---|
| NSAID users: mean peak T_rect | 39.33 °C | 39.32 °C |
| NSAID users: ≥ 40 °C | 6.2 % | 6.2 % |
| NSAID users: collapse per 10,000 | 4.30 | 4.35 |
| whole field: collapse per 10,000 | 4.89 | 4.91 |
| NSAID users in hottest 25 | 12 (48 %) | 11 (44 %) |

Paired change in NSAID users' peak T_rect: −0.008 °C mean. The thermal pacing
term (0.10 MET/°C above 38.5 °C) is too weak at these temperatures for the
factor to matter. The NSAID over-representation in the tail persists at
factor 1.0, where the flag is inert, so it is chance: among the 25 most
intense runners the NSAID share across seeds 42–61 is 12–44 % (mean 24 %);
seed 42 is the highest.

**Changes.**
- `hestia_model.py`: `K_P_NSAID_FACTOR = 1.00` (author's decision; 0.50 only
  as sensitivity scenario); comments and docstring updated; the binomial
  draw is kept, so every population is unchanged; console label "NSAID flag
  (no model effect)".
- `generate_event_report.py`: row "% NSAID-gebruik in deze groep" removed
  from section 8 (sampling noise).
- `hestia_loper_rapport.py`: NSAID input row now says it has no effect on the
  computed temperature but does load gut and kidneys and raises the risk of
  low sodium.
- `individual_engine.py` imports the same constant, so the runner module
  follows automatically.
- Tests: `test_plausibility_2026_10_14.py` +3 checks (30).
- Control calibration (N=5000, seed 42): ehs −8.790142 (N=1000) → −8.795967 (N=5000, first production-scale ehs run, so this also absorbs N=1000 noise); DtD seed 42 shifted by +0.0108 (hospitalisation) and +0.0107 (first_aid) relative to the identical seed-42 run before the change; that paired shift is added to the two-seed means: hospitalisation −7.266031 → −7.255277, first_aid −6.162057 → −6.151324 (sensitivity table shifted the same way). Raw values:
  `intercept_controle_2026-10-16c.json`.
- Docs: README (issue 9, recently fixed), TECHNICAL_REFERENCE §8a (NSAID
  item rewritten; new item "thermal pacing is weak"), PROJECT_INSTRUCTIONS,
  MANIFEST, WIJZIGINGEN; Word versions regenerated.

## [2026-10-16, evening] Pace follows absolute fitness; DtD recalibration; documentation refresh

**Problem.** In `generate_base_population(sample_pace=True)` the Gaussian
copula (PACE_VO2MAX_CORRELATION = −0.63) coupled pace to the z-score of VO2max
*within the runner's own age/sex group*: `(vo2max − vo2max_mu)/vo2max_sigma`,
where `vo2max_mu` already includes the age correction 0.5·max(0, age−35).
A fit 62-year-old therefore drew the same pace quantile as a fit 30-year-old;
the age decline of VO2max never reached the finish time
(corr(age, finish) = 0.09; 60+ runners finished mid-field). a Radboudumc exercise physiologist
(pers. comm. 2026-10-16) expected clearly fewer 60+ runners among fast
finishers.

**Fix.** New helper `_pace_fitness_z()` with switch `PACE_FITNESS_ABSOLUTE = True`:
the z-score is taken against the sex-level distribution before the age
correction, widened by the spread of that correction
(`AGE_VO2_CORRECTION_MEAN = 3.31`, `AGE_VO2_CORRECTION_SD = 3.62` mL/kg/min,
population mean/SD of 0.5·max(0, age−35)). The overall pace distribution is
unchanged; only its allocation over age changes. The Boston fixed-pace path
(ehs calibration) does not use the copula and is unaffected.

**Measured (marathon, n=5000, seed 42).**

| | before | after |
|---|---|---|
| corr(age, finish time) | 0.09 | 0.22 |
| median finish 18–40 / 40–50 / 50–60 / 60+ y | 4:19 / 4:28 / 4:31 / 4:18 | 4:15 / 4:26 / 4:43 / 5:00 |
| median finish male / female | 4.15 / 4.76 h | 4.13 / 4.73 h |
| 60+ among 2:30–3:30 finishers | 4 | 0 |
| median %VO2max | 0.733 | 0.734 |
| share 60+ in sampled field | 1.3 % | 2.1 % |

Side effect: the rejection sampling of §4.6.2 used to discard proportionally
more older runners (an old runner paired with a young-runner pace is
implausible), so the 60+ share was depressed to 1.3 %. It is now 2.1 %, closer
to the documented age distribution (5045 → 5007 attempts for 5000 profiles).
Dam tot Damloop 16.1 km: corr(age, finish) 0.26.

**Amsterdam 2026-10-18, synthetic weather, n=1000, seed 42 (before → after).**
Median finish by age 18–40 4.28 → 4.19 h, 60+ 4.46 → 5.17 h; 60+ runners in
the hottest 2.5 % 3 → 1 of 25; tail median finish 4.0 → 3.89 h (the tail is
the fast runners); share with peak T_rect ≥ 40 °C 4.0 → 3.5 %; mean collapse
risk 4.69 → 4.89 per 10,000; min CO_reserve median 1.85 → 1.95 L/min.

**Recalibration (DtD endpoints).** hospitalisation and first_aid were
re-estimated with `intercept_estimation.py` (HESTIA_CAL_KEYS=dtd, N=5000,
seeds 42 and 43, mean). ehs (Boston fixed pace) unchanged at −8.790142.

| Endpoint | 2026-10-16 (variant C) | now |
|---|---|---|
| hospitalisation | −7.279916 | −7.266031 |
| first_aid | −6.175971 | −6.162057 |

Seed spread: hospitalisation 0.006, first_aid 0.004 (−7.2688/−7.2632 and −6.1643/−6.1598); the age–pace change shifts them by only ≈ 0.014. Raw values: `intercept_controle_2026-10-16b.json`.

**Tests.** `test_plausibility_2026_10_14.py`: two new checks (corr(age,
finish) > 0.15; 60–65 y median finish later than 18–40 y by > 0.3 h);
hospitalisation intercept check updated; 27 checks.

**Documentation refresh.** README (known issues 5 and 6 updated, new issues
9–12: NSAID mechanism, age effect size, too few very hot runners / flat
cool-side slope, hypothermia and 2.0 L/min threshold; *Recently fixed* list;
next steps), TECHNICAL_REFERENCE (§4.4 intercepts, new §4.6.4, §8 notes,
§8a known issues marked fixed or added), MANIFEST, PROJECT_INSTRUCTIONS
(established facts 2026-10-14..16), WIJZIGINGEN_2026-10-14.md, and all
Word versions in `docs_word/` regenerated.

## [2026-10-16] Gradual JOS-3 age decrement (variant C) and recalibration

Trigger: review of the Amsterdam 2026-10-18 run with Radboudumc
(Radboudumc). 7 of the 12 participants aged 60+ were in the hottest 2.5%
while their finish times were mid-field.

**Cause.** JOS-3 (pythermalcomfort, Takahashi et al. 2020) applies age as
steps: sweat signal x0.40-0.75 and skin vasodilation x0.31-0.91 from exactly
60 y; cardiac index x1.00/0.85/0.75/0.70 for <50/50s/60s/>=70. One runner,
3 h at 11 MET, 12 degC: T_rect 39.42 (59 y) -> 40.41 degC (60 y), plus +0.3
degC at 50 y. Still present in 4.6.2 (a model choice, not the #435 bug).

**Literature.** Larose et al. 2013 (PLoS ONE 8:e83148): heat-loss decrements
during exercise from 40-44 y. Bongers et al. 2014 (Age 36(6)): exercise-
induced core-temperature rise 1.2 vs 0.7 degC in 80- vs 60-year-olds.
Radboudumc (pers. comm. 2026-10-16): decline is gradual, from ~60 y onward in
most literature, rate unknown.

**Change (variant C, chosen by the author).** New `jos3_leeftijd.py`, activated on
import of `hestia_model.py` (so also in worker processes on Windows):
sweat/vasodilation decrement = 1 - w(age)(1 - JOS-3 factor), w linear 0 at
40 y -> 1 at 75 y; cardiac index linear through JOS-3's group values at the
mid-points 45/55/65/75 y. JOS-3's own magnitude kept; pythermalcomfort not
modified (two functions rebuilt from their source, anchors checked; on a
mismatch nothing is patched and a warning is printed). Identical to JOS-3
at <= 40 and >= 75 y.

Variants tested (prototype, pythermalcomfort 4.6.2):

| Variant | Largest jump | March 81 vs 60 y rise (obs. +0.5) | Larose 40-55 y (obs. +35-42% storage) |
|---|---|---|---|
| JOS-3 step | 0.99 degC in 1 y | -0.09 | -4..+2% |
| A 50->70 | 0.25 / 5 y | +0.09 | -4..0% |
| B 60->80 | 0.19 / 5 y | +0.16 | -4..-1% |
| C 40->75 | 0.22 / 5 y | +0.07 | -4..+3% |

**Known limitation.** The age effect is probably still too small: JOS-3
never lowers heat loss beyond its single >=60 factor, so neither the
middle-age effect (Larose) nor the 80-vs-60 difference (Bongers et al. 2014) is
reproduced. A variant continuing the decline past 75 needs own data.

**Effect.** Single runner (HESTIA, 2 h, smoke weather), peak T_rect
before -> after: 59 y 40.52 -> 41.05; 60 y 41.80 -> 41.09; 65 y 41.91 ->
41.34; 45 y 40.52 -> 40.60. Amsterdam (synthetic weather, n=1000, seed 42):
60+ in tail 6 -> 3 of 12; tail share 61-65 y 56% -> 22%; 50-55 y 4.9% ->
7.4%; field collapse 4.9 -> 4.7 per 10,000.

**Not affected:** PYROX (no JOS-3; age via group parameters, Paris 2003
calibration) and Klimatos liveability (HEAT-Lim, two fixed profiles 18-40 /
65+). Klimatos EHS evolution uses the HESTIA runner population (18-65 y):
small effect, as for the marathon. Known limitation in HEAT-Lim: no profile
between 40 and 65 y although Larose shows decrements from 40.

**Recalibration** (N=1000 Boston / 2 x N=5000 DtD, seeds 42/43):
ehs -8.809 -> -8.790142; hospitalisation -7.448 -> -7.279916 (seeds -7.286 /
-7.274); first_aid -6.295 -> -6.175971 (-6.181 / -6.171); first_aid
sensitivity table re-run. The DtD seeds now agree within 0.012 (were 0.22
apart): much of the earlier seed spread came from the few 60-65-year-olds
the step pushed into the tail. Raw values: `intercept_controle_2026-10-16.json`.

**Also:** `requirements.txt` -> `pythermalcomfort>=4.6.2` (issue #435 fix);
`test_loper.py` set-point test made version-aware (4.6.2 no longer shows the
bug). New `test_jos3_leeftijd.py` (12 checks). All tests pass.

## [2026-10-15, after the author's Amsterdam re-run] Report/plot corrections

Review of `HESTIA_Report_Amsterdam_2026-10-18_n1000` produced with the
corrected suite (collapse 0.73/1,000, EHE 1.0%, clinical 0.1% -- versus
3.43/1,000, 8.3%, 0.6% before).
- `pacing_reductie_pct` was computed against `implied_met`, which is BEFORE
  the training_offset (training_factor x 5% of MET). With training_factor
  0.5 every runner showed a spurious ~2.5% (report: median 3.5%). Now
  relative to the runner's own start MET (first step). Re-run with
  training/acclimatisation 0.5: median 1.0% / P95 2.7%.
- Report section 1 now shows training_factor / acclimatization_factor
  (passed from run_hestia.py). They change MET, RPE and sweat response and
  explain why the user's runs and the 2026-10-14 test runs (factor 0)
  differed in mean peak RPE (15.2 vs 17.0); a test run at 0.5/0.5 gives 15.1.
- Plot 5 (conjunctive scatter): the explanation box covered the x tick
  labels and x-axis label, and the two text boxes overlapped depending on
  matplotlib style. Layout is now measured in inches (box heights after a
  draw) and the figure height set from that; legend moved to upper right.

## [2026-10-15] Control round on the intercept recalibration

Repeat of the 2026-10-14 calibration to check it (all runs Newton-converged;
raw values in `intercept_controle_2026-10-15.json`).

1. **Reproducibility bug found and fixed.** Two identical seed-42 runs gave
   ehs -8.8081 vs -8.8091. Cause: the drink size inside each participant's
   simulation (`np.random.uniform(120, 180)` g) was drawn from the RNG state
   the Pool workers inherited, in scheduling order. `worker_monte_carlo_adult`
   now seeds per participant from the participant's own profile (CRC32 of
   height/weight/age/vo2max/pct_vo2max/wind angle). Two runs are now
   bit-identical, serial or parallel.
2. **Seed spread at N=1000** (seeds 42/43/44):
   ehs -8.809 / -8.778 / -8.784 (range 0.03 -- stable);
   hospitalisation -7.483 / -7.257 / -7.929 (range 0.67, ~2x in odds);
   first_aid -6.318 / -6.152 / -6.502 (range 0.35).
   The DtD endpoints rest on the 0.3-1.1% of participants above 40.5 degC,
   so N=1000 is too small for them.
3. **DtD at N=5000** (seeds 42/43): hospitalisation -7.557 / -7.339,
   first_aid -6.370 / -6.219. Stored = mean of the two logits (approximates a
   pooled N=10,000 fit): **hospitalisation -7.448264, first_aid -6.294638**
   (sensitivity table likewise averaged). Residual uncertainty ~+/-0.1-0.2.
4. **ehs with the final code** (N=1000, seed 42): **-8.809350**.
5. `intercept_estimation.py`: `HESTIA_CAL_SEED`, `HESTIA_CAL_KEYS` (calibrate
   one reference scenario only); report/sensitivity steps skip endpoints not
   in the subset.
6. `test_plausibility_2026_10_14.py`: +3 checks (worker reproducibility,
   stored intercepts) -- 25 checks. All other tests pass.

## [2026-10-14, second round] Integral pacing ON, ceiling in calibration path, intercepts recalibrated

Decisions by the author: Daniels-Gilbert ceiling accepted; post-finish after-glow
0.40 degC total is the intended value (fix stands); integral pacing term ON.

- `K_I_PACING_CV = 0.02` (was 0.0). Effect measured in the first round:
  WARM collapse 56 -> 46 per 10,000, CO_reserve P05 -1.53 -> -0.88, pacing
  reduction P95 4.5% -> 8.9%; AMS essentially unchanged.
- Duration ceiling now also applied in `generate_base_population()`'s
  fixed-marathon-pace path (met_value=None, sample_pace=False) -- the path
  `intercept_estimation.py` uses for the Boston/ehs calibration population.
  Duration = the runner's fixed pace (5:00 / 6:00 min/km) over 42.195 km;
  only vo2max is redrawn. That population had 13.5% at >=85% VO2max; now
  median 0.685, max 0.79, demographics 57% male / median age 39.
- `intercept_estimation.py`: the DtD block now records `sample_pace=True`,
  `event_dist_km=16.1` and widens the window, matching how the 2026-09
  hospitalisation/first_aid values were documented as being produced (the
  script as shipped silently used sample_pace=False). `HESTIA_CAL_N` and
  `HESTIA_CAL_NONINTERACTIVE` environment variables for unattended runs.

### Intercept recalibration (N=1000, seed 42, Newton, converged)

| Endpoint | Stored | Snapshot 2026-10-10 model | Current model |
|---|---|---|---|
| ehs (Boston) | -8.803572 (07-27, N=200) | -9.553528 | **-8.808083** |
| hospitalisation (DtD) | -7.829262 (09, N=800) | -8.061109 | **-7.482225** |
| first_aid (DtD) | -6.707273 (09, N=800) | -6.908951 | **-6.316693** |

The stored values were already stale before this round (CVR below-zero
change 2026-10-04 and sweat fix 2026-10-09 post-date them): the old ehs
intercept overstated risk ~2x in odds under the snapshot model. The new ehs
value landing next to the old one is a coincidence of two opposite shifts.
first_aid sensitivity table re-run as well. All three remain PROVISIONAL
(N=1000, not production scale; no bootstrap CI run).

## [2026-10-14] Plausibility fixes after review of the Amsterdam 2026-10-18 marathon run

Trigger: review of `HESTIA_Report_Amsterdam_2026-10-18_n5000` + its Excel
export (marathon, `sample_pace=True`, seed 42). At WBGT 9-11 degC the run
gave 76.9% "decompensation risk", 8.3% EHE, 0.60% clinical criterion and a
collapse rate of 34/10,000 (3.8x the Boston-pooled calibration target).
The per-participant export showed the dominant driver directly:
`pct_vo2max` correlated r=-0.85 with minimum CO_reserve; 28.5% of the
field ran at >=85% VO2max and 13.8% at >=90% for 3-5 hours.

### 1. Duration-dependent intensity ceiling (`hestia_model.py`)
- New `sustainable_vo2max_fraction(duration_min)`: Daniels & Gilbert (1979)
  drop-dead curve (same source the module already uses for VO2-pace),
  ~0.86 at 90 min, ~0.82 at 3 h, ~0.81 at 4 h; capped at 0.95.
- `generate_base_population(sample_pace=True)`: a (vo2max, pace) pair whose
  required intensity exceeds the ceiling for that runner's OWN duration is
  redrawn. **Only the fitness/pace pair is redrawn, for the same person**
  (gender, age, body unchanged). The previous whole-draw rejection had
  silently shifted the field (marathon: male 58% -> 62%, median age 40 -> 37;
  with the ceiling it would have become 68% / 36). Now 58-59% / 39.
- Economy noise (sigma 0.04) is truncated at the ceiling (redrawn, not
  clipped) -- no pile-up.
- Switch: `USE_DURATION_INTENSITY_CEILING = True` (False = previous behaviour).
- Not applied to the shared-`met_value` path (no per-person duration there),
  so `intercept_estimation.py`'s calibration population is unchanged.
- Measured (marathon, n=5000, seed 42): %VO2max median 0.79 -> 0.73,
  P95 0.94 -> 0.80, share >=0.85 28.5% -> 0%. Pace-vo2max r = -0.82
  (was -0.74; literature range quoted in TECHNICAL_REFERENCE 4.6.1: 0.63-0.84).
  Finish-time medians: men 4:09, women 4:46 (was 4:01 / 4:37).
- [flagged for review] Daniels-Gilbert is an all-out-race curve of trained
  runners; used as an upper bound, not a target.

### 2. Post-finish after-glow units error (`simulate_post_finish`)
`warmte_in = PF_DELTA_T_NAGLOED * exp(-t/tau) * dt` treated the documented
"peak amplitude 0.40 degC" as a rate (degC/min): total after-glow was
0.40 x tau = 0.80 degC, plus ~13% Euler overshoot at dt=0.5 -> ~0.90 degC.
Effect in the Amsterdam export: post-finish peak > race peak for 99.2% of
participants, +0.53 degC on average; >42 degC count 2 -> 7.
Fixed with the exact per-step integral; total after-glow now equals
PF_DELTA_T_NAGLOED. [flagged for review] If 0.80 degC total was intended,
set PF_DELTA_T_NAGLOED = 0.80. Note: PF_POOLING_FRAC_OF_COMAX (0.06) and the
Falmouth-2015 post-finish check were tuned with the old after-glow.
The collapse z-score uses the race peak only, so the intercepts are not
affected by this fix.

### 3. Optional integral term in the CV pacing loop (default OFF)
`K_I_PACING_CV = 0.0` (off). Background: the existing CV pacing term is
P-only on met_initial; with the model's own dCO/dMET ~1.15 L/min per MET,
kp_cv = 0.10 gives a loop gain of ~0.12 (a runner at CO_reserve -3 settles
near -2.5). An I-term on |CO_reserve| below 0 removes the steady-state
error; decays above CO_RESERVE_PACING_THRESHOLD (tau 30 min); anti-windup
at 40% of met_initial. Tested at 0.02 (see table): affects only the tail.
Switched ON in the second round (see above). Known limitation unchanged: with sample_pace the
exposure duration is fixed by the sampled pace, so slowing down does not
lengthen the race.

### 4. Report and export (`generate_event_report.py`, `run_hestia.py`,
`hestia_plots.py`, `hestia_model.py`)
- Section 1: distance; actually simulated window (widened duration);
  simulated %VO2max/MET distribution; finish-time distribution.
- Section 2: covers the whole widened window.
- Section 3: per-participant PEAK values instead of "end of window" (with
  sample_pace the last timestep only contained the slowest runners);
  peak incl. post-finish; pacing reduction; `percent_ehbo` (never existed,
  always n.b.) replaced by the screening flag under its real definition.
- Plot 1: "% First Aid" relabelled "% screening-vlag (geen EHBO-voorspelling)";
  caption explains it and the shrinking tail-mean denominator.
- Section 8: tail-group mean peak was always n.b. (time series whose last
  value is NaN) -- now mean of members' own peak.
- Section references 10 -> 11 fixed; "gevalideerde criteria" -> "bestaande
  (conjunctieve) criteria"; section 11 states that both criteria are
  simultaneous, EHE race-only, clinical race + 10 min post-finish (explains
  30 = 23 race + 9 post-finish - overlap in the Amsterdam run).
- Collapse histogram: log-spaced bins, log axes.
- Excel export: new columns `pace_min_per_km`, `finish_time_h`,
  `pct_vo2max_ceiling`, `pacing_reductie_pct`, `max_t_rect_incl_postfinish`.

### Plausibility check (synthetic weather; marathon; sample_pace; seed 42)
AMS = weather rebuilt from the report table (T 9-13 degC, RH 70-85%, wind
3-5 m/s, MRT 12-30 degC). COLD = 3-7 degC overcast. WARM = 18-29 degC sunny.

| Metric | AMS before | AMS after | COLD before | COLD after | WARM before | WARM after | WARM after + K_I 0.02 |
|---|---|---|---|---|---|---|---|
| n | 1000 | 1000 | 1000 | 600 | 1000 | 600 | 600 |
| %VO2max median / P95 | 79 / 94 | 73 / 80 | 79 / 94 | 73 / 80 | 79 / 94 | 73 / 80 | 73 / 80 |
| min CO_reserve median (L/min) | 1.36 | 1.89 | 2.16 | 2.97 | 0.18 | 0.23 | 0.22 |
| min CO_reserve P05 | -0.49 | 0.24 | 0.18 | 1.09 | -2.08 | -1.53 | -0.88 |
| % CO_reserve < 0 | 10.9 | 2.0 | 2.5 | 0.2 | 41.2 | 35.0 | 35.7 |
| % CVS-index > 0.9 | 64.4 | 49.5 | 46.5 | 19.0 | 91.4 | 89.3 | 89.0 |
| Peak HR median | 170 | 164 | 164 | 156 | 177 | 175 | 175 |
| Post-finish minus race peak (degC) | +0.56 | +0.10 | +0.59 | +0.16 | +0.75 | +0.28 | +0.27 |
| Clinical criterion post-finish % | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 | 0.17 | 0.50 |
| Collapse mean per 10,000 | 5.7 | 5.1 | 3.1 | 2.1 | 65.9 | 56.3 | 45.7 |

Ordering COLD < AMS < WARM preserved; COLD near the intercept floor
(1.5/10,000). The synthetic AMS weather does not reproduce the user's own
run exactly (that export had mean water loss 3.5% and mean peak RPE 16.1,
here 2.2% / 18.0 with identical population sampling) -- the local working
copy may differ from the 2026-10-10 snapshot these fixes were made against.

Still open (not changed): the 2.0 L/min "decompensation risk" threshold
flags ~50% of the field even at WBGT ~11 degC (24% at 5 degC), so it has
little discriminating power for marathon effort; PACE_MIN_PER_KM_CEILING
(7.45, a DtD 2-h limit) is not distance-scaled, so 5% of a marathon field
sits at exactly 5:14.

Tests: new `test_plausibility_2026_10_14.py` (22 checks). All existing
tests pass: suite_smoke_test, verify, test_recent_features (27/27),
test_individual_engine (10/10), test_cvr_freeze_fix, test_new_modules,
test_end_to_end, test_uncertainty, test_zweet_fix, test_loper, test_clinic.
Full report pipeline (Monte Carlo -> Excel -> 11 plots -> Markdown -> .docx)
run end to end.


## [2026-10-13] README rewritten for GitHub; LICENSE added

- `README.md` rewritten: what the suite is, status (research software, not
  validated for operational warnings), a table of known issues, the
  validation set-up and preliminary results, next steps, quick start, licence.
- The long file list and session history of the old README moved to
  `MANIFEST.md` and this changelog. `LICENSE` (MIT) added.

## [2026-10-12] Data Engine fixes, start menu, mode B with a separate weather file

- **End of daylight saving time.** Fetching the 7-day forecast around
  25 Oct 2026 failed ("Cannot infer dst time"): Open-Meteo returns the
  repeated 02:00 hour once. `Thermopoulos_Data_Engine._lokaliseer()` now tries
  `ambiguous='infer'` and falls back to summer time (as `individual_engine`
  does). Open: `hestia_loper._zoek_blad()` still uses 'infer' (only relevant
  for an event in exactly that night).
- **Coastal correction only at the coast.** An inland ERA5-Land grid cell
  5.1 km from the location (just above the 5.0 km threshold) switched on the
  coastal correction (up to +3 °C around noon). Inland that distance is
  normal (up to half a cell diagonal, ~6.5 km). `main()` now asks whether the
  course is coastal (`KUSTLOCATIE`); other callers keep the old behaviour.
- **Empty archive.** A custom historical period not yet in the ERA5 archive
  (~5 days behind) came back empty and crashed the processing; now a clear
  message with the date on which it can be retried.
- **Start menu** `start_thermopoulos.py`: every part of the suite in the right
  order (weather -> analyses; clinic steps a -> b -> c -> d), with order
  checks for the clinic chain. Remembers only folder paths
  (`~/.thermopoulos_start.json`).
- **Mode B with a separate weather file** (`clinic_validatie.vergelijk(...,
  weerbestand=...)`, `--weer`): reconstruct with archive weather without
  touching the participant file (which would break its checksum). Output in
  `validatie_uitvoer_<weather file>`; the difference between both runs is the
  weather-forecast error.

## [2026-10-10] Exploratory measures of level and dynamics; heart-rate dynamics

- New `dynamiek.py`: per runner, for model and CORE alike, a first-order
  system with dead time driven by the measured effort (gain K, dead time,
  tau; tau separately for rise and fall), peak within main segment + 20 min,
  and the share of minutes with heart rate staying high while effort drops.
- `clinic_validatie.py` / `clinic_rapport.py`: these measures per variant;
  `criteria.json` (2026-10-10) with exploratory measures without limits.
- Heart rate as output (`dynamiek.hartslag_dynamiek()`): in the pilot the
  measured heart-rate tau was 5.6 min against 0.6 min in the model, and after
  the main segment the heart rate stayed ~22 /min above the model: the CVR
  module restores the reserve almost at once when effort drops.
- Damping: no overshoot in JOS-3, CORE or heart rate (overdamped). The
  model's pacing loops have a loop gain of 0.03–0.1 per step.
- Design recorded (TECHNICAL_REFERENCE §8a), not built before the clinic:
  dynamic cardiac reserve, possibly a slower fall of T_rect, then
  recalibration. Frozen validation version: `HESTIA-PYROX-Suite-2026-10-10-validatie`.

## [2026-10-09] FIT reader, clinic validation chain, sweat rate per step

- **`fit_lezer.py`** reads Garmin/CORE FIT files with `fitdecode` and keeps
  only an allow-list of fields (GPS, serial numbers, user profile, HRV and all
  unknown fields are dropped); clock time becomes seconds from the start;
  altitude only relative to the start; output named by a chosen code (Garmin
  file names contain e-mail addresses and are never copied).
- **CORE quality field decoded** (CORE BLE Service Specification v2.2 and
  CORE developer documentation): lowest bits 0 invalid … 4 excellent; +16 =
  the sensor uses a heart-rate signal (sports algorithm). Without heart rate
  the estimate during hard exercise is much poorer. One of the two pilot
  recordings had a heart-rate signal only 2 % of the time and an
  implausible post-exercise fall (39.2 -> 37.3 °C in 8 min): excluded from
  validation. The Garmin VO2max estimate (message 140, field 7, undocumented)
  is read with a warning.
- **Clinic validation chain** (new files only): `clinic_invoer.py`,
  `inspanning_uit_fit.py`, `hestia_reconstructie.py`, `clinic_validatie.py`,
  `clinic_rapport.py`, `criteria.json`, `test_clinic.py`. Enforced order:
  `voorspel` (mode A, frozen with timestamp, participant-file hash and suite
  fingerprint) before `vergelijk` (mode B, three pre-registered variants
  B1/B2/B3).
- **Sweat rate per step** (`calculate_indices_jos3_adult`): the sweat rate is
  now the mean over the current step's minutes, not over the whole history,
  which lagged behind rising sweating (19–28 % too little fluid loss). Median
  net dehydration 1.30 -> 1.58 % (22 °C) and 1.52 -> 1.86 % (30 °C);
  T_rect unchanged. New test `test_zweet_fix.py`.

## [2026-10-08] JOS-3 set-point repair (error in pythermalcomfort 4.6.0)

- **Found** in test runs for an older, tall, light runner: T_rect stayed at
  37.0 °C during a 1:45 run. JOS-3 derives its set points from the operative
  temperature at which PMV = 0 for 1.25 × BMR; for a low BMR per m² (older,
  tall and light people) that temperature lies above 30 °C, `pmv_ppd_iso()`
  returns NaN (ISO 7730 limits) and the core set point falls to ~35.5 °C
  (NaN from ~86 y). The whole run then regulates around a core ~2 °C too low.
- **Repair** `hestia_model.maak_jos3()`: if the pelvis core set point is
  < 36.5 °C or NaN, the same equilibrium is recomputed with the PMV = 0
  temperature found by bisection without the ISO limits. Where JOS-3 was
  right nothing changes. Works with pythermalcomfort 3.x and 4.x.
- Population runs (age 18–65) are hardly affected; the runner module is, for
  every runner from ~70 y. Reported upstream (fixed in pythermalcomfort
  4.6.2, issue #435).
- Also: `ResourceWarning: unclosed file` from `weer_uit_excel()` fixed; the
  runner module caps an over-ambitious planned pace at 95 % VO2max for the
  distance and finish time too (`vo2_anker()`, `haalbaar_tempo()`).

## [2026-10-06] Personal runner module (`hestia_loper`)

- New `hestia_loper.py`, `hestia_loper_plots.py` (9 figures),
  `hestia_loper_rapport.py` (Dutch Word report), `run_loper.py`,
  `loper_invoer_voorbeeld.json`, `test_loper.py`: one runner enters own data
  and gets a risk analysis (Roberts dose, TCF, point of no return, EHE/EAC,
  collapse probability, dehydration, pacing, finish time), a traffic-light
  signal with reasons, a pace sensitivity and an Excel export. No physiology
  duplicated: everything runs through `individual_engine.py`.
- Backward-compatible additions: measured `hr_max`/`hr_rest` in
  `RunnerProfile`; `weather_override` and `profile_hook` in
  `run_individual_assessment()`. T_rect, CO_reserve and HR of three reference
  profiles bit-identical to the previous version.
- Findings recorded for review: missing weather data were computed silently
  as NaN in the population paths; the last partial 10-min step was dropped;
  the post-finish after-glow was applied as a rate (integral 0.8 °C instead of
  the documented 0.40 °C; fixed 2026-10-14).

## [2026-10-05] Documentation check

- MANIFEST and CHECKSUMS completed; outdated code comments corrected (source
  of K_P_PACING: Ely BR et al. 2010, not the non-existent "Ely 2007").

## [2026-10-04] CVR module below zero (author's request)

- Only for an effort fraction f > 1 (beyond the heat-reduced VO2max); above
  zero nothing changed. The clip of f at 1.15 was removed (it made the reserve
  below zero non-monotonic); heart rate capped at HR_max (was 1.05 × HR_max,
  González-Alonso & Calbet 2003); below zero CO_reserve = −g0 × (VO2 −
  VO2max_heat). MODEL CHOICE, NOT VALIDATED. Earlier TCF numbers belong to the
  old module.

## [2026-10-01] Review follow-up

- Half-hour clamp in `thermopoulos_loader.get_hourly_weather` fixed: a start at
  09:30 now uses the weather interpolated between 09:00 and 10:00 (before: the
  next full hour for the first 30 minutes).
- `test_recent_features.py` added; minimum Python version recorded;
  `test_pyrox_report.py` uses a temporary folder.

## August–September 2026 (condensed)

The original log of this period was written in Dutch. It is condensed here to
one line per entry; the full original is kept with the author's frozen
calibration archive.

**September 2026**
- 2026-09-11 — Last research round of the session: the "immune" PYROX groups
  re-checked; all 23 population groups examined (3 paper-validated prototypes
  untouched; 20 extrapolated groups each checked against literature: 8
  corrected, 5 confirmed, the athlete/worker tier documented with usage flags).
- 2026-09-11 — VO2max lower bound derived from the organisational time limit;
  the correct fix is rejection sampling instead of clipping (`sample_pace`).
- 2026-09-11 — Cardiovascular outcomes of `sample_pace` checked against field
  data; automatic circularity warning added to the event report.
- 2026-09-11 — Two crashes from live runs fixed (`plot_adult_results()` with
  `sample_pace=True`; `hestia_bridge._summarize_results()`).
- 2026-09-11 — Documentation also as Word files; two PYROX block diagrams
  (causal-loop and control-engineering notation) with a block-by-block
  explanation; three connection errors and a missing clip in the diagram fixed.
- 2026-09-11 — `sample_pace`: individual pace, MET and exposure time instead of
  one value for the whole population.
- 2026-09-11 — `run_pyrox.py`: group choice in the console.
- 2026-09-11 — Klimatos liveability matrix: the white gap was an unnamed third
  zone, not a rendering error.
- 2026-09-11 — `equilibrium_strain()`: "safe" and "runaway" returned the same
  `None`; now distinct.
- 2026-09-11 — "Two loops racing each other" was a wrong reading of the PYROX
  model: there is one reinforcing loop.
- 2026-09-11 — Klimatos: MET from pace was self-calibrating, now
  physiologically derived (ACSM).
- 2026-09-11 — Adjustable event distance (HESTIA, PYROX console, Klimatos).
- 2026-09-11 — Wind profile: the "urban" terrain option silently gave 0 m/s
  wind (z0 equal to the 1.5 m target height); guarded.
- 2026-09-06 — UHI applied without a matching humidity correction; RH now
  follows the warmer urban air at constant vapour content.
- 2026-09-06 — Rural WBGT/UTCI computed and shown next to the urban values;
  report states that air temperature is the UHI-corrected urban value;
  meteorological conditions added to the HESTIA report.
- 2026-09-06 — Conjunctive-risk scatter plot: explanation table, EHE threshold
  and zone, and the medical meaning of EHE/EHS added.
- 2026-09-05 — Root cause of "empty plots": missing source data at
  `forecast_days=16`, not a simulation bug. Three NaN-related crashes from a
  mild scenario fixed, and a silent corruption of population statistics found.
- 2026-09-01 — All eleven HESTIA plots embedded in the factual report with
  plain-language explanations; Klimatos report extended with plots; two column
  name bugs and a section-3 bug (27 rows instead of 1) fixed.

**August 2026**
- 2026-08-31 — Node fallback after repeated WinError 2; `node_modules`
  bundled in the zip at the time (no longer bundled since 2026-10-25).
- 2026-08-30 — Fourth report generator (`generate_pyrox_report.py`); Word
  export (.docx) for all report generators; `TECHNICAL_REFERENCE.md` written.
- 2026-08-29 — Large reconciliation: the Streamlit branch merged; README
  updated (Klimatos was missing).
- 2026-08-28 — Third report generator (trial): `generate_recommendation_report.py`,
  with an explicit baseline/reference period and a chapter on choosing a
  responsible date; section 7 explains the distance to the threshold;
  documentation files restored after an own clean-up error.
- 2026-08-27 — New report generator `generate_klimatos_report.py`.
- 2026-08-26 — Klimatos.ClimateShift integrated as an independent second entry
  point; section 9 (Falmouth EHS / EHE / clinical criterion) in the event
  report; geocoding fix; explicit KNMI forecast model with automatic fallback
  outside the Netherlands/Belgium.
- Undated August entries (in order of the original log, newest first):
  `run_hestia.py` gave only a demo when run directly; Excel output did not land
  in the suite folder; conjunctive criterion as a time integral (plot 8 and the
  individual plot); plot 7 (top-10 T_rect and bottom-10 CO_reserve, race +
  post-finish); plots added; deduplication on Windows; activity/clothing table
  in the CLI; the CVR/tail-plot version of HESTIA became the suite version, with
  a bug fixed in `HESTIA_ControlFailure_Module.py`, `run_hestia.py` rewritten
  for the rev10 contract and a Monte Carlo step in the smoke test; post-finish
  TCF dose was silently held at zero; "Marathon, competition pace" is not a
  calibration-consistent choice; the chosen activity/MET did not drive the
  Monte Carlo population; strong sex distribution in the extreme tails
  (observation, not a bug); identical collapse risk for all 1000 participants
  explained (no trigger crossed); body-fat percentage sampled per individual
  (was fixed 25 %/15 %); PYROX groups recalibrated on direct thermoregulation
  literature (obesity, cardiovascular disease, unacclimatised travellers,
  pregnancy trimesters [structural], children/youth, severe mental illness,
  dementia, chronic comorbidities, physical disabilities, medication-impaired,
  outdoor/indoor workers, middle-aged); HESTIA uses Thermopoulos' own solar
  radiation and MRT; WBGT/UTCI chain closed on Thermopoulos' own values; a time
  zone bug in the previous fix found in a real hindcast; Environmental Thermal
  Indices panel rebuilt; three cumulative-dose plots added (AUC_klinisch,
  AUC_thermisch, CO_reserve deficit dose); pacing also responds to
  cardiovascular load; two bugs found in the first real hindcast (Dam tot
  Damloop, Amsterdam, 22 Sept 2024).

## [2026-07] New: generate_event_report.py -- fixed, factual report template

Added at the user's explicit request, ahead of running Utrecht, Enschede,
Leiden, and Maastricht marathon simulations: a standardized report
generator (`generate_event_report.py`, `generate_report()`) that turns any
`monte_carlo_adult()` output into a structured Markdown report with a
FIXED section order, so reports from different events are directly
comparable. Written in Dutch (the target audience -- GHOR, race
organizers -- as with the user's other external-facing documents),
separate from the English-language codebase.

**Deliberately contains facts only, no recommendations or advice** -- per
the user's explicit requirement that organizations and emergency services
must be able to draw their own conclusions. Every line states a computed
value and its source/definition; nothing is phrased as "should" or
"recommended."

Sections (fixed order): (1) simulated scenario metadata (event, location,
start time, duration, activity, N, which collapse-risk endpoint was used
and its calibration status/source, plus an optional free-text field for
the event's own documented reference incidence, stated without comparison
or judgement); (2) thermal outcomes; (3) cardiovascular outcomes; (4)
collapse risk; (5) post-finish outcomes; (6) thermoregulatory control
failure (Roberts AUC); (7) vulnerable-tail cohort; (8) model provenance
and known status (which equations, which endpoint calibration status,
that wind direction is not measured and is Monte-Carlo-sampled per
participant instead) -- stated as facts about the model's current state,
not caveats framed as advice.

**Bug found and fixed during testing:** several `stats` fields
(`mean_t_rect`, `lower_t_rect`, `upper_t_rect`, `t_rect_p975`, `t_rect_p99`,
`mean_rpe`, `percent_stopped`, `percent_ehbo`, `percent_unliveable`) are
time series (one value per simulated time step), not scalars -- the first
version's formatter crashed calling `np.isnan()` on an array. Fixed by
having `_fmt()` take the final value of any array input (end of the
simulated window) and relabelling the relevant table section accordingly
("at the end of the simulated period" rather than assuming these
represent a peak, which is not necessarily true for every field).

**Verified:** ran end to end on real Amsterdam DtD 2024 weather data
(N=300, `hospitalisation` endpoint) -- all eight sections populated
correctly, `expected_collapses_per_1000` matches the value obtained in
earlier manual testing of the same endpoint/scenario (1.945), confirming
the report generator reads the same `stats` dict correctly rather than
recomputing anything independently.

## [2026-07] intercept_estimation.py restructured to a generalizable, per-endpoint reference-conditions architecture

Found while investigating a duration-scaling question (does the incidence
literature imply a general duration-vs-AUC relationship between events of
different length, e.g. Boston ~4h vs. DtD ~1.63h). Plotting
`intercept - logit(p_target)` for all three endpoints showed it was nearly
constant (-1.915 / -1.791 / -1.787) -- initially mistaken for a real
finding about duration scaling. It wasn't: checked the calibration script
and found all three endpoints (`ehs`, `hospitalisation`, `ehbo`) were being
fit against a single, shared, module-level `REF_CONDITIONS` dict -- Boston's
own reference scenario (4h, 18-22 degC, MET 11.0) -- even though
`hospitalisation` and `ehbo` are DtD-observed numbers from DtD's own,
quite different real conditions (~1.63h, Amsterdam September 2024). The
near-constant offset was a direct, guaranteed consequence of all three
intercepts sharing one z-distribution, not a discovery about how
incidence relates to duration.

**Explicitly generalizable fix (not a DtD-specific patch), per the user's
request:** every calibration target must be fit against the reference
conditions under which that target's real-world incidence was actually
observed -- never a scenario borrowed from a different event.
Restructured `intercept_estimation.py`:
- `REF_CONDITIONS` (single, shared) replaced by `REF_CONDITIONS_BOSTON` and
  a new `REF_CONDITIONS_DTD` (1.63h, 19.5-21.5 degC, MET 9.8, matching the
  DtD scenarios run elsewhere this project -- itself an approximation, in
  the same spirit as Boston's own synthetic reference block, not a literal
  replay of the fetched Thermopoulos weather file for that day), collected
  in `REF_CONDITIONS_BY_KEY`.
- Each `ENDPOINTS[*]` entry gained a `ref_conditions_key` naming which
  block matches its own real origin: `ehs` -> `'boston'`;
  `hospitalisation` and `ehbo` -> `'dtd'` (correctly shared, since both
  genuinely are DtD 2024 numbers -- sharing a scenario across endpoints
  from the SAME real event was never the bug; sharing one ACROSS
  different events was).
- `main()` now loops over the distinct `ref_conditions_key` values actually
  needed, running one population-generation + simulation per distinct
  real scenario (population cache files are now keyed by `ref_key` too,
  since training/acclimatization factors differ between scenarios and
  affect the generated population itself), then calibrates each endpoint
  against its own matched `sim_out`. `get_population()`,
  `run_calibration_simulation()`, `print_final_report()`, and
  `save_results_json()` all updated to take `cfg`/`ref_key` explicitly
  instead of reading the old global.
- Adding a future calibration point (a fourth event, say) means adding one
  `REF_CONDITIONS_*` block and one `ENDPOINTS` entry naming it -- no other
  code changes needed. This is what makes the fix a general architectural
  principle rather than a one-off correction for Boston vs. DtD
  specifically.

**Verified the fix worked as intended:** after recalibration,
`intercept - logit(p_obs)` for `hospitalisation` and `ehbo` now match each
other closely (-0.733, -0.731 -- correctly, since they share one real
event) while clearly differing from `ehs` (-1.791 -- correctly, since it's
a different real event with different reference conditions). The previous
"near-constant across all three" pattern is gone, replaced by consistency
exactly where the underlying events genuinely match and divergence exactly
where they genuinely don't -- the expected signature of a correctly
decoupled calibration.

**New intercepts** (N=200, seed=42, same feasibility-run caveat as every
other calibration this project -- rerun at production scale before
treating as final): `ehs` unchanged (-8.803572, Boston's own conditions
didn't change); `hospitalisation` -8.340358 -> **-7.282445**; `ehbo`
-7.235395 -> **-6.179056**.

**Verified:** `python -m py_compile` on the modified files; `verify.py` and
`suite_smoke_test.py` both pass (smoke test uses the unaffected `ehs`
default, so its output is unchanged); the full calibration script itself
re-run end to end, producing the new intercepts above and the
per-reference-condition sanity check described.

## [2026-07] Post-finish CO_reserve could never recover -- simulate_post_finish() rebuilt to recompute via CVRModel.compute_step()

Found via an exploratory line of investigation into whether "sustained
duration of conjunctive control failure" could be a usable severity marker
(motivated by the user's hypothesis that sudden, hard-to-predict collapses
might be explained by such clustering). That investigation is documented
here in full, including a dead end, because the dead end itself surfaced
the real bug.

**Dead end (documented, not deleted):** an apparent "gap" in the
duration distribution -- almost nobody with a brief (1-5 min) post-finish
episode, most clustering at 5-12 min -- looked like evidence of a
self-sustaining "vicious cycle" (bistability). Checked by extending the
fixed post-finish window from 10 to 30 minutes: the median duration
scaled proportionally (9.0 -> 19.75 min) and the maximum landed exactly on
the new window edge both times -- the classic signature of right-censoring,
not a real fixed-duration process. The apparent "gap" was an artifact of
the window length, not evidence of anything physiological.

**What that dead end surfaced:** the user asked directly why CO_reserve
doesn't recover once T_rect (which can and does decline post-finish) drops
back down. Checked the code: it structurally could not.
`co_res -= pooling_rate * dt` with `pooling_rate >= 0` always -- CO_reserve
was mathematically monotonically non-increasing for the entire post-finish
window, with no mechanism of any kind to raise it again. This was
inconsistent with the same-day CVR rebuild on Lloyd et al. (2022): a
declining T_rect should lower the Cardiac Heat Strain Index, raising
CO_max back up, and MET dropping to resting level post-finish should
sharply cut CO_demand -- both of which should let CO_reserve recover, given
time.

**Fix:** `simulate_post_finish()` now takes an optional `cvr_model`
(the same `CVRModel` instance used during the race), `t_skin_finish`, and
`dehydration_kg_finish`. At each post-finish step, CO_max/CO_demand are
recomputed via the same `CVRModel.compute_step()` used during the race,
fed the (unchanged) declining T_rect and a new `PF_MET_RUST = 1.5`
constant (resting-ish MET, not zero -- finishers are rarely fully
motionless). T_skin is approximated by holding the T_core-T_skin gap
observed at the finish line constant as T_core declines (no detailed
post-finish skin-temperature model exists). The acute venous-pooling term
is kept, unchanged, as an *additive* perturbation on top of this
recomputed baseline rather than being the entire update -- it represents a
real, distinct, short-lived phenomenon (the muscle pump stopping
abruptly) that Lloyd's steady-state relationship does not itself capture,
and removing it would lose the previously-validated acute dip (see the
entry below this one). Falls back to the old pooling-only, non-recovering
formula if no `cvr_model` is supplied (backward compatible).

**Verified three ways:**
1. Individual trajectory inspection (Falmouth 2015 and Amsterdam DtD 2024):
   both show the expected dip-then-recover shape (e.g. Amsterdam: CO_reserve
   -0.18 -> -0.58 by t=6.5min -> -0.50 by t=10min -- recovery clearly
   underway, just not completed within the 10-minute window).
2. Falmouth 2015 (MET 9.8, N=300): % with any post-finish episode dropped
   from 20.7% (old, non-recovering formula) to 0.3% -- most finishers who
   dip now correctly recover within the window instead of being stuck.
3. Re-ran the window-extension falsifiability test that exposed the
   original bug: at PF_DUUR_MIN=60 (MET 11.0, 2h, heavier scenario to get
   enough crossings), most of the 14 crossers recovered within 2-45 min
   (median 29.5 min) rather than all piling up at the window edge --
   though 4/14 (~29%) still reached the 60-min boundary, which may be a
   genuine "does not recover quickly even given an hour" finding for the
   most severe cases, or may still be partially window-bound -- flagged as
   not fully resolved, not claimed as settled.
4. Confirmed consistent (low, physiologically sensible) behaviour on
   Falmouth 2003 (0% any episode) and Amsterdam DtD 2024 (0.3%, one
   participant, recovery clearly underway at window end) -- not just an
   artifact of the one scenario used to build the fix.

`verify.py` and `suite_smoke_test.py` both pass unchanged throughout.

## [2026-07] Collapse-risk endpoint selection was unreachable from the CLI actually run -- added to run_hestia.py's real entry point

Found when the user reported never seeing the endpoint-selection prompt
described earlier the same day, despite it existing in the codebase.

**Root cause:** the prompt lives in `hestia_model.py`'s own `main()` (its
`if __name__ == "__main__":` block) -- but that is not the entry point
users actually run. The real, documented entry point is `run_hestia.py`,
which has its own, completely separate `_run_cli()` function. That
function never referenced `ACTIVE_ENDPOINT` or `COLLAPSE_ENDPOINTS` at
all, so it silently always used the hard-coded default (`'ehs'`) with no
way to select `'hospitalisation'` or `'ehbo'` from the CLI a user actually
interacts with. Two parallel, similarly-named CLI entry points existed;
only one of them had ever received this feature.

**Fix:** added the equivalent endpoint-selection prompt to
`run_hestia.py`'s `_run_cli()`, positioned right after mode selection
(matching where it sits in `hestia_model.py`'s version). Since
`run_hestia.py` already does `import hestia_model as hestia`, the choice
is applied via `hestia.ACTIVE_ENDPOINT = chosen_key` -- confirmed this
correctly propagates to `monte_carlo_adult()`/`simulate_individual_adult()`,
because `hestia_model.py`'s own stats-building code reads
`COLLAPSE_ENDPOINTS[ACTIVE_ENDPOINT]` as a live module-global lookup at
call time (not a value captured once at import time), so mutating the
module attribute from outside works exactly as intended.

**Verified two ways:** (1) called `monte_carlo_adult()` directly, cycling
`hestia.ACTIVE_ENDPOINT` through all three keys (N=30, real Falmouth 2003
weather) -- each run correctly reported its own intercept and label
(ehs: -8.804, hospitalisation: -8.340, ehbo: -7.235); (2) ran
`run_hestia.py` itself with piped stdin through the full prompt sequence
and confirmed the new prompt renders in the correct position with the
correct content. `suite_smoke_test.py` and `verify.py` both still pass
unchanged.

## [2026-07] Thorough re-sweep for remaining Dutch text (requested explicitly, second full pass)

Earlier translation passes this same day covered `hestia_model.py`,
`HESTIA_CVR_Module_v2.py`, `HESTIA_CVR_Console.py`, and `intercept_estimation.py`'s
main body, but this re-sweep found real, previously-missed Dutch text in
two places that hadn't been fully swept:

**`hestia_plots.py` (not touched by any earlier pass):**
- Two console-facing plot labels/titles that appear directly in the PNGs
  the user has been reviewing all day: `plot_co_deficit_dose_extreme_cohorts()`'s
  title/axis labels ("CO_reserve-tekortdosis cumulative", "T_rect-onafhankelijk;
  NIET klinisch geijkt", "CO-tekortdosis... referentie") and
  `plot_auc_thermisch_extreme_cohorts()`'s title ("diagnostische maat,
  39,0°C-drempel, geen klinische cutoff"), plus `plot_auc_klinisch_extreme_cohorts()`'s
  "Roberts klinische drempel" legend label and "stippellijn/punt = postfinish-totaal,
  geen tussenreeks" subtitle. All translated; the `totaal` local variable in the
  first function renamed to `total` (this is a local variable, not a
  dataframe/Excel column name -- `auc_klinisch_totaal` as a column name was
  deliberately left unchanged since renaming a data-contract field now would
  break consistency with already-exported real result files).

**`intercept_estimation.py`'s report generator (`print_final_report()`),
missed by the earlier pass despite being run several times today:**
Full calibration report header ("KALIBRATIERAPPORT", "Gegenereerd",
"N_populatie", "Condities", "duur=", "Simulatietijd"), the "ja"/"NEE"
convergence-status strings, the "EP3 gevoeligheidsrange" sensitivity-table
header, the "PLAK-KLAAR" paste-ready-block header (which also still
referenced the pre-rev17 filename `HESTIA_Data_Engine_CVR_v8.py` --
corrected to `hestia_model.py`, consistent with the earlier import-path fix
to this same script), and the `label_map`/`source_map` dictionaries used to
build the pasteable `COLLAPSE_ENDPOINTS` block. Also two standalone print
statements ("Simuleer N deelnemers...", "Bouw referentie-meteorologie...").

A comprehensive re-scan (broadened Dutch-word list, applied to every `.py`
file in the suite) found no further real matches after these fixes --
remaining hits were verified false positives: "percentage"/"maximum"/"minimum"
(identical in English and Dutch), "met" (either the English past tense of
"meet", or the legitimate `"met"` dict key = MET abbreviation used
throughout the activity tables), and proper-name citations ("Koos de Boer",
"van de Kamp & Daanen 2025", "Andrade, de Lira &
Knechtle 2021").

**Verified:** `python -m py_compile` on every modified file; `verify.py`,
`suite_smoke_test.py`, and the CVR module's own demo all pass with output
identical to immediately before this sweep (`collapse intercept_kal =
-8.804` unchanged).

## [2026-07] Fresh-eyes cleanup pass -- two code-hygiene issues found and fixed; this snapshot kept as the baseline version

Requested explicitly as an unbiased re-read of the day's cumulative changes,
independent of the iterative process that produced them. Found two real,
if behaviourally harmless, inconsistencies left over from same-day
revert cycles -- exactly the kind of thing that accumulates during rapid
iteration and is easy to miss from inside the process that created it:

1. **Orphaned field with a misleading comment.** `RunnerProfile.pct_vo2max`
   (in `HESTIA_CVR_Module_v2.py`) was added during the same-day
   intensity-dependent a-vO2diff experiment (see the CVR-rebuild entry
   below) and its docstring still referenced `CVRModel._a_v_diff_for_intensity()`
   -- a method that no longer exists, removed during the Lloyd-equation
   rebuild. The field was still being threaded through from
   `hestia_model.py`'s `RunnerProfile(...)` construction, doing nothing.
   Removed the field entirely and the now-pointless argument at the call
   site. (Note: this is distinct from `AdultParticipantProfile.pct_vo2max`,
   which is real and still used for the MET calculation -- only the
   CVR-module-local, unused copy was removed.)

2. **Reintroduced Dutch naming after the translation pass.** `SV_rust`,
   `HR_rust`, `CO_rust` (Dutch "rust" = rest) were written during the later
   CVR rebuild, after the full English translation pass earlier the same
   day had already been completed and reported as done. Renamed to
   `SV_rest`, `HR_rest`, `CO_rest`.

Neither issue affected any computed value -- verified byte-for-byte
identical output before and after (smoke test: `collapse intercept_kal =
-8.804` unchanged; CVR module's own demo unchanged). Both are exactly the
kind of debris that accumulates from same-day iterate-test-revert cycles
and would otherwise confuse a future reader (including the project owner,
months from now) into thinking a mechanism is active when it is not, or
that a translation pass was more complete than it was.

**This snapshot is being kept as the project's baseline version** going
forward -- the point to diff future changes against, not a random
intermediate state in an ongoing session.

**Verified:** `python -m py_compile` on both modified files; `verify.py`,
`suite_smoke_test.py`, and the CVR module's own standalone demo all pass
with output identical to immediately before this cleanup pass.

## [2026-07] Post-finish venous-pooling formula fixed (dead zone for positive CO_reserve)

Found by asking directly: "does CVR data correctly propagate through the
conjunctive step?" Traced the full path (`compute_step()` -> `results[idx]['co_reserve']`
-> `res_min = np.nanmin(res_sims, axis=1)` -> collapse-risk z-function) and
confirmed no propagation bug -- the population-level collapse-risk
calculation correctly reads the rebuilt CVR module's output. But a *separate*
bug was found in `simulate_post_finish()`, made newly relevant by the CVR
rebuild above.

**The bug:** venous pooling after the finish line was modeled as
`pooling_rate = PF_DELTA_CO_POOLING * max(0.0, co_res) * exp(-t/tau)` --
a fraction (30%) of co_res *itself*. Since the decrement is proportional to
the (shrinking) current value, this has the same mathematical shape as
radioactive decay: a positive starting value asymptotically approaches zero
but can never actually cross it. Verified directly: starting values of
+0.2/+1.0/+3.0/+6.0 L/min ended a 10-minute post-finish window at
+0.12/+0.58/+1.73/+3.45 -- never below zero. Before the CVR rebuild above,
`co_reserve_finish` was often already negative or near-zero, so this dead
zone rarely mattered in practice. After the rebuild (healthier baseline,
medians +1 to +6 L/min at finish), it meant the well-documented
"collapses minutes after crossing the line, despite looking fine at the
finish" phenomenon (Roberts 1998, cited in this function's own docstring)
could no longer be captured for the majority of participants.

**Fix:** rescaled the pooling magnitude to a fraction of `CO_max` (an
absolute quantity tied to the person's own cardiovascular ceiling) instead
of a fraction of the shrinking `co_res`, removing the self-referential decay
entirely. `simulate_post_finish()` gained a new `co_max_finish` parameter
(sourced from `cvr_ts.states[-1].CO_max`), and the constant was renamed
`PF_POOLING_FRAC_OF_COMAX`. Tested a range (0.04-0.18) for the best
differentiation across starting reserves; settled on **0.06** (provisional,
not literature-derived): modest finishers (+0.2 to +1.0 L/min) tip into
deficit within 0.5-1 min; borderline-healthy finishers (~+3 L/min) sit right
at the edge; clearly healthy finishers (+6 to +10 L/min) stay positive but
visibly reduced. Higher values (e.g. 0.18) drove most finishers straight to
the -5.0 numeric floor within a minute or two -- the same kind of resolution
loss the earlier co_reserve clip removal (see below) was meant to avoid, so
a lower value was chosen deliberately.

**Verified (Falmouth 2015, MET 9.8, N=300):** 30.7% of participants who
finished with a *positive* CO_reserve were subsequently pushed to <=0 by
pooling within the 10-minute window -- this was 0% (mathematically
impossible) before the fix. Overall post-finish EHS-trigger rate
(T_rect>40.5 AND CO_reserve<=0): 55.0%, versus a rate driven almost
entirely by already-negative-at-finish participants before. Median
CO_reserve moved from +1.15 L/min at finish to -0.64 L/min after 10 minutes
-- a moderate, differentiated decline rather than an all-or-nothing jump to
the floor.

**Also tested in this session:** re-ran Falmouth 2003 and 2015 with matched
terrain-corrected weather data and identical MET (9.8) for a clean
comparison (previous test used mismatched terrain data and different MET
per year). Result: 2003 CVS>90%=48.7%, expected/1000=0.37; 2015
CVS>90%=65.0%, expected/1000=48.46 (at a 10:00 local start time -- a
09:00 start for the same 2015 scenario gave 9.75/1000 in an earlier test,
showing the result is highly sensitive to exact start time, itself a
useful finding). The model's ordering (2015 more severe than 2003) now
matches the documented EHI (all heat-illness) ordering (7.57 -> 9.45 per
1000) but not the narrower EHS-specific ordering (6.58 -> 3.93 per 1000,
i.e. reversed) -- plausibly because the CVR/conjunctive criterion tracks
something closer to broad cardiovascular-heat strain than to narrowly
defined clinical heat stroke, which is the endpoint the calibration
reference (Boston) actually targets. Flagged for further investigation,
not resolved in this session.

**Verified:** `python -m py_compile` on the modified file; `verify.py` and
`suite_smoke_test.py` both pass; a dedicated test script exercising the
post-finish pathway directly on real Falmouth 2015 data, and the isolated
numeric behavior of the pooling formula checked outside the full pipeline
before and after the fix.

## [2026-07] Runner's own forward speed added to the wind fed into JOS-3, with direction uncertainty as a Monte Carlo variable

Follow-up to comparing Falmouth 2003 vs. 2015 with matched terrain-corrected
weather and identical MET (see the CVR-rebuild entry below): even after that
rebuild, the model showed 2015 (calm wind, ~1.0 m/s) as 35x more severe than
2003 (windier, ~1.85 m/s) -- the documented EHS-specific literature shows
the opposite direction, with 2003 about 1.7x more severe than 2015.

**Root cause:** `select_met_activity()` computes each activity's forward
speed (`speed_kmh`) but both call sites discarded it (`_`). `jos3_model.v`
was fed ambient wind alone (`max(0.1, wind_1_5m[i])`), with no contribution
from the runner's own motion through the air. Verified this creates a large
day-to-day asymmetry: JOS-3's convective coefficient (Ichihara et al. 1997,
`hc = 15.0 * v^0.62`) differed ~47% between the two race days on ambient
wind alone (22.0 vs. 15.0 W/m2K); once a representative running speed
(9.6 km/h / 2.67 m/s, matching the MET used) is combined with the ambient
wind, that gap narrows to 8-19% depending on assumed wind direction --
consistent with the much smaller (~1.7x) real-world difference between the
two years.

**Why direction can't just be picked:** wind direction is not fetched
anywhere in `Thermopoulos_Data_Engine.py` (only speed magnitude), and
course heading/heading changes along the route are not modelled. Verified
this matters: assuming a pure headwind for both years gives one ranking;
assuming a pure tailwind for both years *reverses* it entirely (2015 becomes
the calmer-feeling year). Falmouth Road Race is confirmed point-to-point
(Woods Hole to Falmouth Heights, not a loop -- so the "a full loop
samples all headings" simplification does not apply either), so there is
no physical averaging happening within a single race that would justify
picking one deterministic combination rule.

**Fix:** `compute_relative_wind(v_ambient, v_running, angle_rad)` added to
`hestia_model.py`, implementing the standard apparent-wind law-of-cosines
formula (sailing/aerodynamics convention; running-specific precedent in
Pugh 1971 and Davies 1980, classic treadmill-in-wind-tunnel studies that
established a runner's own forward motion generates self-induced relative
airflow even in still air). Rather than pick one deterministic angle,
`AdultParticipantProfile` gained a `wind_angle_rad` field sampled
`Uniform[0, 2*pi)` independently per participant in
`generate_base_population()` -- so the *population* mean recovers the
Pythagorean estimate (`sqrt(v_run^2+v_wind^2)`, which is exactly
`E[v_rel^2]` under a uniform-random angle, since `E[cos(angle)]=0`), while
individual participants span the full headwind-to-tailwind range as
population spread rather than a single hidden assumption. Running speed is
derived from each timestep's *current* MET (via the ACSM running-speed
relationship, `speed_m_min = 17.5*(MET-1)`), so a participant who paces
down under thermal/CV strain is also correctly modelled as generating less
self-wind. Single deterministic (non-Monte-Carlo) individual runs use
`angle_rad = pi/2` (cos=0), matching the population mean exactly since
there is no population to sample across. Not extended to the child
simulation path (out of scope: no `wind_angle_rad` field on the child
profile, and this investigation was scoped to adult road-race scenarios).

Also checked, per a supporting literature search: Air speed and direction
affect metabolic and thermoregulatory responses during walking and running
(J Appl Physiol, 2024) found wind-direction effects on metabolic cost fall
within ordinary inter-individual variation below ~4 m/s ambient wind --
both Falmouth race days are in that regime, which supports representing
the direction uncertainty as population spread rather than a resolved
point estimate. The same paper's finding that outdoor running provides a
higher cooling rate than treadmill running "due to the self-generated
wind" independently corroborates the core mechanism this fix restores.
Note: Davies (1980) found tailwind provides only ~35-45% of the benefit an
equivalent headwind costs for aerodynamic drag (which scales with v^2) --
this asymmetry has NOT been separately established for JOS-3's convective
heat transfer coefficient (v^0.62) and is deliberately not applied here;
only the underlying relative-velocity (law-of-cosines) framework is
carried over, not the drag-specific asymmetry magnitude.

**Result (Falmouth 2003 vs. 2015, MET 9.8, N=300, matched terrain-corrected
weather, identical start time):**

| | 2003 | 2015 | Ratio (2015/2003) |
|---|---|---|---|
| Before this fix | 0.39/1000 | 13.88/1000 | 35.6x |
| After this fix | 0.40/1000 | 0.60/1000 | 1.5x |
| Documented (EHS) | 6.58/1000 | 3.93/1000 | 0.60x (2003 higher) |

The direction of the remaining discrepancy (model still shows 2015
slightly more severe; documented data shows 2003 more severe) is not
resolved by this fix and is plausibly attributable to the EHS/EHI
definitional issues and non-overlapping source studies discussed in the
CVR-rebuild entry below, rather than to wind handling specifically --
the magnitude gap that wind handling *was* responsible for has closed
from 35x to 1.5x.

**`COLLAPSE_ENDPOINTS['*']['intercept_kal']` re-derived a fourth time**
(same `intercept_estimation.py`, N=200 single-core feasibility run,
unchanged script logic): ehs -8.927111 -> -8.803572, hospitalisation
-8.464080 -> -8.340358, ehbo -7.360089 -> -7.235395 (small shifts, all in
the same direction and of similar magnitude -- consistent with a modest,
population-wide change rather than a structural one).

**Verified:** `python -m py_compile` on all modified files; `verify.py`
and `suite_smoke_test.py` both pass; a dedicated test script comparing
Falmouth 2003 vs. 2015 under matched conditions, before and after the fix.

## [2026-07] CVR module rebuilt on Lloyd et al. (2022) Eq. 12-31 -- JOS-3's own cardiac_output is no longer the demand signal

Follow-up to the two entries below (roughness fix, clip removal). After both,
Falmouth 2015 (MET 9.8) still showed implausible population-level strain
(~75% CVS index > 90%, ~74% decompensation, ~10% mean collapse risk --
documented real-world EHS incidence for this event is 0.4-0.9%). Investigated
further at the author's request ("this is a far-reaching conclusion... look
for scientific papers that could offer a solution").

**Two same-day attempts were tried and reverted -- kept here as documented
dead ends, not deleted, since both critiques were individually valid:**

1. *Intensity-dependent a-vO2diff.* Real a-vO2diff rises with relative
   exercise intensity rather than being fixed at a fitness-scaled near-
   maximal value. True, but mathematically any correction of this kind can
   only *increase* co_demand relative to the old (optimistic) fixed value --
   tested, made results worse (mean collapse risk 10.00% -> 17.34% linear,
   -> 10.96% concave), reverted.

2. *Direct MET-based VO2 (bypassing jos3.cardiac_output entirely).* Looked
   like a breakthrough in testing (expected collapses/1000: 92.7 -> 4.8) but
   was a misdiagnosis. Verified directly: JOS-3's own cardiac_output rises
   ~80% (712 -> 1285 L/h) between tdb=20degC and tdb=38degC at a FIXED MET --
   a large, genuine heat-driven cardiovascular signal (extra skin blood flow
   for cooling) that a MET-only calculation cannot see. The "improvement"
   came from silently deleting that signal -- dangerous for a project whose
   whole point is characterizing heat-driven cardiovascular risk. Reverted.

**Root cause, found via literature search:** Lloyd A, Fiala D, Heyde C,
Havenith G (2022, J Appl Physiol 133:247-261) -- the SAME paper this module
already cited for Eq. 6-11 -- states explicitly in its introduction that
thermophysiological models like JOS-3 derive cardiac output "from the tissue
oxygen needs... and skin blood flow necessary to regulate body temperature,"
and that "neither of these values account for cardiac strains imposed by...
the heat-induced competitive redistribution of blood flow." Their own
measured exercise-heat data (their Fig. 2D) shows CO changes only -3% to
+15% during exercise in heat -- nothing like JOS-3's +80% at fixed effort.
The paper's whole point is that a thermal model's own cardiac output should
NOT be used as the cardiovascular demand signal; their CVR Model computes
CO/SV/HR independently from workload and environmental strain, validated
against real heart-rate data from 101 individuals (R2=0.82-0.97).

**Fix:** `HESTIA_CVR_Module_v2.py`'s `compute_step()` rebuilt to implement
Lloyd 2022's workload-response and heat-strain equations (Eq. 12-13, 22-32)
directly, instead of reading `jos3.cardiac_output` at all:
- Workload fraction from current MET relative to this person's own
  VO2rest (Mifflin-St Jeor, Eq. 4.1/4.2) and VO2max.
- A Cardiac Heat Strain Index (CHSI, additive form, Eq. 22.2) from mean
  body temperature (0.2*Tskin + 0.8*Tcore) and dehydration %.
- CO_max and SV_max **decrease** with heat (-8.3%/degC CHSI); CO_rest and
  SV_rest **increase** (+31.3%/degC and +2.5%/degC respectively) -- these
  are independently fitted, not mirror images, per Lloyd's own regression.
- Final HR/CO/SV via linear interpolation between heat-adjusted rest and
  max, driven by the workload fraction (Eq. 29-31).
`jos3.cardiac_output` is retained only as a legacy fallback for callers with
no MET signal (the standalone demos in this file and in
`HESTIA_CVR_Console.py`). Added `current_met` and `t_skin_mean` fields to
`JOS3Outputs`; `RunnerProfile` gained an optional `pct_vo2max` field (unused
by the final fix, kept from the reverted a-vO2diff attempt since it's
harmless and may be useful later).

**Result (Falmouth 2015, MET 9.8, N=300, single-core feasibility run):**

| Metric | Before this fix | After | Documented |
|---|---|---|---|
| CVS index > 90% | 74.7% | 60.3% | -- |
| % decompensation | 73.7% | 63.7% | -- |
| Mean collapse risk | 9.27% | 0.97% | -- |
| Expected per 1000 | 92.7 | **9.75** | 3.93-9.45 |

Falmouth 2003 (MET 11.0, N=300) gave 0.72/1000 against a documented 6.58/1000
-- still an order of magnitude low, and the 2003-vs-2015 relative ordering
remains reversed versus the real data. Not fully resolved: the 2003 test run
still uses the pre-terrain-fix weather file (z0=0.8; regenerating it needs
live Open-Meteo access not available in the environment this was tested in)
and a different MET (11.0 vs. 9.8) than the 2015 run, so it is not a clean
like-for-like comparison. The underlying physiological signal did move the
correct direction, though (CVS>90%: 74.3% for 2003 vs. 60.3% for 2015 --
2003 correctly reads as more severe at the per-participant level even though
the calibrated collapse probability does not yet fully reflect that).

**`COLLAPSE_ENDPOINTS['*']['intercept_kal']` re-derived a third time** via
`intercept_estimation.py` (unchanged script -- it uses the same z-function
formula regardless of how the CVR module computes co_reserve underneath, so
no changes were needed there). N=200 (single-core feasibility run) once
again -- rerun at production scale (N=10,000-50,000) before treating these
as final. See the updated `notes` fields in `COLLAPSE_ENDPOINTS` for the
full per-endpoint detail.

**Verified:** `python -m py_compile` on all modified files; `verify.py` and
`suite_smoke_test.py` both pass; the CVR module's own standalone demo run
directly and inspected; Falmouth 2003, Falmouth 2015, and the smoke-test
individual/population scenarios all tested end to end with real weather
data before and after each change described above.

**Open for next session:** production-scale recalibration; the 2003-vs-2015
ordering; whether the "additive" CHSI form (used here) or the "synergistic"
form (Eq. 22.1, fit only on young trained male runners) is more appropriate
for a mixed-age recreational population; and the user's planned validation
runs against DtD 2024, Falmouth 2003, and Falmouth 2015.

## [2026-07] Terrain-roughness and coastal-correction fixes (Thermopoulos_Data_Engine.py)

Found while investigating why a Falmouth Road Race 2015 hindcast produced an
implausible collapse-risk result (mean collapse probability ~43%, versus a
documented real-world incidence on the order of 0.4-0.9%).

**Bug 1 — roughness length chosen from population, not terrain.** The
10m->1.5m wind-speed correction (`wind_speed_at_height()`) used
`roughness_z0 = 0.8 if city.get("population", 0) > 0 else 0.1` — a binary
check that has nothing to do with the actual terrain at the race course.
Virtually any named place has `population > 0`, so open-coast courses (e.g.
Falmouth's beachfront Surf Drive) were treated as suburban/built-up terrain
(z0=0.8) regardless of what the ground actually looks like. Combined with an
already-low reference wind speed for the 2015 date (wind_10m ~1.2-1.8 m/s,
versus ~7.4-8.0 m/s for the 2003 comparison run), this crushed the 1.5m wind
to near-zero (~0.3-0.4 m/s), which in turn pushed UTCI well above WBGT
(a 6-8 degC gap, versus 1-3 degC for the 2003 run) because UTCI's underlying
Fiala model is highly sensitive to near-calm forced convection.

**Fix:** replaced the population-based heuristic with an explicit,
per-run terrain choice. New `ROUGHNESS_Z0_TERRAIN` table (six standard
Davenport/Wieringa categories, from open water at z0=0.0002 to dense urban
at z0=1.5) and a new `select_terrain_roughness()` CLI prompt, in the same
style as the existing `get_custom_historical_period()` prompt. Re-running
Falmouth 2015 with "open coast, beach, short grass" (z0=0.03) instead of the
default 0.8 raised the simulated 1.5m wind from ~0.3-0.4 to ~0.8-1.2 m/s
(reduction factor 10m->1.5m improved from ~0.25 to ~0.67) — much closer to
what open terrain should produce.

**Bug 2 — coastal-correction flag shared across datasets via a module
global.** `COASTAL_CORRECTION_ACTIVE` was set as a side effect inside
`fetch_historical_data()` based on that call's own ERA5 grid-distance check,
then read back inside `process_weather_data()` via
`globals().get('COASTAL_CORRECTION_ACTIVE', False)`. Because `main()` fetches
the forecast first but processes all three datasets (forecast, hindcast,
custom-historical) afterward, the forecast — processed first in that later
step — actually read whatever value the *hindcast or custom-historical*
fetch call had most recently left in the global. The forecast uses a
different, higher-resolution model with no equivalent land/sea dilution
problem, so it should never inherit this correction at all, let alone from
an unrelated dataset's fetch call.

**Fix:** `fetch_historical_data()` and `fetch_hourly_forecast()` now both
return `(df, coastal_active)` as an explicit tuple — no shared global. The
forecast fetch always returns `coastal_active=False` (documented reason: its
model doesn't need the correction). `process_weather_data()` takes
`coastal_active` as a required parameter instead of reading a global, and
`roughness_z0` as a required parameter instead of the removed
population-based branch. `main()` unpacks and threads each dataset's own
flag through to its own `process_weather_data()` call.

**Verified:** `python -m py_compile` on the modified file, and a full
`suite_smoke_test.py` run, both pass unchanged.

## [2026-07] Removed an undocumented hard clip on co_reserve / cvs_index (HESTIA_CVR_Module_v2.py)

Found via the same Falmouth 2015 investigation above, after the roughness
fix alone did not fully explain the implausible collapse-risk result.

**The clip:** `co_reserve = max(-4.0, co_max - co_demand)` and
`cvs_index = clip(co_demand / co_max, 0.0, 1.0)` — with no comment, no cited
source, and no reference to any of this project's other explicitly-sourced
constants (Roberts 2010, Rowell 1974, Gonzalez-Alonso 2008). Confirmed by
running the same population through two structurally different scenarios
(different MET, different duration, different terrain roughness): both
independently produced a spike of participants sitting at exactly
`co_reserve = -4.0` and exactly `cvs_index = 1.0` — the signature of a hard
numeric bound, not a physiological distribution.

**Why it mattered beyond the two clipped fields themselves:** the
collapse-risk z-function (`HESTIA_CVR_Console.py` / `hestia_model.py`)
includes the term `W_C * clip(2.0 - co_reserve, 0, None)`, which is
unbounded on the high side. With `co_reserve` clipped at -4.0, this term
topped out at `0.8 * 6.0 = 4.8` for the most extreme participants; without
the clip, a participant with (for example) `co_reserve = -20` contributes
`0.8 * 22 = 17.6` instead — a much larger, and much better differentiated,
contribution for exactly the extreme-cohort tail this whole project is
built to characterize.

**Design intent, per discussion with the suite owner:** `co_reserve` is
deliberately meant to express a continuous "distance from safe" quantity —
not something that is ever directly observed at -4.0 L/min in the real
world (no one survives long enough for that gap to manifest), but a
relative severity ranking that should differentiate a participant who would
theoretically reach -4.5 L/min from one who would reach -20 L/min. The old
clip made those two indistinguishable, which is the opposite of the
intended purpose.

**Fix:** removed both clips.
`co_reserve = co_max - co_demand` (unbounded);
`cvs_index = co_demand / co_max` (unbounded above 1.0, meaningfully so — a
value like 1.4 now legibly means "40% over capacity" instead of being
silently capped at 100%). A small robustness fix was needed alongside this
in `HESTIA_CVR_Console.py`'s `_bar()` helper (used for the console's ASCII
bar charts): it previously assumed its input was always within a bounded
range (true when the clip existed) and could silently overflow the bar
width for very negative inputs; now explicitly clamped to `[0, width]`.

**Consequence — recalibration required.** `COLLAPSE_ENDPOINTS['*']['intercept_kal']`
in `hestia_model.py` was fit (at some earlier point) using the clipped
version of this z-function term. Applying that old intercept to newly
unclipped (and therefore systematically larger) z-values would have made
collapse-risk estimates *more* wrong, not less, until the intercept itself
was re-derived consistently. `intercept_estimation.py` (previously
referenced in code comments but not included in any prior snapshot — now
added) uses the identical z-function formula and was re-run after the clip
removal. Because this sandbox environment has a single CPU core,
`N_POPULATION` was temporarily reduced from the documented production value
(10,000-50,000) to 200 for a feasibility run; it converged, producing:

| Endpoint | Old intercept (clipped) | New intercept (unclipped, N=200) |
|---|---|---|
| ehs | -7.903186 | -8.396342 |
| hospitalisation | -7.438276 | -7.932990 |
| ehbo | -6.324813 | -6.827266 |

All three shifted by a very similar amount (~-0.49 to -0.50), consistent
with a systematic change in the z-function's distribution rather than
noise. These values are marked **PROVISIONAL** in `COLLAPSE_ENDPOINTS` and
should be treated as a placeholder, not a final calibration — rerun
`intercept_estimation.py` at the documented production N on a multi-core
machine and paste the resulting block over these values before using them
for GHOR reporting or any other decision-relevant output.

`intercept_estimation.py` itself needed one fix before it would run against
this snapshot: `_import_engine()` still looked for the pre-rev17 file names
`HESTIA_Data_Engine_CVR_v8`/`_v7`, which no longer exist under those names
(the engine is `hestia_model.py` in this snapshot). Updated to try
`hestia_model` first, falling back to the old names (with a warning) only
for anyone still running a pre-integration snapshot.

**Verified:** `python -m py_compile` on all modified files;
`suite_smoke_test.py` and `verify.py` both pass unchanged after the clip
removal, after the intercept update, and again after the subsequent
translation pass below.

## [2026-07] Full English translation pass

All Python source files in this snapshot — identifiers (function, method,
and field names), comments, docstrings, and printed console/demo output —
have been translated from Dutch to English. This was a mechanical pass with
manual verification, not a content change:

- Cross-file identifiers (e.g. `co_reserve` field names, `decompensating`,
  `link_cvr_to_jos3`, the `COLLAPSE_ENDPOINTS`-adjacent stats-dict keys like
  `hr_peak_p50`/`pct_high_collapse_risk`) were renamed consistently across
  every file that references them (`hestia_model.py`, `HESTIA_CVR_Module_v2.py`,
  `HESTIA_CVR_Console.py`, `intercept_estimation.py`), not just where they
  were first defined, to avoid breaking the shared data contract between
  modules.
- `HESTIA_CVR_Console.py` keeps its existing backward-compatible Dutch
  function-name aliases (`print_cvr_populatie_samenvatting`, etc.) exactly
  as before — this translation pass did not touch that design choice.
- `PROJECT_INSTRUCTIES.md` was translated and renamed to
  `PROJECT_INSTRUCTIONS.md`.
- This changelog (`CHANGELOG.md`) was **not** fully translated:
  only this new top section and the entries above it are in English. The
  pre-2026-07 history below the rule is unmodified Dutch. See the
  translation-status note at the very top of this file.

**Verified:** `python -m py_compile` on every `.py` file in the snapshot;
`suite_smoke_test.py` and `verify.py` both pass unchanged; the CVR
console/demo scripts (`HESTIA_CVR_Module_v2.py`, `HESTIA_CVR_Console.py`)
were each run standalone and their output inspected directly.

