# External appraisal — Thermopoulos suite

**Date:** 2026-12-20 · **Reviewer:** an external AI agent (Claude, Opus 5), reading the
repository at commit `414f19b` with no prior involvement in the work.

**Standard I am judging against.** Not peer review at a top journal, and not a
certified safety system either. The standard is the one that fits what is actually
being done with it: *decision-support software whose numbers are shown to
professionals at KNMI, TNO, Radboudumc, a GHOR safety region and an event organiser,
and which is described in the repository as research software not validated for
operational decisions.* Concretely I ask three things of every number the suite
prints: (1) can the chain from an observation to that number be reconstructed and
rerun by someone else, (2) is the uncertainty attached to it of the right order, and
(3) is the way it is presented one that a competent professional cannot misread in
the direction of false confidence. Engineering practice, not academic novelty, is the
yardstick — which is the right yardstick for a servo engineer's instrument, and it is
a demanding one.

I read README.md, CHANGELOG.md (newest ~600 lines plus targeted searches), the
research notes `onderzoek_*` / `voorstel_*` / `kalibratie_evenementen_2026-12-17.md`,
and the code in `hestia_model.py`, `kalibratie_evenementen.py`, `kalibratie_armen.py`,
`intercept_estimation.py`, `jos3_leeftijd.py`, `generate_event_report.py`, and parts
of `Klimatos_ClimateShift.py`. I ran `python run_all_tests.py` (39 scripts, all OK on
the runner's own summary line, ~16 min) and `python kalibratie_evenementen.py`, which
reproduces the shipped intercepts exactly (`ehs -8.417054`, `ehe -7.801276`).

---

## 1. Verdict

This is sound work, and better engineering than most single-author scientific software
I have read — but its headline numbers are not currently sound, and the gap between
those two statements is almost entirely in the calibration chain rather than in the
physiology or the code. The physiology is a careful, version-pinned, fail-closed
coupling of published models; the code is tested, reproducible to the bit, and the
documentation is honest to a degree that is genuinely rare, including recording its own
retracted conclusions. Against that, every absolute rate the suite reports descends
from one fitted constant, and that constant is fitted on a two-arm dataset of which the
arm carrying 62 % of the weight **cannot be reproduced from any recorded
configuration and contains race-day weather that contradicts the paper its own target
comes from** (README issue 24; `kalibratie_armen.py` docstring). That is the single
biggest thing wrong: not a modelling disagreement but a broken provenance chain
underneath the number the whole suite is organised around. It is compounded by a
narrower but fixable statistical error in the fit itself (participant-weighting rather
than case-count weighting in `kalibratie_evenementen.py:33-34, 96-98`), which pulls
the shipped intercept toward the unreproducible arm — the less informative of the two
by roughly a factor 3.5 in Poisson information. Would I be comfortable if an event
organiser used its numbers to plan medical cover? For *relative* planning — this start
time against that one, this forecast day against the ten-year normal, where to put the
cooling capacity — yes, with more confidence than for any WBGT flag, because the suite
reasons about people and WBGT does not. For *absolute* staffing numbers — how many
first-aid posts, how many ambulances — no, and the suite says so itself: the endpoint
an organiser would actually use for that (`first_aid`) is fitted to the author's own
estimate of the thing it predicts (issue 22) and has rightly been pulled out of the
report's key figure. The honest summary is that Thermopoulos is a good instrument with
an uncalibrated scale: the shape of what it says is defensible and testable, the
absolute reading is not yet trustworthy to better than a factor of two or three, and
the project's own documents already say most of that — which is to its credit, and is
not a substitute for fixing it.

---

## 2. What is genuinely good

**The error culture is the best thing here, and it is not merely cosmetic.** The
CHANGELOG entry of 2026-12-19c retracts four of its own earlier entries because
"run_all_tests.py: ALL TESTS PASSED" had been read out of an individual script's
output while the runner's summary line said one script failed, and `test_leefbaarheid_uren.py`
had been failing since 17 December. Very little scientific software records a false
green. `onderzoek_koude_2026-12-17.md` carries a correction header over its own
sections 4-6 and leaves the wrong reasoning in place. `onderzoek_helling_2026-12-16.md`
§9 retracts the strength of its own headline result ("the exact agreement was partly
luck"). This is the behaviour that makes the rest of the repository worth reading at
all: I can take the self-reports as evidence rather than as advertising, which is not
true of most repositories.

**Reproducibility engineering.** Per-participant seeding so results do not depend on
worker scheduling order (fixed 2026-10-15 after a 0.001 discrepancy was traced), a
golden reference with 14,749 fields used to prove that the Riegel change was scoped to
distances beyond the half marathon, `CHECKSUMS.txt`, and a test runner with 39 scripts
that all pass. I reran the calibration script and it reproduces the shipped constants
to six decimals. That is a real chain, not a claim.

**The JOS-3 patching is done properly** (`jos3_leeftijd.py`). It does not edit
pythermalcomfort on disk; it rebuilds three functions from their own source in memory,
pins `REQUIRED_PTC_VERSION = "4.6.2"`, and `_rebuild()` (line 435) asserts the exact
source layout (`src.count("if age < 60:") != 1` → RuntimeError) so a silently
mispatched JOS-3 stops the run instead of producing numbers. Fail-closed on a
dependency's internals is a servo-engineer's instinct and most scientists do not have
it.

**The physiological reasoning is frequently better than the literature it draws on.**
Two examples. The suite rejected JOS-3's own `cardiac_output` after direct test (+80 %
at fixed MET from 20→38 °C against Lloyd 2022's measured −3 % to +15 %) and
reimplemented Lloyd's equations instead (`hestia_model.py:1492` notes). And the
plateau check in `onderzoek_plateau_2026-12-18.md` — plateau heights 39.20 vs 39.17 °C
at the same %VO2max across 16 °C of air temperature — is the Nielsen/Saltin result
reproduced by a model that was never tuned to it. That is the one genuinely
*unfitted* physiological validation in the repository, and it passes.

**The reporting layer is unusually careful.** `generate_event_report.py` leads with
"model calculations, not measurements… use them to compare situations, not as a
prediction of actual numbers", distinguishes the calibration band from the sampling
margin (two different kinds of uncertainty, explained separately, lines 395-420),
warns below `STEEKPROEF_MIN_N = 4000`, and as of 2026-12-18 removed `first_aid` from
the key figure with the reason given under the table. Most tools of this kind present
a single number with a decimal point and no provenance.

**The causal treatment of the distance question**
(`onderzoek_causaliteit_vervolg_2026-12-18.md` §1-3) is the best piece of thinking in
the repository, and §1's prohibition — *do not give the endpoints a per-event
intercept, it would delete the only evidence that an edge is missing* — is exactly
right and is the kind of discipline that most modellers abandon under pressure to make
the numbers agree.

---

## 3. What is wrong or weak, ranked

I separate **defects** (something is wrong and could be put right) from
**acknowledged limitations** (recorded, understood, waiting on data). Recording a
problem is worth real credit for trustworthiness and no credit at all for correctness,
and I have not given it any.

### 3.1 DEFECT — the primary calibration arm has no recoverable provenance (issue 24)

`kalibratie_boston_2026-12-17.pkl` carries 62 % of the weight in the `ehs` fit, cannot
be regenerated (mean WBGT deviation 3.0 °C against a fresh hindcast, *and a different
ordering of the editions*, against three course locations and four windows), and its
stored values (11.49 / 14.94 / 15.16 / 5.97 / 13.09) contradict Breslow 2021, which
reports every EHS case falling at an edition averaging WBGT 17-20 °C. So the shipped
`ehs` intercept at `hestia_model.py:1492` is fitted against five numbers nobody can
account for, which disagree with the source of its own target. Everything downstream
inherits it: `ehe` shares the arm pair, and Klimatos projects `hospitalisation` out to
2100. The decision taken on 2026-12-19 — rebuild both arms from
`kalibratie_armen.py`, which records the whole configuration in code with its reasons —
is the right one and is correctly blocked on weather data rather than patched by
estimate. Until it lands, every absolute number the suite prints should be read as
provisional in a stronger sense than "PROVISIONAL" conveys.

### 3.2 DEFECT — the fit weights the two arms by participants, not by information

`kalibratie_evenementen.py:33-34` sets `N_FALMOUTH = 10_500 * 8` and
`N_BOSTON = 136_161`, and `kosten()` (lines 96-98) drives the participant-weighted sum
of log residuals to zero. For a rate, the precision of an observed log-rate goes with
the *case count*, not the participant count: Falmouth contributes about 174 EHS cases
(2.071/1000 × 84,000) over eight resolved editions, Boston 50 cases as a single pooled
figure. Participant weighting gives Boston 1.62× Falmouth's weight; Poisson weighting
would give Falmouth about 3.5× Boston's. The consequence is quantitative and not
small: holding the model's event gap fixed at the ≈0.53 log-odds it currently shows,
case-count weighting would move the split from −28 % / +22 % to roughly −11 % / +51 %
(arithmetic on the printed rates, approximate because the mean of sigmoids is only
near-log-linear in the intercept). The present scheme therefore anchors the shipped
constant preferentially to the arm that is both less informative and unreproducible,
and it does so for events (short summer road races) that resemble Falmouth far more
than Boston. This is a few lines to fix and should be fixed when the arms are rebuilt,
not after.

### 3.3 DEFECT — the slope validation counts one degree of freedom twice

README issue 16 and `hestia_model.py:1258-1266` both present the cool/warm ratio of
2.69 against 2.6 observed as a result that "played no part in the fit". It did.
`onderzoek_helling_2026-12-16.md` §3 solves explicitly for the W_T2 that reproduces
that very ratio and reports "W_T2 = 0.04"; §6 then selects 0.10 from the two-event
level constraint and presents the ratio as independent confirmation. The ratio was the
primary criterion in §3 and reappears as the test in §6. Worse, the clothing value
that multiplies the whole result is justified the same way: `hestia_model.py:2054-2061`
states that clo 0.20 above 18 °C "is not a guess" because the observed Falmouth WBGT
slope of 1.26/°C is reproduced at 0.20 and not at 0.10 or 0.30. So **W_T2, clo, and
the intercept are all fitted against the same eight Falmouth editions plus one pooled
Boston figure**, and issue 20 already records that clo and W_T2 trade off along a
ridge rather than meeting at a point. Three parameters against roughly nine correlated
aggregate observations, with the "unfitted" check drawn from the same nine, is not the
three-independent-constraints story the README tells. The §9 addendum
("the strength claimed for it does not stand") is the honest version; the README has
not caught up with it.

### 3.4 DEFECT — the model produces non-physiological outputs just outside its operating point

`voorstel_kleding_2026-12-17.md` §1 reports core temperatures of 41.78, 42.65, 43.92
and 44.97 °C from parameter combinations that differ from the default only by a
clothing step (0.2 → 0.4 → 0.8 clo), and `onderzoek_koude_2026-12-17.md` §7 calls a
core of 42.40 °C "a correct response to over-dressing in heat". It is not correct: it
is a model with no termination condition integrating heat into a person who in reality
stops, collapses, or dies. JOS-3 was never intended to be run through that regime, and
`T_THERMAL_ONLY_CRITICAL = 42.0` exists as a *flag* rather than as a guard. Two
consequences. First, the suite has no bound beyond which it refuses to report, which
matters most for Klimatos, whose whole purpose is to run conditions the calibration
never saw. Second, some conclusions drawn from those sweeps — the "steep cliff" and
the "narrow usable window" for clothing — are partly statements about a numerical
runaway, not about physiology, and should not be carried into advice.

### 3.5 DEFECT — stale text in the generated report

`generate_event_report.py:402` (Dutch) and `:407` (English) still tell the reader
"Heat exhaustion (EHE) has no calibration of its own yet", in the same report that now
prints a calibrated EHE row (lines 145, 195). Small, but it is in the artefact that
goes to the organiser, and it is exactly the kind of drift the project otherwise
guards against. Related: `Klimatos_ClimateShift.py:3984` still prints "(fit at reduced
N=200)" for an intercept that was refitted at N=5000.

### 3.6 WEAK — four endpoints are one model with four offsets

All four endpoints share the identical score (`hestia_model.py:6085-6092`) and differ
only in `intercept_kal`. Because the probabilities are small, σ(a+s) ≈ e^a·e^s, so the
four outputs are very nearly proportional to each other at every condition. The report
says this plainly ("the outcomes move in a fixed proportion"), which is to its credit,
but it means "four calibrated endpoints" overstates what exists: there is one
dose-response shape and four multipliers. The drielagen finding that the observed EHS
share of all heat illness is condition-independent (0.446 ± 0.073) happens to justify
that structure — but it also means three of the four endpoints are carrying no
information the first does not.

### 3.7 WEAK — the reported uncertainty band is narrower than the known uncertainty

The band is `intercept_kal ± 0.5` log-odds (hestia_model.py:539-540, ~×1.65 in odds),
correctly labelled as not a confidence interval. But the known, *already measured*
sensitivities are larger than that: ±0.1 clo moves the Falmouth endpoint by a factor
of 3.5 to 13 (`hestia_model.py:2075-2078`), the clo/W_T2 ridge is open (issue 20), the
pending Riegel refit is +0.13 log-odds with marathon predictions 10-13 % low (issue
24), and the Boston arm may be wrong by 3 °C of WBGT. A professional reading
"1.5 per 1,000 (range 0.9-2.5)" will not infer "could plausibly be 0.5 or 5". The
report's prose does say the band covers only the calibration, but prose loses to a
bracket.

### 3.8 WEAK — the conjunctive criterion is not what the headline number uses

The README names the conjunctive criterion (hot core *and* no cardiac reserve, at the
same moment) as one of the author's own contributions, and it is a good idea. But the
number the reports print is the *additive* logistic score, in which — at the cool end,
which is where Boston and most Dutch events sit — the temperature terms contribute
nothing at all (both are `max(0, T−39.5)` and `max(0, T−40.5)` with median peak cores
near 39.2 °C) and the result is essentially a monotone transform of the cardiac
reserve distribution plus a dehydration term. The conjunctive criterion survives only
as a raw screening count that runs 12-18× the calibrated rate. So the suite's
distinctive physiological idea and its reported risk number are two different things,
and a reader of the README will not know that. Related: `W_C`'s threshold of 2.0 L/min
is the same constant as `CO_RESERVE_PACING_THRESHOLD` (hestia_model.py:1991), justified
there as "reuses the same 2.0 L/min reference already used elsewhere… not a new,
independently-chosen number" — a circular justification between two modules, and a
threshold that 74-90 % of the field crosses, so it mostly re-expresses the intercept.

### 3.9 Acknowledged limitations I would rank highest among the acknowledged ones

Issue 9 (JOS-3 core too warm when running below WBGT ≈18, by 0.6-1.3 °C below WBGT 12,
with the mitigation `COLD_SKIN_LIMIT_K` **off by default**, `jos3_leeftijd.py:120`) is
in my judgement under-ranked at number 9. All five Boston calibration editions sit
inside that regime. Issue 13 (HUTAS wettedness untested in humid heat) bears directly
on Dutch summer events. Issue 2 (heart-rate recovery set on one runner) and issue 4
(age effect fitted on ten trained runners) are honest and bounded. Issue 3 (no terrain
factor) matters more than it looks for the walkers/Four Days Marches use.

---

## 4. The calibration chain specifically

**Can the scheme carry what is asked of it?** Partly, and less than the structure
suggests. What the chain actually contains is: one dose-response shape, four
multiplicative offsets, three free parameters (intercept, W_T2, clo) that are not
jointly identifiable, and an observational base of eight resolved editions of one
11.26 km August race, one pooled figure from a 42.195 km April race, and one edition
of one Dutch race. Against that, the scheme is asked to deliver absolute incidence at
arbitrary distances, arbitrary weather, walkers, workers, and climate projections to
2100. It cannot carry that, and nothing in it is rigged to pretend otherwise — the
limitation is structural, not deceptive.

**Are the fitted intercepts identifiable?** One at a time, yes; jointly, no.

- `ehs`: one parameter, two aggregate targets → over-determined by one, so the
  residual is informative. But the residual's *split* is forced: the −28 % / +22 %
  figures are not two independent findings, they are the weighted partition of a
  single misfit (84,000·ln 0.72 + 136,161·ln 1.22 ≈ 0, as `kosten()` requires). The
  one real quantity is that the model's Falmouth:Boston ratio is 3.31 where the
  observed is 5.60 — a factor 1.69, about 0.53 log-odds. Reporting it as two numbers
  with signs invites reading it as two mechanisms.
- `ehe`: one parameter, one target (the Falmouth heat-exhaustion mean) → exactly
  determined, zero degrees of freedom, and therefore untestable by construction. The
  per-edition deviations (+10 to −42 %) are the only evidence it carries, and they
  come from the same editions. Fitted, moreover, to a target the code itself documents
  as a medical-tent lower bound of unknown size.
- `hospitalisation`: one parameter, one target, 50 ambulance transports at one
  edition of one race. Identifiable, and at `N=200` default in
  `intercept_estimation.py:81` the seed spread was once measured at 0.67 log-odds
  (a factor 2 in odds) because the endpoint rests on the 0.3-1.1 % of participants
  above 40.5 °C. Shipped at N=5000, two-seed mean — adequate, but note this is the
  endpoint Klimatos projects to 2100 (`Klimatos_ClimateShift.py:580`).
- `first_aid`: fitted to the author's own estimate of its own target. Not
  identifiable from data at all; it is an assumption with a logistic wrapper, as
  issue 22 says in almost those words. Correctly demoted.

**Did the 2026-12-17 refit improve matters or move the problem?** Both, and more of
the first than the second. It genuinely improved the chain: the synthetic 18→22 °C
reference block was 3.5 °C warmer than the day it claimed to represent and ~1.02
log-odds of pure artefact (`onderzoek_intercept_2026-12-16.md` §2-3), and replacing it
with real editions removed a step that had no defence. Fitting the level on the same
kind of data the slope is tested on is the right direction, and wiring
`intercept_estimation.py` to call `kalibratie_evenementen.fit_intercepts()` so the
script and the shipped constant cannot drift apart is good engineering. But it moved
two things. First, it moved the dependency from a synthetic scenario the author
controlled onto a stored pickle whose provenance was never written down — which is
how issue 24 was found two days later, and is a worse failure mode than the one it
replaced, because an undocumented artefact looks like data. Second, it moved the
remaining error from "both events a factor 2.7 and 1.6 low" (a level error, which an
intercept can absorb) to "the events disagree by a factor 1.7 in opposite directions"
(a shape error, which an intercept cannot absorb) — which is progress in diagnosis and
a regression in apparent tidiness. The refit was the right move. It is not finished,
and the honest status of the shipped `ehs` constant today is: fitted correctly, by a
mis-weighted cost function, to one arm that reproduces and one that does not.

---

## 5. Scientific validity of the physiology

**JOS-3 patching (`jos3_leeftijd.py`).** Technically the strongest part of the suite.
The age-decrement change keeps JOS-3's own magnitudes and alters only onset and
shape (step at 60 → linear ramp 40→75), which is a defensible repair of a known
artefact — a +1.0 °C core step for one birthday is indefensible in the original and
had real consequences (7 of 12 participants aged 60+ landing in the hottest 2.5 % of
an Amsterdam run). The cardiac-index interpolation through JOS-3's own group
mid-points is exact at the anchors. The fitness/heat scaling on top (anchors 0.80 /
1.00 and heat factor 0.5) is fitted to the ten Emmen runners and validated on the same
ten, as the README states; it is a free parameter wearing a literature citation, and
the direction is supported (Kenney) while the magnitude is not. The deeper issue,
flagged in the module's own docstring, is that *JOS-3 is validated at rest and moderate
activity and the suite runs it at par 9-11 routinely*; `onderzoek_koude_2026-12-17.md`
§4 shows the cold-end inversion sets in somewhere between par 6 and par 9, i.e. at the
boundary of the validated envelope. The repair turned out to be the clothing input
rather than the control law, which is the better answer, but the envelope problem
remains and `COLD_SKIN_LIMIT_K` being `None` by default means no Boston or Dutch
cool-weather run in this repository has it engaged. One narrow code risk: `_rebuild()`
captures `dict(_threg.__dict__)` as the rebuilt function's globals at patch time, so
any later patching of pythermalcomfort internals would not be seen by the rebuilt
functions. Not currently a bug; worth a comment.

**Collapse score and Z_WEIGHTS (`hestia_model.py:1277-1280`).** W_T1 = 1.0, W_C = 0.8,
W_D = 0.5 are expert judgement with no interval, which the documentation states
clearly. W_T2 = 0.1 is now data-informed, and lowering it from 4.0 was unambiguously
right: the literature cited (Veltmeijer 2015: 15 % of healthy finishers at or above
40 °C; Veltmeijer 2017: 41.2 °C without clinical signs) makes a steep penalty above
40.5 °C indefensible, and a modelled cool/warm ratio of 44.6 against 2.6 observed is a
refutation by any standard. My reservations are about what replaced it, not about the
removal: (a) the additive form double-counts, as §2 of the same note argues, because
Gonzalez-Alonso 1999 shows the thermal and circulatory limits are reached together
rather than independently; (b) with W_T2 ≈ 0 the second temperature term is now nearly
inert, so the score is effectively three terms, two of which (W_C and W_D) describe
the same circulatory depletion; (c) `res_min_collapse` silently defaults NaN to 2.0
(line 6085), i.e. a missing reserve reads as "no penalty" rather than as an error.
Overall: the score is a plausible monotone index, it is not a dose-response curve in
the pharmacological sense, and it should not be described as one.

**Cardiovascular ceiling.** Conceptually the best original idea in the suite, and the
only part with an independent empirical hook: `voorstel_drielagen_2026-12-17.md` §3
found the bare ceiling event predicts observed Falmouth heat illness at r² = 0.925
with *no fitted parameter*, against 0.898 for the five-parameter risk function. That
is a striking result and the project's own Boston test (§9) correctly refused to let
it stand as transferable (conversion factor 12.0 at Falmouth, 22.9 at Boston). The
ceiling's realised behaviour is now well characterised after the issue-25 repair:
untouched median, action only in the tail (5th percentile of reserve −0.59 → −0.02),
removing ~18-20 % of cases roughly uniformly across durations. The weak point is the
gain: ~0.70-0.9 L/min of reserve per percentage point of body-mass loss. The project
has itself identified this as the first thing to doubt, and I agree — that is steep
enough that if it is wrong, everything duration-dependent in the suite is wrong with
it, and it is a single laboratory measurement away from being settled.

**Clothing and absorptivity (added 2026-12-17).** The absorptivity repair is clearly
correct as a direction: dressing every simulated runner in a 0.95 black globe was a
real error, and `mrt_lichaam()` (line 2029) scales only the shortwave part, identified
by GHI > 0, leaving MRT and therefore WBGT untouched. That is the right surgical
scope. The default 0.70 is judgement, bounded by a sensible option table, and the
sensitivity (factor 2.1 between black and white at Falmouth 2015) is documented. The
`KLEDING_PER_TEMPERATUUR` table is where I would push back. Its warm entry is fitted
to the Falmouth slope (so it is not independent of W_T2 or the intercept, see §3.3);
its cold entries are explicitly unsupported (issue 20: "the cold half of the as-worn
table has no empirical support"); and as of 2026-12-19 `kalibratie_armen.py` puts that
table *into the calibration path*, so an unvalidated table now co-determines the
shipped intercepts. The stated reason — it "removes a free parameter" — is only half
true: it replaces a visible hand-set parameter with an invisible table-set one. Given
that ±0.1 clo moves the endpoint by a factor 3.5-13, that is the single highest-leverage
unmeasured input in the suite, and "what runners wore" is, as the project notes, a
countable thing rather than a study.

---

## 6. Answers to the questions put to me

### a. Is there a pattern in the kind of claim that failed, and is it still present?

Yes, and it is sharp. Every claim that failed was a **mechanism attributed from an
uncontrolled comparison**, where one factor was varied, an effect was observed, and the
cause was assigned to the thing the analyst was thinking about rather than to the thing
that moved. The three cases are the same shape:

- *Three layers:* the ceiling event predicts Falmouth heat illness → therefore the
  conversion factor is a human susceptibility fraction. Refuted by varying the event:
  12.0 at Falmouth, 22.9 at Boston. The quantity measured was event-specific, not
  person-specific.
- *Cold:* the core inverts below 14 °C → therefore JOS-3's vasomotor control law is at
  fault. Refuted by varying clothing, which was held at 0.2 clo throughout the sweep
  that "isolated" the control law.
- *Clothing (17:00 verdict):* measured in bare JOS-3 with MRT = air temperature →
  therefore clothing is second-order. Refuted by adding the radiant load the real event
  has.
- The fourth, *the exclusive severity band*, failed against a table already in the
  citation list — i.e. against evidence the repository held but had not read.

The common failure is **the held-fixed variable that was wrong**, not arithmetic or
code. And yes, the pattern is still present in the later work, twice:

1. **`onderzoek_plateau_2026-12-18.md`, final paragraph before Sources**, still says
   "The feedback also explains the cancellation rather than leaving it a coincidence:
   the core plateaus *because* the workload is pulled down as the reserve falls". The
   2026-12-19 measurement inserted higher up in the same file refutes its premise: the
   ceiling does not touch the median runner (peak T 39.57 vs 39.59, reserve 1.17 either
   way), and the plateau was measured on the median. The correction was applied to the
   gain inference and not to the mechanism claim sitting three paragraphs below it. Same
   shape as the cold error: a mechanism attributed to the feature under discussion.
2. **README issue 23**, which names a missing short-race penalty as "the first
   mechanistic candidate" for the event offset. See (b): the repository's own evidence
   points elsewhere first, and the claim survives because it was found rather than
   because it was tested against its rivals.

The structural remedy is not more care. It is the one the project has already half
built: before attributing a mechanism, write down the list of everything held fixed in
the comparison, and vary the two most suspicious of them. In all three refuted cases
the refuting variable was on that list and was not varied until afterwards.

### b. Is a missing short-race penalty the best explanation of −28 % / +22 %, or the one you became attached to?

It is the one you became attached to, and the repository contains at least two better
candidates, one of which is also a known issue.

First, note the quantity is smaller and different from how it is stated. −28 % and
+22 % are not two facts; they are one fact (model Falmouth:Boston ratio 3.31 vs
observed 5.60, ≈0.53 log-odds) split by a weighting choice that is itself wrong
(§3.2). With case-count weighting the same single gap would print as −11 % / +51 % —
i.e. "Boston badly over-predicted" rather than "both events moderately off in opposite
directions". That reframing already undercuts the symmetry that makes a distance
penalty look natural.

Second, the preferable explanations, in order:

1. **The cool end is over-predicted, by two mechanisms the repository has already
   documented.** All five Boston editions sit at WBGT ≤ 18, inside the regime where
   issue 9 says the modelled peak core is 0.6-1.3 °C too high because JOS-3
   vasoconstricts at running intensity — and the mitigation is off by default. Issue 19
   adds a second cool-end inflation: every Boston edition in the arm was run at summer
   clothing. Both push Boston's modelled rate up and therefore the single intercept
   down, which is exactly the observed sign pattern. This explanation is strengthened,
   not weakened, by the finding that the stored Boston weather is *too cool* against
   Breslow's 17-20 °C: if the real editions were warmer than modelled and the model is
   already over-predicting them, the shortfall sits in how the model behaves in cool
   conditions, not in distance.
2. **Ascertainment.** Falmouth has a dedicated cooling tent, measures rectal
   temperature as routine, and the series exists *because* of that; Boston's 0.37/1000
   is EHS with CNS dysfunction recorded through ordinary race medical care. A factor of
   two in recording fraction between those two protocols is unremarkable, and
   `onderzoek_causaliteit_vervolg_2026-12-18.md` §5 already says this is boundable from
   the papers. It is also, unlike distance, a path that cannot be wrong in sign.
3. **The pace model, which the project then proved was in fact contributing.** The
   Riegel repair of 2026-12-18 lowered the marathon rate 18.7 %. Applied to Boston's
   0.452, that is ≈0.367 against 0.370 observed. The short-race penalty was named on
   2026-12-18 as the first candidate for an offset that the same day's other change
   largely accounts for at the Boston end. That is the attachment showing.

A fourth consideration disfavours distance specifically: the suite matches the
*within*-Falmouth slope (2.69 vs 2.6) but under-predicts the *between*-event contrast
by 1.69 across ~11 °C of WBGT. Extrapolating Falmouth's own fitted slope
(≈0.128 log/°C) down to Boston's conditions predicts a ratio near 4.7, against 5.6
observed and 3.31 modelled. The model is too flat at the cool end, which is a weather
statement, not a distance statement — and flattening at the cool end is precisely what
lowering W_T2 to 0.1 did.

**What would distinguish them,** cheapest first:
- Rerun the five Boston editions with `COLD_SKIN_LIMIT_K = 2.0` and the as-worn
  clothing table, and refit. If the gap shrinks materially, it is cool-end physiology.
  This costs one evening and no new data.
- Run the nineteen 10 km races of Breslow 2019, as
  `onderzoek_causaliteit_vervolg_2026-12-18.md` §3 already proposes: one distance, one
  protocol, weather varying. Distance is held fixed by construction, so any level
  offset there is ascertainment or field, and the slope test is independent of
  Falmouth. This is the decisive experiment in the whole repository and it needs no new
  data.
- Only if both of those leave a residual ordered by distance does a short-race penalty
  become the leading candidate — and then Vermont City (ten editions, intermediate
  distance and season) discriminates it from season.

### c. Is `riegel_exponent()` defensible, or a fitted constant dressed as a derivation?

Defensible, with one significant caveat, and the comment block is more honest than most
published parameter choices. The derivation is arithmetically correct
(ln 1.043 / ln 2.621 = 0.044) and the structural choices are right: keep 1.06 where
Vickers confirmed it, blend in log-distance so nothing steps at 21.1 km, hold constant
beyond the marathon rather than extrapolate. It is *not* circular — it is derived from
an external paper's reported error, not fitted to the suite's own distance anomaly —
and the note states outright that it is derived here and that Vickers publishes no such
exponent.

The caveat is the one the comment itself names and then sets aside: the same median
error implies 1.13 from a 21.1 km anchor and 1.104 from the 16.1 km anchor, so the
*correction itself* (0.044) carries an anchor-dependence of about 0.026 — roughly 60 %
of its own size. The block calls that "the signature of the power law failing — noted
rather than hidden", which is fair, but the consequence is not drawn: a constant whose
uncertainty is 60 % of its magnitude should not be shipped as a single value with three
decimals and its effect quoted as "the marathon rate falls 18.7 %". There is a second,
smaller soft spot: the 230 min denominator. At a median recreational marathon of 260
min the same 10 min gives 1.099 rather than 1.104 — immaterial numerically, but it
shows the input is a round number chosen by the analyst, not read from the paper.

So: it is a *derived estimate*, not a fitted constant, and it belongs in the code. What
it does not yet have, and should, is a stated interval (something like 1.08-1.13) and
one sensitivity run showing what the endpoint does across it. Treat it as you would a
measured gain with ±60 % tolerance: usable, and never quoted to three figures.

### d. Is the cancellation a real property of the model or an artefact of the setup?

Mostly a real property of the model at that operating point, reported with far more
precision than the experiment supports, and resting on inputs that were superseded
within the same 48 hours.

What is real: the two controlled direct effects (×1.65-1.94 for intensity, ×1.66-1.95
for duration) are genuine gains of the structural equations, measured at matched
weather and population, and the open-loop check of 2026-12-19 removed the obvious
confound (0.70 vs 0.71 L/min per pp). The qualitative statement — the suite gives
exposure duration roughly the same weight as intensity, so the total distance effect
nearly vanishes — is sound and is a real, falsifiable property.

What is artefact or over-claim:

1. **The number 0.99 is not a measurement, it is two numbers divided.** 0.699 and
   0.704 per 1000 come from a mean of 2000 sigmoids dominated by a small tail; no
   seed spread, no interval, no sensitivity is reported for either, and the project's
   own seed test (15 December, n = 1000 at DtD: 0.56-2.17 per 1000 across six seeds)
   shows this quantity is not stable to two decimals. "Factor 0.99" should be "the two
   cells are indistinguishable at this sample size", which is a weaker and truer
   statement.
2. **The cell coordinates came from the pace model that was being repaired at the
   same time.** 1.10 h and 4.45 h are "the median finishing times the free-pace runs
   produced", i.e. produced under the old 1.06 exponent. With the repaired exponent the
   marathon arm is slower and less intense, which moves *both* coordinates of the
   marathon cell in the direction that breaks the cancellation. The 2×2 should be rerun
   on the current pace model before the cancellation is relied on.
3. **The levels chosen are the model's own, not the world's.** MET 9.8 vs 11.0 is a
   12 % intensity contrast taken from the suite's own pacing; if the real intensity
   contrast between an 11 km race and a marathon is larger, the cancellation does not
   hold even inside the model.
4. **It is one weather, one population, one clothing value, one seed.** The equality of
   two gains measured at a single operating point of a non-linear system is a local
   property. Nothing establishes it holds at WBGT 15 or 29.

The claim I would stand behind is: *at WBGT ~24, with this field, the suite's intensity
and duration channels have gains that agree to within the resolution of the
experiment, which is why no net distance effect appears.* That is still a strong and
useful result, and it is still falsifiable through the duration gain.

### e. Documentation versus working code — healthy, or a substitute for fixing?

Blunt answer: the ratio is healthy, the *form* is not, and in one specific respect
recording has substituted for fixing.

The quantity is not the problem. Roughly 60,000 lines of Python against ~250 kB of
CHANGELOG, 212 kB of technical reference and a dozen research notes is about right for
software whose correctness claims rest on judgement calls rather than on proofs. For
this kind of work the reasoning *is* part of the deliverable, and a reader who has to
decide whether to trust a number cannot do it from code alone.

Three real problems with the form:

1. **README's issue list is no longer a list of issues.** Issue 23 runs to about 500
   words with three dated corrections inside it; issue 24 is longer and contains its own
   narrative of discovery; issue 14 is an essay. A known-issues table is a control
   document — a reader uses it to decide what not to trust — and a control document that
   takes forty minutes to read is not performing that function. The narrative belongs in
   the notes, which already exist; each issue needs three lines and a pointer.
2. **The notes are a diary with a reference's filename.** They are dated by discovery
   and read chronologically, corrections are inserted in place, and finding the current
   status of (say) the clothing question requires reading four documents in the right
   order and knowing which paragraphs were retracted. The 2026-12-20 state of each open
   question is nowhere written down in one place.
3. **The retractions are not propagated.** This is the one place where recording has
   genuinely substituted for fixing, and it is not hypothetical: the §9 retraction of
   the two-event result never reached README issue 16, which still presents the
   cool/warm ratio as unfitted; the plateau note's own correction never reached the
   mechanism claim three paragraphs below it; the EHE calibration never reached the
   report text that tells organisers EHE has no calibration. Each of those is a case
   where a correction was *written* and the artefact it corrects was left standing.

So: not too much documentation. Documentation with no index, no status summary, and no
rule that a correction must be chased into every place that repeats the claim.

### f. The single change that would most improve trustworthiness

**Rebuild both calibration arms from `kalibratie_armen.py` with recorded provenance,
and fix the cost function's weighting to case counts in the same commit.** Nothing else
comes close. Today the suite's entire absolute scale descends from one constant whose
dominant input cannot be regenerated and disagrees with the paper its target comes
from, through a cost function that gives that input 1.62× the weight of the arm that
does reproduce when the information in the data says it should have about 0.29×. Until
that is done, every other improvement — better weights, clinical data, new events —
is built on a number that cannot be audited; after it is done, every one of them
becomes checkable. The decision has already been taken and the configuration already
written down with its reasons; what remains is the weather data and one correction to
`kosten()`.

If a second were allowed: run the nineteen 10 km races of Breslow 2019. One distance,
one protocol, varying weather, no new data needed, and it independently tests the one
thing the suite most depends on and has only ever tested at one event.

### g. How distinctive is the suite, really?

Distinctive in its combination and in one specific component; not distinctive in its
parts. Taking the layers one at a time:

**Individual heat-strain physiology — not novel, and not claimed to be.** This is
dense prior art: JOS-3 itself (Takahashi 2020, via pythermalcomfort, which the suite
uses rather than reimplements), the Fiala/FPC and UTCI-Fiala models, Stolwijk's
original 25-node model and Tanabe's 65MN, USARIEM's SCENARIO and the Heat Strain
Decision Aid (and the related Probability of Survival Decision Aid), ISO 7933's
Predicted Heat Strain (which the suite itself uses as a cross-check in work mode), and
in the Netherlands specifically **ThermoSEM** (TU Eindhoven / TNO, individualised
thermophysiology, Kingma and van Marken Lichtenbelt's line of work) — which is
directly comparable, better validated at the individual level, and sits with people the
author is already in contact with. The README is appropriately clear that the parts
are existing work.

**The event-level population Monte Carlo — thinly populated, and the suite's strongest
original claim.** Running a synthetic field of thousands of individually-sampled
participants (age, BMI, VO2max correlated with pace, acclimatisation, own pacing
with a cardiovascular ceiling) through a coupled thermophysiology model for a specific
race on specific weather is something I can find no direct counterpart for, open or
commercial. The literature on mass-participation heat illness is overwhelmingly
epidemiological — incidence against WBGT across editions (Roberts, DeMartini, Stearns,
Breslow, Hosokawa) — and the operational tools are environmental indices with flag
systems. Nobody appears to be simulating the field.

**Calibration to observed event outcomes — genuinely unusual.** Thermophysiological
models are normally validated against laboratory core temperature, not against medical
incidence at real events. Tying a mechanistic model's output to counted EHS cases
across editions, and then testing the slope out of sample, is a design I have not seen
elsewhere — and it is also, as section 4 shows, the weakest-executed part. The *idea*
is more valuable than its current state.

**Climate projection — not novel.** Trends in WBGT/UTCI over sliding windows from
reanalysis is standard climate-service work, done at scale by Copernicus, national
meteorological services, and research groups. HEAT-Lim is third-party code. What is
unusual is running a *specific recurring event's* risk forward rather than a grid
index — a presentation and framing difference rather than a methodological one.

**The ERA5 coastal correction (`era5_kustcorrectie.py`, THALASSA).** Worth naming
separately: this is a real, independently useful piece of work with a strict
leave-neighbours-out test, and it is the part most likely to interest KNMI on its own
merits regardless of the rest.

**Named comparators and what they do not do.** KNMI/TNO **hittekracht** is an
environmental index: it combines temperature, humidity, wind and radiation into a 0-10
scale built on WBGT and ISO 7243, names vulnerable groups, and explicitly treats
personal factors (age, fitness, clothing, acclimatisation) as a *separate* concept
("hittefit") rather than modelling them — so it is not a competitor to HESTIA, it is
the layer HESTIA sits above. `pythermalcomfort` is a library, not a model of anyone's
event. Heat-health warning systems (the Dutch Nationaal Hitteplan, European HHWS)
trigger on weather thresholds and mortality statistics, not on physiology. The
Atsusa-type watch apps estimate individual strain in real time, which is a different
problem (now, one person, measured) from the suite's (a field, in advance,
simulated). The CORE sensor's algorithm estimates core temperature from heat flux, and
is a *reference* for the suite rather than a rival.

So, specifically: the physiology is prior art, the climate layer is prior art, and the
distinctive parts are (i) the synthetic event field, (ii) calibration against counted
event outcomes, and (iii) the chain running from reanalysis weather through an
individual's physiology to an event-level expected case count and then forward in
climate. (iii) is real and I can name no counterpart. It is also, exactly because
nobody else has built it, the thing most in need of the external validation the suite
does not yet have — novelty and unverifiability are the same fact here.

### h. Too complex, or complexity the question demands?

Both, and the two are separable by a simple test: does this component change the
number in a way a user could check? Complexity that answers the question survives that
test; accumulated complexity does not.

**Four calibrated endpoints: no, it does not need four.** As §3.6 shows, they share
one score and differ only by an intercept, so at the probabilities involved they are
near-exactly proportional; and the project's own finding that the EHS share of all
heat illness is condition-independent (0.446 ± 0.073) says the data agree. What is
needed is one calibrated quantity — total heat illness, which is the best-counted
thing — plus published severity shares applied to it. That is one parameter where
there are now four, three of which are fitted to one event each (and one to an
estimate). This is the clearest cut available.

**Four weighted terms in the collapse score: no.** W_T2 is now ≈0 and nearly inert;
W_C and W_D both measure circulatory depletion, with W_C's threshold crossed by 74-90 %
of the field so that it largely re-expresses the intercept. The score is doing the
work of about two terms with four names, and the parameters are not identifiable
(the clo/W_T2 ridge). A two-term conjunctive form — or the bare ceiling event, which
matched the five-parameter function at Falmouth with no parameters at all — would be
both simpler and more defensible. I would not throw away the ceiling-event finding of
`voorstel_drielagen` §3 merely because its *transfer* claim failed; the parameter
economy survived that test.

**Clothing and absorptivity: yes, this earns its keep — it is the clearest case of
demanded complexity in the whole suite.** A ±0.1 clo step moves the endpoint by a
factor 3.5-13 and black-vs-white clothing by 2.1. Something that large is not a
refinement; omitting it was the error. What does *not* earn its keep is the
unvalidated cold half of the as-worn table now sitting inside the calibration path
(§5), and the advisory layer (recommended clothing, colour advice) which the project's
own note concedes is unvalidatable. Keep the physics, keep the warm entry, keep the
absorptivity constant; drop the advice feature until there is a field count of what
runners wear.

**Research notes: currently a diary, and they should be a reference.** See (e). The
content must not be cut — it is the audit trail and much of it is the best thinking in
the project. What must change is the form: one STATUS.md giving, per open question,
the current answer and the document that holds it, and a rule that a retraction is not
finished until every place repeating the claim has been chased down.

**What must not be cut, under any circumstance:** the error record and the retractions
(they are the reason the rest is credible); the physiology chain itself (weather →
individual → field) which is the suite's reason to exist; the reproducibility
machinery (per-participant seeds, golden reference, version pinning); the report's
uncertainty language; and the ERA5 coastal correction, which stands on its own.

**The honest answer to the question as asked.** The complexity is not mostly
accumulated — most of it is the price of refusing to answer a physiological question
with a weather index, and that refusal is the project's entire point and is correct.
But the suite has reached the size at which the *calibration* layer is now more complex
than the data can support, while the *physiology* layer is roughly as complex as the
question demands. The right move is not to simplify the physics. It is to simplify the
risk layer down to what nine aggregate observations can identify — one shape, one
level, published severity shares — and spend the freed effort on getting a second
independent event series and the Radboudumc cardiac-output measurement. A model with
fewer fitted parameters and two independent validations would be trusted more, and
deserve to be, than the present one with more of both.

---

## Closing note

I have been asked not to soften findings, so let me be equally plain in the other
direction: the two things I would most want to change in this repository — the
unreproducible arm and the double-counted degree of freedom — are both things the
repository found and wrote down itself, before I arrived. That is unusual and it is the
reason I can give a positive verdict on the work while being negative about the
numbers. An instrument whose builder knows and records where it is out of calibration
is a usable instrument. One whose builder does not is not, however good its readings
look.
