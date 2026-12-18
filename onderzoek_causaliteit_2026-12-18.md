# The distance question in Pearl's framework

**Date:** 2026-12-18 · **Follows:** `onderzoek_afstand_2026-12-18.md`, which found a
published slope of -0.87 and a modelled slope of +0.23 and called them a
contradiction. They are not. This document says what each of them is, and runs the
experiment that the formal treatment points to.

## The causal structure

### 1. The graph

Six variables carry the question. Climate or season (C) decides when and where an
event is held; course length (D) is chosen by the organiser; the thermal environment
on the day (W) follows from the season; distance acts on the outcome through
intensity (I) and exposure duration (X); the EHS or EHE rate (Y) is the outcome; and
publication (S) decides which events we ever see.

```
        C ──────► W
        │         │
        ▼         ▼
        D ──► I ──► Y ──► S
        └───► X ────┘
```

Two of these edges are the whole problem, and neither is physiological.

### 2. Why the observed slope is not the causal effect

**The back door.** There is a back-door path D ← C → W → Y. Organisers in hot
seasons choose short courses, and marathons are scheduled in spring and autumn, so
distance and weather share a cause. The back-door criterion is met by {W}, or by {C}:
conditioning on either blocks the path and the effect is identified. Note what W is
and is not here. There is no arrow W → D, so W is not itself a confounder; it earns
its place in the adjustment set only by lying on the back-door path. The adjustment
is therefore legitimate but, with three of eight published events reporting a mean
WBGT, it has no power. The -0.83 association between distance and WBGT measured in
`onderzoek_afstand_2026-12-18.md` is consistent with this path.

**The collider.** It is also consistent with something that no adjustment repairs. An
event enters the literature partly because it has cases to report: Y → S. Every
published series is conditioned on S = 1, and S is a descendant of the outcome, with
D → Y ← W meeting at Y. Conditioning on a descendant of a collider induces an
association between its causes, which is a second explanation of the same -0.83, and
it distorts the D-Y association itself. There is no adjustment set for this, because
S is not a variable we can choose to leave unconditioned: we see the published events
or we see nothing. Only a sampling frame that includes the unpublished events fixes
it, and no such frame exists.

So the two candidate explanations for the confounding found yesterday are one that
adjustment handles and one that it cannot, and eight events cannot tell them apart.
The honest statement is not "the published slope is confounded by weather" but "the
published slope is not identified."

**The front door is closed too.** The natural move when the back door is blocked is
the front-door criterion through the mediator the literature itself names, intensity.
It fails at the first condition: intensity does not intercept every directed path
from distance to the outcome, because D → X → Y runs beside it. That failure is not a
technicality. It is the substance of the whole disagreement: distance acts through two
channels, and the literature discusses one.

A third path deserves naming even though it is left out of the graph above.
Ascertainment, whether a case is recognised and recorded, depends on the event:
Falmouth has an exceptional cooling tent and measures rectal temperature as routine,
which is why its series exists at all. That is a direct D → Y_observed path that
never touches physiology, and the suite's own EHE target is already documented as a
medical-tent lower bound.

### 3. What the suite is, on the ladder

Yesterday's two numbers sit on different rungs.

The published r = -0.657 is **seeing**: an association in a sample selected on the
outcome. The suite's +0.23 is **doing**. Running four course lengths at one weather
with one population is do(D = d) in the strict sense: W is held fixed by
construction, the field composition is identical across arms, ascertainment is
perfect and uniform, and there is no S at all. Within the model it is an unbiased
estimate of the total effect, with no confounding available to it.

The third rung is answerable too, and was already answered. "What would this field
have suffered had the course been 42.2 km instead of 11.26 km, in that same weather"
is a counterfactual over the same units, and the suite returns 1.589 against the
1.151 they actually got.

This reframes the disagreement. A biased rung-one estimate and an unbiased rung-two
estimate of a different estimand are not two measurements of one quantity, and the
suite is not convicted of error by differing from the literature. What the suite's
answer still depends on entirely is transportability: it describes the model's world,
and carries to the real one only if the structural equations are right. That is
precisely what is in question, so the disagreement remains evidence. It is no longer
proof.

## The experiment the graph points to

### 4. Separating the two channels

Because the front door fails on the second mediator, the informative quantity is the
controlled direct effect of each channel with the other held fixed. Observationally
this cannot be had: a short course forces a high intensity and a short exposure at
once, and no event separates them. In the suite they are separate inputs. Intensity
was set by activity level and duration by the clock, crossed 2 x 2, at the same
weather as before (flat 26 °C, 70 % RH, WBGT 24.2-24.9), N = 2000, seed 42, clo 0.20.
MET 9.8 (9.6 km/h) is the marathon end of the observed intensity range and MET 11.0
(11.2 km/h) the short-race end; 1.10 h and 4.45 h are the median finishing times the
free-pace runs produced at 11.26 km and 42.2 km.

| MET | duration | median peak T | median CO reserve | EHS/1000 | EHE/1000 | at the floor |
|---|---|---|---|---|---|---|
| 9.8 | 1.10 h | 39.20 | 2.19 | 0.425 | 0.786 | 8.15 % |
| 9.8 | 4.45 h | 39.33 | 1.28 | 0.704 | 1.301 | 19.60 % |
| 11.0 | 1.10 h | 39.55 | 1.18 | 0.699 | 1.294 | 18.15 % |
| 11.0 | 4.45 h | 39.66 | 0.31 | 1.367 | 2.525 | 42.40 % |

Controlled direct effect of intensity, duration held fixed: **x1.65** at 1.10 h and
**x1.94** at 4.45 h. Controlled direct effect of duration, intensity held fixed:
**x1.66** at MET 9.8 and **x1.95** at MET 11.0. The interaction is superadditive,
+0.166 on the log scale: each channel is worse in the presence of the other.

### 5. Why the total effect vanishes

The two channels are of almost exactly equal strength and they point in opposite
directions along the distance axis. A short course raises intensity and shortens
exposure; a long one does the reverse. Taking the two cells that correspond to real
events, the short-race combination (high intensity, short exposure) gives 0.699 per
1000 and the marathon combination (low intensity, long exposure) gives 0.704. The
ratio is **0.99**.

That is the mechanism behind yesterday's null, and it is a far more specific claim
than "the suite has no distance effect". The suite does not say intensity is
unimportant: intensity is worth a factor 1.65 to 1.94, which is the whole of what the
literature invokes. It says exposure duration is worth the same factor, so the two
cancel, and what remains of the total effect is the residue left by the pace model.

### 6. What this makes falsifiable

The claim is now sharp enough to break. If the real world does have a strong negative
distance effect, then one of two structural equations in the suite is wrong: either
the intensity channel is too weak, or the duration channel is too strong. Those are
different physiological statements and they fail in different ways.

The duration channel is the proposition that core temperature keeps drifting upward
and cardiac-output reserve keeps falling over hours at a fixed moderate intensity,
rather than reaching a plateau. That is a laboratory question, measurable in a
protocol of a few hours at constant workload, and it is the kind of thing the
Radboudumc data expected in January can speak to directly. The intensity channel is
the gain of the same system with respect to workload, which the same data constrain
from the other side.

Until then, the honest position is the one the graph gives: the published slope is not
identified, the suite's slope is identified only within the model, and the quantity
that decides between them is whether the duration channel is real at the strength the
suite gives it.

## Sources

The causal machinery is standard: the back-door and front-door criteria and the
three-rung ladder are Pearl's, set out in *Causality* (2nd ed., 2009) and in
Pearl and Mackenzie, *The Book of Why* (2018). The epidemiological statement of
selection on a collider descendant of the outcome is
[Hernán 2004](https://doi.org/10.1097/01.ede.0000135174.63482.43) (not read in full).
The event rates and their primary papers are in `onderzoek_afstand_2026-12-18.md`.
