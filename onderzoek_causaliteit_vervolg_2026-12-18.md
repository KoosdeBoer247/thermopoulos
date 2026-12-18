# What the causal reading changes about the calibration itself

**Date:** 2026-12-18, evening · **Follows:** `onderzoek_causaliteit_2026-12-18.md`,
which applied the back-door and front-door criteria to the distance question. This
document turns the same machinery on the suite's own calibration, where it says
something more useful than it did about the literature.

## The calibration

### 1. The event offset is a missing edge, not a residual

One intercept is fitted to a participant-weighted pooled rate over 13 editions of
two events, and it leaves Falmouth 28 % low and Boston 22 % high. That has been
recorded as a residual, as though more or better fitting would absorb it. The graph
says it cannot. Between the two events, four things differ: the thermal environment,
the field that enters, the ascertainment of a case, and the course length. The first
is modelled. The other three enter the outcome through paths the suite does not
represent, and a single intercept is a level parameter being asked to carry a path.
A level cannot do that, which is exactly why the error splits in sign: too low at one
event, too high at the other, in the order the unmodelled paths predict.

This yields a prohibition worth writing down, because it is the obvious next move and
it would be a mistake. **Do not give the endpoints a per-event intercept.** It would
make every number agree and would delete the only evidence the suite has that an edge
is missing. The discipline is to find the edge, not to adjust the level.

### 2. The level is fitted to a marginal, the slope is tested on a conditional

These are two different estimands and the suite currently takes one of each. The
intercept comes from a rate pooled across events, which is a marginal over a mixture
of distances, fields and protocols. The slope is tested within Falmouth across its
eight editions, which is a conditional on weather with everything else held still by
the event itself. Mixing them is what lets the offset hide: a marginal fit can be
driven to the right average while every conditional inside it is wrong, and nothing
in the fit reports that. Fitting the level from the same per-edition conditional the
slope is tested on would make the residual mean something.

### 3. There is a clean identification available and the suite has not used it

The nineteen 10-km races of [Breslow 2019](https://doi.org/10.1249/MSS.0000000000002068)
are one organisation, one medical protocol and one distance, with the weather varying
across them. Distance is held fixed, ascertainment is held fixed, and nothing
schedules those races by climate in a way that reaches the outcome: within that
subset the weather edge is identified without a back door and without
between-event ascertainment variation. It is the cleanest design in the whole
literature for the one quantity the suite most depends on, and it is an independent
replication target for what was validated on Falmouth's eight editions.

It also says something the suite should confront rather than welcome. In that set the
weather relationship is weak and not significant: r² = 0.13 (p = 0.13) for exertional
heat stroke against WBGT and r² = 0.07 for heat illness of any degree, where
Falmouth's eight editions give r = 0.90. The suite's slope was validated against the
one event where the weather signal is strongest.

On inspection this is not a contradiction but a second test, and the suite passes it
in the right direction. The risk function is strongly non-linear, with its thresholds
at a core of 39.5 and 40.5 °C: in a cool range almost nobody approaches either, so the
predicted response to WBGT should be nearly flat, and a weak observed slope in a
cool-weather 10-km set is what the suite predicts. Falmouth spans WBGT 21.5 to 29.0,
which is the steep part of the same curve. Confirming that quantitatively, by running
the suite at the 19 races' own conditions and comparing the predicted r² against
0.13, is a test that needs no new data and has not been done.

### 4. Transportability has an answer that can be written down

Whether the suite's numbers carry from its calibration events to a user's event
depends on which mechanisms differ between them. Four do: field composition,
ascertainment, clothing, and the distance channel. The first three the user sets or
can state. The fourth is the one the suite gets wrong, and it is unmeasured.

That gives the honest scope, and it is narrower than the suite has claimed. The
numbers transport best to events between roughly 11 and 21 km: that is where Riegel's
pace scaling is confirmed, where the distance channel barely moves, and where both
calibration events' conditions sit closest. They transport worst to the marathon,
where the pace scaling was wrong until today and the two cancelling channels are
furthest apart. The warning now in the event report says this to the reader in plain
words.

## What to do with it

### 5. Four steps, three of which need no new data

The causal reading turns one vague problem, "the events disagree", into four separate
questions, each with its own test.

**Ascertainment is estimable from published data.** The recorded rate is the true rate
times a recording fraction, and that fraction differs by protocol in ways the papers
describe: Falmouth measures rectal temperature as routine and immerses on site, which
is why its series exists; the Dam tot Damloop figures are medical-tent encounters, and
the suite's own EHE target is already documented as a lower bound on that account. The
ratio between protocols is a multiplier that can be bounded from the papers rather
than left inside the intercept.

**The weather edge can be replicated on the Breslow set.** Section 3. No new data, and
it tests the flat half of the risk curve, which Falmouth cannot.

**The distance channel is a laboratory question.** [Corrected the same evening, see
`onderzoek_plateau_2026-12-18.md`: the core does plateau, as the literature requires,
so the duration channel is circulatory rather than thermal.] What decides whether that
channel deserves its strength is whether cardiac-output reserve keeps falling at the
suite's gain of about 0.9 L/min per percentage point of body-mass loss. The Radboudumc
data expected in January speak to it directly, but the ask is stroke volume or cardiac
output over time against measured fluid loss, not core temperature.

**The field composition is partly knowable.** A qualifying marathon field and an open
7-mile field differ in a way the population generator can represent, and Breslow 2021
reports that EHS cases at Boston are concentrated among young fast runners, which is a
statement about that very path.

### 6. Why this reading is worth the trouble

The ordinary approach asked whether the published slope and the modelled slope agree,
got a contradiction, and had nowhere to go: both numbers looked like measurements of
one thing and one of them had to be wrong. The causal reading says they are estimates
of different quantities, one of them not identified at all, and then names which
edges are missing and which of them are testable with what is already in hand. It
converted a disagreement into a work list. That is the whole of its value here, and it
is enough.

## Sources

Pearl's criteria and the three-rung ladder as in the previous document. The event
figures and their primary papers are in `onderzoek_afstand_2026-12-18.md`; the
controlled direct effects are in `onderzoek_causaliteit_2026-12-18.md`.
