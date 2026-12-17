# Repair plan for the clothing value and the clothing colour

17 December 2026, evening. Nothing has been changed. This supersedes the verdict
of 17:00 and the check of 17:15 in `voorstel_kleding_2026-12-17.md` section 5.

## 1. The clothing value is not wrong. The observed slope picks it out

Issue 20 recorded that nothing justifies `clo = 0.2`. It can now be justified,
because the WBGT slope constrains it and the slope does not depend on the
intercept.

Eight Falmouth editions, n = 500, seed 42, 09:00 start, at three clothing values,
against the observed per-edition heat illness from Stearns et al. 2024:

| | Slope, factor per degC WBGT | r2 |
| --- | --- | --- |
| **Observed** | **1.26** | 0.870 |
| Model, clo 0.10 | 1.12 | 0.749 |
| Model, clo 0.20 | **1.27** | 0.834 |
| Model, clo 0.30 | 1.31 | 0.825 |

`clo = 0.2` reproduces the observed slope to two decimals. The value that was
assumed turns out to be the value the data implies, and the repair for issue 20
is to record the derivation, not to change the number.

Per edition, for the record:

| Year | WBGT | clo 0.10 | clo 0.20 | clo 0.30 | Observed EHI |
| --- | --- | --- | --- | --- | --- |
| 2012 | 25.5 | 0.185 | 0.393 | 1.212 | 3.30 |
| 2013 | 23.3 | 0.227 | 0.408 | 1.271 | 3.52 |
| 2014 | 22.0 | 0.210 | 0.411 | 1.281 | 3.26 |
| 2015 | 29.0 | 0.463 | 1.767 | 5.998 | 9.45 |
| 2016 | 23.7 | 0.233 | 0.496 | 1.609 | 5.01 |
| 2017 | 25.6 | 0.283 | 0.782 | 2.684 | 6.06 |
| 2018 | 21.5 | 0.172 | 0.243 | 0.602 | 1.71 |
| 2019 | 27.0 | 0.357 | 1.266 | 4.296 | 6.33 |

## 2. But this makes the parameters jointly fitted, not determined

W_T2 = 0.1 was derived on 16 December by making the modelled slope match the
observed one. The clothing value is now justified the same way, against the same
curve. Two parameters fitted to one observable are not independently determined:
a lower clo with a higher W_T2 would fit the same slope. At clo 0.10 the slope is
1.12, too flat, and a larger W_T2 would steepen it back toward 1.26.

So (clothing, W_T2) is a **ridge in parameter space, not a point**. Adding
clothing absorptivity makes it a three-parameter ridge, since the radiant load is
larger on the warm sunny editions and therefore also acts on the slope.

This has to be written into the repair rather than hidden by it. The repair
cannot proceed one parameter at a time, and after it the set remains
under-determined by one observable.

## 3. What is still demonstrably wrong: the implicit absorptivity

`jos3_model.tr` receives the MRT computed for a 0.15 m black globe of
absorptivity 0.95. Every simulated runner is therefore dressed in the most
absorptive clothing there is. Measured at Falmouth 2015 (n = 500, clo 0.2), with
the body-level scaling applied in the Data Engine:

| Absorptivity | MRT, race hours | EHS /1000 |
| --- | --- | --- |
| 0.95, as now | 70.4 | 1.767 |
| 0.90, black | 68.1 | 1.643 |
| 0.70, mid | 58.8 | 1.231 |
| 0.35, white | 42.6 | 0.768 |

A neutral 0.70 lowers the endpoint by a factor of 1.4 against the current
implicit value. That is a level shift, so it cannot be made without refitting.

## 4. The repair, in order

Each step changes what the next one is fitted to, so the order is not optional.

**Step 1. Add the constant and the body-level radiant temperature.**
`KLEDING_ABSORPTIE`, with option values of about 0.35 white, 0.60 light, 0.70
unknown, 0.75 mid, 0.90 black, default 0.70. Keep `MRT` exactly as it is, since
it is defined for a black globe and WBGT depends on it, and derive at each of the
three places where `tr` is assigned:

```
MRT_lichaam = T_air + max(0, MRT - T_air) * (KLEDING_ABSORPTIE / 0.95)
```

applied only where shortwave radiation is above zero, so night-time longwave
cooling is untouched.

**Step 2. Refit the slope-determining set.** With absorptivity at 0.70, scan clo
and W_T2 together against the observed slope of 1.26 per degC over the eight
editions. Record that the solution is a ridge, state which point was chosen and
on what grounds, and keep the whole ridge in the document so a later reader sees
what was not determined.

**Step 3. Refit the three intercepts** at the chosen point, with the reference
blocks using the same absorptivity and clothing. Note that the `boston` reference
block must be reconsidered anyway for issue 18.

**Step 4. Re-run and verify.** The eight Falmouth editions for the slope and the
level, and Boston with the clothing per edition of
`onderzoek_helling_2026-12-16.md` section 9. If the slope or the two-event
agreement moves outside what was found there, the chosen ridge point is wrong.

**Step 5, independent of the above. The default and the warning.** Make the
clothing default depend on the event temperature and warn when the chosen value
is far from it. This touches no calibration, because the calibration runs set
clothing explicitly. It is the one part that can be done on its own, today, and
it is what would have prevented the Boston 2018 artefact.

## 5. What would break the ridge

A second observable that constrains clothing alone, independently of the slope.
The cheapest is a count of what runners actually wore: the start of a mass event
is photographed from every angle, and a few hundred classifications into light,
mid and dark, with sleeve length, would fix both the clothing value and the
absorptivity distribution directly. That is a field exercise, not a modelling
one, and it is the only item on this page that does not need a new parameter.

Failing that, the Radboudumc data of January constrains W_T2 from the
physiological side, which would leave clothing as the only free parameter on the
slope.

## 6. Order of work if only part is done

1. Step 5 alone is safe and useful on its own.
2. Steps 1 to 4 are one piece of work; doing step 1 without steps 2 and 3 leaves
   the suite with a level that is wrong by a known factor of 1.4.
3. Section 5's field count before steps 2 and 3 would turn the refit from a ridge
   into a point, and is worth waiting for if an event is coming.
