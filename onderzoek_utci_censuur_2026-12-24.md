# UTCI silently undefined in humid heat -- the repair, and what it could not repair

2026-12-24. README issue 30. Scripts: `onderzoek_utci_censuur_2026-12-24.py`,
test `test_utci_geldigheid_2026_12_24.py` (20 checks).

## 1. The fault

UTCI's published applicability includes a water-vapour-pressure limit of 50 hPa.
pythermalcomfort enforces it (`limit_inputs=True` by default) by returning
**NaN**, without raising. Neither pipeline checked it. The Data Engine's own
comment listed temperature, wind and RH as the limits -- vapour pressure was not
among them -- and the `UTCI_valid` column it built flagged **wind alone**, so a
NaN from humidity was labelled valid. `Klimatos_ClimateShift` had no flag at all
and reported `UTCI_max = np.nanmax(...)`.

50 hPa is reached at 33 degC and RH 100 %, or 35 degC and RH 89 %. Those are
precisely the hours a warming-climate warning exists for, and nanmax dropped
them without a trace.

## 2. What the repair does

`thermal_env.utci_geldigheid()` decides validity by reading **the library's own
answer** -- NaN means the library rejected the hour -- rather than a duplicated
formula, so the flag cannot drift from the library's limits if those change.
The per-limit breakdown is for naming the reason, not for deciding validity.
A check confirms the flag matches the library's NaN pattern exactly, and the
vapour pressure computed here matches the quantity the library bounds (50.7 hPa
against its 5.066 kPa at 35 degC / RH 90 %).

- Both pipelines set `UTCI_valid` over every limit.
- The Data Engine adds `UTCI_vapour_pressure_hPa`; both add `UTCI_extrap`.
- Each annual record carries `UTCI_uren_ongeldig`, `UTCI_uren_damp`,
  `UTCI_uren_wind`, `UTCI_max_volledig` and `UTCI_max_extrap`.
- The event-window mean carries `UTCI_event_uren_ongeldig`.
- `utci_censuur_melden()` prints the state before any UTCI figure is read.

## 3. The correction that matters most: wind is not vapour

A first version of this repair reported the two reasons together. Run on the
suite's own 36-year Dutch smoke-test record that gave:

    UTCI CENSORING: 36 of 36 years ... 12707 hours (4.03 %)

which reads as a severely censored record. It is not. **Every one of those hours
is wind, not one is vapour** -- confirmed by the extrapolated maximum coming back
+0.00 degC higher, i.e. no hour was NaN at all. A wind-clipped hour still HAS a
UTCI value, computed with the wind clipped into range: an extrapolation in wind,
the mild long-known case, and no reason to distrust a trend. Only a
vapour-pressure hour is NaN and vanishes from a nanmax.

The two are now counted and reported separately, and only the vapour count
triggers the warning. **So this issue bites a warming or tropical-humid record,
not the present Dutch one.** Had the two stayed merged, the repair would have
replaced a silent understatement with a loud overstatement.

## 4. What could NOT be repaired

Re-run through the shipped pipeline, humid coastal (median RH 85 %), warming
0 to 5 degC:

| warming | UTCI_max | extrap | undefined h | share |
|---|---|---|---|---|
| 0.0 | 51.60 | 56.50 | 12 | 0.5 % |
| 1.0 | 52.20 | 60.60 | 24 | 1.1 % |
| 2.0 | 51.90 | 65.50 | 35 | 1.6 % |
| 3.0 | 51.40 | 71.20 | 51 | 2.3 % |
| 4.0 | 52.30 | 77.80 | 65 | 2.9 % |
| 5.0 | 51.80 | 85.40 | 85 | 3.8 % |

- censored `UTCI_max`: **+0.023 degC per degree**, and it FALLS between steps
- `UTCI_max_extrap`: **+5.766**, reaching UTCI 85.4 degC
- uncensored wet-bulb reference: **+0.978**, steady

Neither is a number to quote. The censored series understates to the point of
flatness; the extrapolated one runs away. Crucially, the extrapolation is
**continuous** with the valid range -- nothing jumps at 50 hPa -- but its
gradient was already steepening INSIDE the range and keeps rising:

| T (RH 85 %) | pa hPa | UTCI | dUTCI/dT | status |
|---|---|---|---|---|
| 28.0 | 32.1 | 28.10 | +1.60 | valid |
| 31.0 | 38.2 | 33.50 | +1.90 | valid |
| 34.0 | 45.3 | 40.30 | +2.50 | valid |
| 35.0 | 47.8 | 43.10 | +2.80 | valid |
| 37.0 | 53.4 | 50.00 | +3.70 | 3 hPa over |
| 40.0 | 62.8 | 64.40 | +5.40 | 13 hPa over |
| 43.0 | 73.5 | 82.80 | +6.30 | 24 hPa over |

So `UTCI_extrap` is a label, never a value to quote. **UTCI cannot carry a
warming trend in a humid climate at all.** Klimatos now says so and names
`WBGT_max` and `WBT_max`, which are defined at every vapour pressure, instead.

## 5. Where this leaves the warm side

Point 1 of `onderzoek_warme_kant_2026-12-24.md` is closed as far as it can be:
the censoring is counted, labelled and printed, and the trend is no longer
silently falsified. The remaining three stand unchanged:

2. HESTIA leaves its validated band at about 28 degC air
3. No dropout, no withdrawal, no collapse
4. PYROX's group differentiation collapses at extreme load
