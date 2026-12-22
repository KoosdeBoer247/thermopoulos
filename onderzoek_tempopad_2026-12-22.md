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
