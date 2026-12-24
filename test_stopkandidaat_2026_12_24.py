"""Cardiovascular state and stop candidacy: bands, and alarm is not prediction.

[2026-12-24] The author's three categories. A stop candidate is a runner whose
computed cardiovascular reserve is exhausted -- a physiological alarm, NOT a
prediction that he stops. Locks the band edges to the suite's existing
constants, so no new tunable can creep in, and locks the separation of the
three categories.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm

ok = 0
fail = []


def check(naam, voorwaarde):
    global ok
    if voorwaarde:
        ok += 1
        print(f"  [OK ] {naam}")
    else:
        fail.append(naam)
        print(f"  [FAIL] {naam}")


print(__doc__)
L = hm.cv_toestand_label

# 1. the three bands, at and around their edges
check("well above the pacing threshold is 'reserve'", L(5.0) == 'reserve')
check("just above the pacing threshold is 'reserve'",
      L(hm.CO_RESERVE_PACING_THRESHOLD + 1e-9) == 'reserve')
check("exactly at the pacing threshold is already 'afnemend'",
      L(hm.CO_RESERVE_PACING_THRESHOLD) == 'afnemend')
check("between the thresholds is 'afnemend'", L(1.0) == 'afnemend')
check("just above the suite's zero is 'afnemend'",
      L(hm.CO_RESERVE_CEILING_TOL + 1e-9) == 'afnemend')
check("exactly at the suite's zero is 'uitgeput'",
      L(hm.CO_RESERVE_CEILING_TOL) == 'uitgeput')
check("below zero is 'uitgeput'", L(-1.5) == 'uitgeput')
check("a non-finite reserve is 'onbekend', never 'uitgeput'",
      L(float('nan')) == 'onbekend' and L(float('inf')) == 'onbekend')

# 2. NO NEW CONSTANTS: the edges must stay the suite's own
check("upper edge is CO_RESERVE_PACING_THRESHOLD (2.0 L/min)",
      hm.CO_RESERVE_PACING_THRESHOLD == 2.0)
check("lower edge is CO_RESERVE_CEILING_TOL (0.05 L/min)",
      hm.CO_RESERVE_CEILING_TOL == 0.05)
check("the clinical threshold is T_AUC_KLINISCH (40.5 degC)",
      hm.T_AUC_KLINISCH == 40.5)

# 3. the bands are ordered and exhaustive over the real line
labels = [L(x) for x in (-10.0, 0.0, 0.05, 0.5, 2.0, 2.5, 100.0)]
check("every finite reserve gets one of the three labels",
      set(labels) <= {'reserve', 'afnemend', 'uitgeput'})
check("the label is monotone in the reserve",
      labels == ['uitgeput', 'uitgeput', 'uitgeput', 'afnemend',
                 'afnemend', 'reserve', 'reserve'])

# 4. ALARM IS NOT PREDICTION. Candidacy must not be wired to any stop: the
#    dropout model is separate and off by default (README issue 34).
check("the separately modelled dropout stays off by default",
      hm.UITVAL_OMGEVING is False)
check("candidacy is defined on the reserve alone, not on the conjunction",
      L(0.0) == 'uitgeput')   # no core temperature enters the label at all

print()
if fail:
    print(f"{len(fail)} CHECK(S) FAILED: " + "; ".join(fail))
    sys.exit(1)
print(f"ALL {ok} CHECKS PASSED")
