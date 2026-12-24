# A calibration point for the pace-weather path, and why it changes the repair order

**Date:** 2026-12-22 · **Prompted by:** the author asking to start with the
published calibration point for the missing anticipatory-pace path, before
anything is built.

## 1. The calibration point exists, and it is a strong one

According to PubMed, the anchor is El Helou et al., which analysed six marathons
(Paris, London, Berlin, Boston, Chicago, New York) over 2001 to 2010 --
1,791,972 finisher performances across 60 races (doi
10.1371/journal.pone.0037407, read in full apart from Table S3). Two details make
it unusually well matched to this suite:

- Air temperature was taken hourly and **averaged over the first four hours after
  the start**, which is the same windowing `kalibratie_armen.py` already applies
  to the race window.
- The dataset runs from **1.7 degC (Chicago 2009) to 25.2 degC (Boston 2004)**, so
  it covers the cool end where the suite's defect lives, which the WBGT-based
  studies do not.

The relation is a second-degree polynomial of running speed against air
temperature, fitted per performance level and gender. **The optima for maximal
mean speed run from 3.8 degC to 9.9 degC depending on performance level**; the two
named in the text are women's P1 at 9.9 degC (r2 = 0.27) and men's Q1 at 6 degC
(r2 = 0.24). Above the optimum, women's P1 loses about 0.03 % of speed per degree.
Below the optimum the authors state that large decreases in temperature also
reduce performance, but they do not quantify it.

Two companions sharpen it. Ely et al. quantified the warm side over 7 marathons
and 140 race-years, with WBGT quartiles of 5.1-10, 10.1-15, 15.1-20 and
20.1-25 degC: the top three men were slower than the course record by 1.7, 2.5, 3.3
and 4.5 % across those quartiles, and the 25th, 50th, 100th and 300th finishers
slowed MORE than the faster runners as WBGT rose (doi
10.1249/mss.0b013e31802d3aba, not read in full). That ordering matters here,
because this suite's population is recreational, so the relevant penalties are
the 100th and 300th place figures and not the leaders'.

And Ely et al. 2008 give the mechanism, which settles where the change belongs in
the code: slower runners' penalty comes from running more slowly from start to
finish rather than from decelerating harder late (doi
10.1249/MSS.0b013e3181788da9, not read in full). So the weather belongs in the
CHOSEN pace -- `sample_recreational_pace_min_per_km` -- and not in the Riegel
fatigue exponent.

## 2. This overturns the repair order I proposed an hour ago

`onderzoek_koudeomkering_dag_2026-12-22.md` section 3 says: add the pace path
first, then damp the cold-skin path. That is wrong, and the reason is in El
Helou's optima.

**The performance optimum of 3.8 to 9.9 degC air sits exactly where the suite puts
its spurious core maximum (39.20 degC at 10 degC air).** That is not a coincidence
of numbers: the temperature at which runners perform best is the temperature at
which they sustain the highest metabolic heat production. So a REAL elevation of
core temperature near 4 to 10 degC air is physiologically expected, arriving
through the pace path.

Which creates a trap. At Veltmeijer's 10.5 degC the suite currently matches the
field: a median finish core of 39.08 against an observed mean of 39.2
(`onderzoek_veltmeijer_index_2026-12-22.md`). Adding the pace path while the
inversion is still in place would push that point up and break the one cool-weather
agreement the suite has. Removing the inversion alone pushes it down to 38.68,
which is already measured.

So the two changes are **jointly constrained, not sequential**. The Veltmeijer
point at 10.5 degC is the anchor that has to be held while the inversion comes out
and the pace path goes in. Either change alone moves it the wrong way, in opposite
directions.

## 3. The free-parameter risk, named before it is created

If the pace path's magnitude is chosen so that the Veltmeijer point still matches,
it becomes a fitted parameter and the suite gains another degree of freedom on the
same ridge that issue 20 already records for clo and W_T2. That is the failure
mode to avoid, and it is avoidable: the magnitude is available independently from
El Helou's per-level quadratics and Ely's per-place penalties. Calibrate it there,
then CHECK Veltmeijer. Never the other way round.

## 4. What is missing, and what I could not reach

Two items carry the per-level magnitudes and neither opens from here:

- **El Helou's Table S3**, which holds the optima and speed losses for every
  performance level. It is a separate .docx in the supplementary material; the
  article text gives only the 3.8 to 9.9 degC range and the two named fits.
- **Ely 2007's per-place table**, with the penalties for the 25th, 100th and 300th
  finishers by WBGT quartile. The paper has no PubMed Central copy and the
  publisher's text is behind a paywall; the abstract gives only the top-three-men
  figures.

Without those the pace path's magnitude for a recreational field has no
independent anchor, and section 3 says what happens then.

## Sources

Read in full: El Helou 2012, apart from Table S3. Abstract only, and marked at
each citation: Ely 2007, Ely 2008, Montain 2007. All four DOIs resolve, none is
retracted and none carries a correction or expression of concern.

---

## 5. Addendum: the paper arrived, and the pace path turns out to be too small

The author supplied the full PDF. Table S3 is still a separate .docx and is not in
it, but the main text carries more than the article page did, and it changes the
answer.

### Table S3 may not be needed, because El Helou contradicts Ely

The paper's Discussion states plainly that the ability dependence other studies
reported is **not supported** once the full range of finishers is analysed, and
that at a population level temperature causes its full effect whatever the
initial capacity. Table 2 backs that: the Spearman correlations with temperature
are 0.31, 0.30 and 0.35 for women's P1, median and Q1, and 0.48, 0.40 and 0.44
for men's -- similar across levels within each gender.

That is a direct disagreement with Ely 2007, which found slower runners penalised
more. El Helou has the stronger design for this question: the whole field rather
than the 25th, 100th and 300th places. If level-independence holds, the pace
offset is a single uniform shift and Table S3 stops being a blocker.

A second check supports it. The curvature of the speed-temperature parabola can
be derived two independent ways: from the paper's own statement that 1 degC above
the women's P1 optimum costs 0.03 % of speed, and from reading men's Q1 off
Figure 3B. They give 1.134e-3 and 1.136e-3 m/s per degC squared. The first is the
paper's number; the second is my eye-read of a reproduced figure and is not a
measurement. Their agreement is a consistency check, not a confirmation.

### The published withdrawal curve, exactly as printed

`%withdrawals = -0.59*t + 0.02*t^2 + 5.75` (r2 = 0.36, p < 0.0001). Its minimum is
at **14.75 degC with 1.40 % withdrawals**, and it gives 4.65 % at 2 degC against
3.50 % at 25 degC -- so in this dataset the cold arm is the steeper one. That
matches Roberts' hypothermia arm and is a usable curve in its own right.

Note that the withdrawal optimum (14.75 degC) is well warmer than the speed optima
(3.8 to 9.9 degC). Runners go fastest around 4 to 10 degC but drop out least around
15.

### And the decisive number: the pace path is too small to substitute

The DAG note argued that the pace path and the inversion are substitutes for the
same symptom, so that adding the first would make removing the second safe. The
calibrated magnitude refutes that.

At Veltmeijer's 10.5 degC the field runs about 5.0 % faster than at 20.2 degC, the
coolest Falmouth edition the arms rest on. Converting at the suite's own measured
sensitivity -- one sd of %VO2max, 8.4 %, is worth 0.21 degC of peak core -- that is
about **0.125 degC of extra core**. The cold-skin limit removes **0.52 degC** at that
same condition. **The pace path covers about a quarter of it.** Across the whole
cool range, 2 to 18 degC, the pace spread is 3.4 %, worth about 0.085 degC.

That conversion is itself an estimate: it assumes MET scales linearly with speed
and borrows a core sensitivity measured at another condition. But the uncertainty
in it does not close a factor of four.

For scale, measured this week: 0.035 clo moved Boston 2019's EHS rate by 37 %; a
set-point spread of 0.2 degC at the measured gain of 0.689 buys 0.138 degC; a
warm-up of 0.76 degC buys 0.000.

### What this means, and a pattern I should state plainly

Removing the inversion leaves a real hole that the pace path cannot fill. So one
of three things is true, and they are distinguishable: the cold-skin limit damps
too hard and a gentler bound is right; or something else that supplies
cool-weather heat is missing as well; or the Veltmeijer comparison has a flaw not
yet found. Section 2 of this document, which set the repair order on the
assumption of substitution, is withdrawn.

This is the fifth time today that a measurement has cut back a magnitude I
inferred from a mechanism's direction -- after the 0.65 degC cold bias, the warm-up,
the set-point gain and the 32 % clothing projection. The mechanism was right each
time and the size was wrong each time. I should stop proposing sizes before
measuring them, including in a causal diagram, where a correct arrow invites the
assumption that it is a strong one.

## Sources

Read in full: El Helou 2012, from the PDF the author supplied, apart from
Table S3 which the PDF does not contain. Abstract only, and marked at each
citation: Ely 2007, Ely 2008, Montain 2007.

> **Correction, 2026-12-24.** Where this document says the pacing loop absorbs about
> nine tenths of a pace perturbation, that is withdrawn. A controlled re-test with
> the loop switched off gives +0.193 degC against +0.192 with it on: the loop
> absorbs about 1 %. See the correction at the end of
> `onderzoek_warmtebronnen_koude_2026-12-22.md`.
