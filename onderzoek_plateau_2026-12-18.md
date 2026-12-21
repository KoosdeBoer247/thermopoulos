# Does the core plateau, and what does duration actually act on?

**Date:** 2026-12-18, late · **Prompted by:** the author's observation that in a cool
run the rectal temperature ought to stabilise on an elevated plateau.

## The prediction and the test

At a constant submaximal workload in compensable conditions the core settles on an
elevated plateau whose height is set by the relative intensity and is largely
independent of ambient temperature. That is the classical result of Nielsen (1938)
and Saltin & Hermansen (1966), and it has a sharp consequence for this suite: if the
core plateaus, then exposure duration cannot act on the outcome by accumulating heat,
and the duration channel measured in `onderzoek_causaliteit_2026-12-18.md` must be
something else.

Two runs, 300 runners each, fixed MET (option 2, 9.8), 4.45 h, as-worn clothing for
the air temperature, median trajectory over the whole run:

| air | WBGT | clo | % VO2max | T_rect at 10 / 25 / 50 / 75 / 100 % of the run | drift, 2nd half | last quarter |
|---|---|---|---|---|---|---|
| 10 °C | 9.5 | 0.30 | 0.720 | 38.48 / 39.24 / 39.24 / 39.20 / 39.20 | **-0.040 °C** | -0.005 °C |
| 26 °C | 23.7 | 0.20 | 0.720 | 38.29 / 39.06 / 39.14 / 39.16 / 39.17 | **+0.030 °C** | +0.007 °C |

The suite plateaus, in both conditions, by about a quarter of the way in, and holds
there for the remaining three hours. The two plateau heights are 39.20 and 39.17 °C at
the same relative intensity, across a 16 °C difference in air temperature and 14 °C in
WBGT. That is the Nielsen result, including the part that matters most: the plateau
height tracks % VO2max and not the environment. It had never been checked here and
the suite passes it.

## What the duration channel really is

If the core plateaus, the factor 1.66 to 1.95 attributed to exposure duration must
run through something else, and it does. The same 2 x 2, read by channel rather than
by rate:

| intensity held at | duration 1.10 -> 4.45 h | peak T | CO reserve | fluid loss |
|---|---|---|---|---|
| MET 9.8 | | **+0.13 °C** | **-0.91 L/min** | +1.01 pp |
| MET 11.0 | | **+0.12 °C** | **-0.87 L/min** | +1.26 pp |

Duration moves the core by a tenth of a degree and the cardiac-output reserve by
nearly a whole litre a minute. The duration channel is circulatory, driven by fluid
loss, not thermal. Intensity, by contrast, moves both: at a fixed 1.10 h, going from
MET 9.8 to 11.0 raises peak T by 0.35 °C and lowers the reserve by 1.01 L/min.

So the two channels of the distance effect are not two versions of the same thing.
Intensity acts thermally and circulatorily; duration acts almost purely
circulatorily. They happen to come out the same size in the current parameterisation,
which is why they cancel, but they rest on different physiology and can fail
separately.

## Correction to issue 23

README issue 23 and `onderzoek_causaliteit_vervolg_2026-12-18.md` both name the wrong
falsification test. They say the duration channel is the proposition that core
temperature keeps drifting upward over hours at fixed moderate work rather than
reaching a plateau. That is now measured, and the suite says plateau, in agreement
with the literature. The test as stated is answered and it does not discriminate.

The test that does discriminate is about circulation: whether cardiac-output reserve
continues to fall at the rate the suite gives it over hours at constant workload. The
number to put in front of a physiologist is the gain, roughly 0.9 L/min of reserve per
1 percentage point of body-mass loss, over a fluid loss of only 2.3 to 2.6 % in 4.45 h.
Cardiovascular drift at constant workload is itself well established, so the question
is not whether the channel exists but whether its gain is right, and a gain that steep
is the first thing to doubt. [2026-12-20: the figure to put to a physiologist is 0.70,
not 0.9 -- see the addendum below, which measured the open-loop gain. This paragraph
kept the closed-loop number after that addendum corrected it.] If it is too steep, the duration channel is too strong,
the two channels stop cancelling, and a short-race penalty appears -- which is the
direction the event offset of issue 18 points.

That makes the ask of the Radboudumc data a different one than stated this evening:
not core temperature over time at constant work, which the suite already gets right,
but stroke volume, cardiac output or their proxies over time against measured fluid
loss.

## Addendum, the same night: the gain measured is a closed-loop gain

The author pointed out what this misses. A cardiac-output reserve driven to zero
forces the workload down (`CV_CEILING_FORCED`), so the state feeds back onto the
intensity, and the forced reduction fires often: at MET option 3, 43.3 % of runners
receive one over 4.45 h and 24.2 % over 1.10 h, with reductions up to 2.11 MET. The
2 x 2 was therefore not a contrast at fixed intensity. Its arms fixed the TARGET
intensity; the realised intensity was capped, and capped more in the long arm.

Three things follow.

The measured gain of about 0.9 L/min per percentage point is a **closed-loop** gain.
Whether the open-loop gain, which is what a laboratory protocol at imposed constant
workload measures, differs from it cannot be checked through this path, because the
ceiling cannot be switched off here (README issue 25).

**[2026-12-19, measured.]** Issue 25 was repaired and the question answered: it does
not differ. With the ceiling off, the same duration contrast gives a median reserve
falling 0.87 L/min over a fluid loss of 1.24 pp, a gain of 0.70 L/min per pp, against
0.71 with the ceiling on. The duration factor on the rate is x1.96 open-loop against
x1.92 closed-loop. The reason is visible in the percentiles: the ceiling does not
touch the median runner at all (peak T 39.57 against 39.59 at 1.10 h, reserve 1.17
either way) and acts only in the tail, lifting the 5th percentile of reserve from
-0.59 to -0.02. So the inference drawn in this addendum when it was written -- that
the feedback damps the gain and the real one is larger -- is wrong. The gain is the
same; what the feedback changes is the depth of the worst excursions, and through them
the level of the rate: the ceiling removes 17.9 % of cases at 1.10 h and 19.6 % at
4.45 h, roughly uniformly across durations rather than preferentially at the long end.

That is the better news for the Radboudumc ask. Because the gain is the same open- and
closed-loop, the suite's 0.70 L/min per percentage point is directly comparable with a
laboratory protocol at constant workload, with no need to disable anything first.

The feedback also explains the cancellation rather than leaving it a coincidence. The
core plateaus *because* the workload is pulled down as the reserve falls, so the
thermal and circulatory channels are not independent, and their coming out the same
size is partly a property of the loop rather than of two separately calibrated
mechanisms.

Structurally it breaks the graph drawn earlier. An edge runs from the state back onto
intensity, so the diagram is cyclic and `do(I = i)` is not implementable: one can set
a target, not a realised intensity. What the earlier document called a controlled
direct effect of intensity is really `do(I_target = i)`. The acyclic reading is the
time-unrolled one, which is exactly what the simulation loop is -- each timestep a
node, intensity at each step a function of the previous state. In that reading
intensity is not a treatment at all but a **policy**, and what differs between a short
and a long race is how long that policy runs. That is the right frame for what comes
next, and it is not the frame the two causal documents used.

## Sources

The plateau result is textbook physiology: Nielsen, *Die Regulation der
Körpertemperatur bei Muskelarbeit* (Skandinavisches Archiv für Physiologie, 1938),
and Saltin & Hermansen, *Esophageal, rectal, and muscle temperature during exercise*
(Journal of Applied Physiology, 1966). Both predate this suite's citation list and
are cited here from their standing in the field rather than from a copy read for this
note. The trajectories are in `plateau_10_2026-12-18.pkl` and
`plateau_26_2026-12-18.pkl`.
