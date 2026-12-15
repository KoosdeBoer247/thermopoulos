# Outcome: PYROX on the Seattle heat dome, 26-28 June 2021

Run 2026-12-15, after `voorspelling_falmouth_seattle_2026-12-15.md` was written
and committed. That file is not edited.

Falmouth could not be run on the same day: the weather archive (Open-Meteo)
had reached its daily request limit.

## Set-up

Daily maxima from Wettstein 2024 (doi:10.1002/emp2.13098): 102, 104 and 108 F
= 38.9, 40.0 and 42.2 C. The paper gives no humidity, wind or night minima, so
those are assumptions: RH 30%, wind 3.0 m/s, night minima 18/20/22 C. The
resulting daily loads are 1.63, 1.74 and 1.96. Humidity below 40% turns out not
to change the load at all (see Findings), so the RH assumption does not matter
here. The 1-25 June median of about 22 C gives a pre-heatwave load of 0.00.
All 19 population groups were run.

## P4 - shape, peak on day 3: CONFIRMED on the level, with a caveat

Cumulative strain is highest on day 3 in every one of the 19 groups, and the
danger threshold is crossed on day 2 or 3 in the seven groups that cross it at
all. The observed burden also peaked on day 3 (ED occupancy, crowding index and
length of stay were all worst that day), and those are level measures, so this
is the right comparison.

The caveat is that the largest daily *increment* lands on day 3 only for the
robust groups. For the frail ones it is day 2, and for dementia, severe mental
illness, very elderly and medication-impaired it is day 1: they are already
near critical strain after the first day and cannot get much worse. The model
therefore cannot represent escalation in exactly the groups that fill an
emergency department. Saturation is a real limitation, not a tuning issue.

## P5 - thresholds too lenient for a short event: WRONG

Predicted that PYROX might stay below its danger band because Seattle lasted
three days and Paris 2003 about ten. It does not. Seven groups reach danger and
five reach emergency, on days 2 and 3. The bands are not too lenient for a
short, violent event.

## P6 - acclimatisation: CONFIRMED, and sharper than written

Seattle's pre-heatwave load comes out at exactly 0.00, because the load is
max(0, (apparent_T - 22) * 0.10) and the June median was about 22 C. For this
event that is correct: the population really was unacclimatised. But it also
means the scale has no room below zero. A city whose normal summer runs at
15 C would get the same 0.00 as one at 22 C, so the model cannot distinguish a
mild prior climate from a cold one. Structural, and worth deciding on.

## Findings that were not predicted

**Working-age groups never leave the safe zone.** Adults 18-45 peak at 0.22 of
a critical strain of 2.00, and middle-aged 45-65 at 0.93 against a caution
threshold of 1.04. The Seattle emergency departments saw a median patient age
of 49. That median is for all visits rather than heat-illness visits, and the
paper's risk factors were older age, female sex and diabetes, so this is weak
evidence; but it does suggest the model may concentrate risk too strongly in
the frail groups.

**Humidity below 40% does nothing.** The apparent-temperature function leaves
the load unchanged across RH 10-40% and only starts adding above roughly 40%
(at 40 C: 1.74 at RH 10-40, 1.84 at 60, 1.94 at 80). Harmless for a dry heat
dome; it matters for humid events.

## What this does and does not establish

PYROX produces an index, not emergency-department visits, so this compares the
shape of a trajectory with the shape of an observed burden. It is not a
quantitative validation. It does show that the dual-loop structure puts the
worst day where the observation puts it, on an event independent of Paris 2003.
