"""Risk profile: physiology only, and the rule is judged out of sample.

[2026-12-26] The claim this locks is the strong one: the profile does not move
when the calibration does, because no fitted constant enters it. And the rule it
reports is found on one half of the field and scored on the other, so the figure
a responder reads is not the search looking at itself.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import risicoprofiel as rp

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


class _P:
    def __init__(self, age=40, weight=70.0, height=1.80, pace=6.0, vo2max=45.0,
                 gender='male', nsaid=False, fat=18.0, sweat=0.7, pct=0.8):
        self.age, self.weight, self.height = age, weight, height
        self.pace_min_per_km, self.vo2max, self.gender = pace, vo2max, gender
        self.nsaid_gebruik, self.body_fat_pct = nsaid, fat
        self.sweat_factor, self.pct_vo2max = sweat, pct


print(__doc__)

# 1. the characteristics a responder can use are separated from those they cannot
check("the observable set is age, sex, BMI, pace and painkillers",
      set(rp.WAARNEEMBAAR) == {'leeftijd', 'geslacht', 'BMI', 'tempo_min_per_km', 'nsaid'})
check("VO2max and body fat are background, not observable",
      'vo2max' in rp.ACHTERGROND and 'vo2max' not in rp.WAARNEEMBAAR)

# 2. BMI is derived correctly from height and weight
k = rp.kenmerken([_P(weight=81.0, height=1.80)])
check("BMI comes out of weight and height", abs(k[0]['BMI'] - 25.0) < 1e-9)

# 3. the loaded group is read from the PHYSIOLOGY, with no fitted constant
res = [
    [{'t_rect': 38.0, 'cv_stopkandidaat': False}, {'t_rect': 39.0, 'cv_stopkandidaat_ooit': False}],
    [{'t_rect': 40.9, 'cv_stopkandidaat': True}, {'t_rect': 41.2, 'cv_stopkandidaat_ooit': True}],
    [{'t_rect': 40.7, 'cv_stopkandidaat': False}, {'t_rect': 40.7, 'cv_stopkandidaat_ooit': False}],
]
lab_k, T = rp.belast(res, 'stopkandidaat')
lab_t, _ = rp.belast(res, 'kern')
lab_b, _ = rp.belast(res, 'beide')
check("the stop-candidate marker reads the cardiovascular flag alone",
      list(lab_k) == [False, True, False])
check("the core marker reads the peak temperature", list(lab_t) == [False, True, True])
check("'beide' is the union", list(lab_b) == [False, True, True])
check("the peak includes the post-finish value", abs(T[1] - 41.2) < 1e-9)

# 4. THE RULE IS JUDGED OUT OF SAMPLE. On data where pace alone decides, the
#    rule must find pace and score well on runners it never saw.
rng = np.random.default_rng(3)
ken = rp.kenmerken([_P(age=int(rng.integers(20, 70)), pace=float(rng.normal(6.0, 1.0)))
                    for _ in range(400)])
lab = np.array([x['tempo_min_per_km'] < 5.5 for x in ken])
r = rp.zoek_regel(ken, lab)
check("the rule is reported as evaluated on a held-out half", r.get('uitgehouden') is True)
check("it finds pace when pace is what decides",
      any(a == 'tempo_min_per_km' for a, _, _ in r['regel']))
check("it scores well on runners it never saw", r['raak'] > 0.9 and r['gevangen'] > 0.9)
check("the held-out half is about half the field", 180 <= r['n_toets'] <= 220)
check("the base rate is reported beside the hit rate", 0.0 < r['basis'] < 1.0)

# 5. on noise it must NOT claim a useful rule
ken2 = rp.kenmerken([_P(age=int(rng.integers(20, 70)), pace=float(rng.normal(6.0, 1.0)))
                     for _ in range(400)])
lab2 = rng.random(400) < 0.2
r2 = rp.zoek_regel(ken2, lab2)
check("on pure noise the held-out hit rate stays near the base rate",
      r2 is None or abs(r2['raak'] - r2['basis']) < 0.15)

# 6. the report refuses to separate when there is nothing to separate
tekst, cijfers = rp.rapport([_P(), _P()], [res[0], res[0]], 'leeg')
check("a field with no loaded runners says so, rather than inventing a profile",
      'Geen scheiding' in tekst and cijfers is None)

print()
if fail:
    print(f"{len(fail)} CHECK(S) FAILED: " + "; ".join(fail))
    sys.exit(1)
print(f"ALL {ok} CHECKS PASSED")
