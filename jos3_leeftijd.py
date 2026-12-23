"""
jos3_leeftijd.py -- gradual age decrement for JOS-3 (variant C, 2026-10-16)

WHY
---
JOS-3 (Takahashi et al. 2020, Energy & Buildings, in pythermalcomfort)
applies the age effect on heat loss as STEPS:
  * sweat signal per segment x 0.40-0.75        from exactly age 60
  * skin vasodilation signal x 0.31-0.91        from exactly age 60
  * basal blood flow (cardiac index) x 1.00 / 0.85 / 0.75 / 0.70
    for ages <50 / 50-59 / 60-69 / >=70
Measured with this suite (pythermalcomfort 4.6.2; one runner 1.78 m / 72 kg,
3 h at 11 MET, 12 degC): T_rect 39.42 degC at 59 y -> 40.41 degC at 60 y,
i.e. +1.0 degC for one birthday, plus +0.3 degC between 45 and 50 y.
In the Amsterdam 2026-10-18 run 7 of the 12 participants aged 60+ fell in
the hottest 2.5% although their finish times were mid-field.

The physiology is gradual (Radboudumc, pers. comm. 2026-10-16):
  * Larose et al. 2013, PLoS ONE 8(12):e83148 -- heat-loss decrements
    during exercise from age 40-44 onward.
  * Bongers et al. 2014, Age 36(6) -- further decline 80 vs 60 y
    (exercise-induced core temperature rise 1.2 vs 0.7 degC, 30-km march).

WHAT THIS DOES (variant C, chosen by the author 2026-10-16)
--------------------------------------------------------------
  * sweat and vasodilation decrement:  sd(age) = 1 - w(age) * (1 - sd_JOS3)
    with w = 0 at <= 40 y, rising linearly to 1 at >= 75 y.
    The MAGNITUDE stays JOS-3's own (no new calibration); only the onset and
    shape change. The end age 75 is an own choice between the two age groups of Bongers et al. (2014).
  * cardiac index: linear interpolation through the JOS-3 group values at the
    group mid-points (45 y: 1.00, 55: 0.85, 65: 0.75, 75: 0.70).
  * vasoconstriction, shivering, non-shivering thermogenesis: unchanged.

[2026-10-23] UPDATE: for trained runners the decrement turned out too LARGE,
not too small (ThermoClinic Emmen 17-10: model 1.0 degC too hot at the peak
for 9 runners aged 49-67). It is now scaled by fitness and heat
acclimatisation -- see FITNESS AND HEAT CURVE below and TECHNICAL_REFERENCE
4.1.3. The note that follows applies to untrained, unacclimatised people.

KNOWN LIMITATION (documented, not fixed): the age effect is probably still
too SMALL -- JOS-3 never lowers heat loss beyond its single >=60 factor, so it
reproduces neither the 35-42% extra heat storage at 40-55 y (Larose) nor the
clearly larger rise in 80- vs 60-year-olds (Bongers et al. 2014). A variant that continues
the decline past 75 needs own measurement data first.

HOW
---
pythermalcomfort's files on disk are not modified, but at activation three of
its functions are REPLACED IN MEMORY for the running Python process: the
JOS-3 functions `thermoregulation.evaporation` and
`thermoregulation.skin_blood_flow` are rebuilt from their own source with the
age branch replaced, and `construction.bfb_rate` is wrapped. This is only
verified for pythermalcomfort REQUIRED_PTC_VERSION (4.6.2). With any other
version the import stops with an ImportError, because a silently unpatched or
differently patched JOS-3 would change every result; set the environment
variable HESTIA_ALLOW_OTHER_PYTHERMALCOMFORT=1 to try anyway (the source
anchors are still checked and a failed patch then also stops with an error).
Set ENABLED = False (or call disable()) to get JOS-3's original behaviour.
"""
import inspect
import os
import textwrap
import warnings
from importlib.metadata import version as _pkg_version

import numpy as np
from pythermalcomfort.jos3_functions import construction as _cons
from pythermalcomfort.jos3_functions import thermoregulation as _threg

ENABLED = True
REQUIRED_PTC_VERSION = "4.6.2"
_PTC_VERSION = _pkg_version("pythermalcomfort")
_ALLOW_OTHER = bool(os.environ.get("HESTIA_ALLOW_OTHER_PYTHERMALCOMFORT"))
if _PTC_VERSION != REQUIRED_PTC_VERSION and not _ALLOW_OTHER:
    raise ImportError(
        f"HESTIA needs pythermalcomfort=={REQUIRED_PTC_VERSION} (found {_PTC_VERSION}). "
        f"Install it with: pip install pythermalcomfort=={REQUIRED_PTC_VERSION} -- "
        "or set HESTIA_ALLOW_OTHER_PYTHERMALCOMFORT=1 to try another version at your own risk.")
AGE_START = 40.0   # no decrement at or below this age
AGE_FULL = 75.0    # full JOS-3 decrement at or above this age
CI_AGE_POINTS = (45.0, 55.0, 65.0, 75.0)
CI_FACTORS = (1.00, 0.85, 0.75, 0.70)   # JOS-3's own group values (construction.bfb_rate)

# -----------------------------------------------------------------------------
# [2026-10-23] FITNESS AND HEAT CURVE (author's decision, ThermoClinic Emmen
# 17-10; second core analysis 23-10).
# The age decrement is now multiplied by a per-person factor
#     person = g_fit(VO2max / VO2max_norm(age, sex)) x g_heat(acclimatisation)
#   g_fit   1 at a ratio <= FIT_FULL_DECREMENT, 0 at >= FIT_NO_DECREMENT,
#           linear between (model choice 0.80 / 1.00).
#   g_heat  1 - HEAT_ACCLIM_REDUCTION x acclimatisation (0..1), model choice 0.5.
# VO2max_norm is the suite's own runner mean (generate_base_population step 3,
# individual_engine._default_vo2max): 52 (men) / 44 (women) - 0.5 x (age - 35).
# Why: with the full decrement the model ran 1.0 degC too hot for 9 trained
# runners aged 49-67; the fit improved monotonically down to no decrement.
# Kenney (GSSI SSE 44): in fit older athletes heat storage does not depend on
# age once VO2max is accounted for; Roberts et al. 1977 (J Appl Physiol
# 43:133): training and acclimation shift the sweating and vasodilation
# thresholds down. Untrained, unacclimatised older people keep JOS-3's own
# decrement. The skin-blood-flow, sweat and cardiac-index decrements are all
# scaled with the same person factor.
# The factor is module state: set_person() is called right before a person's
# JOS-3 model is built and stays valid until the next person (one simulation
# at a time per process). reset_person() restores factor 1 (JOS-3 as before).
# -----------------------------------------------------------------------------
# [2026-10-27] COLD-SKIN LIMIT (author's decision: available as a setting,
# OFF by default until a clinic with a reference measurement decides).
# In JOS-3 (Stolwijk) a skin colder than its set point suppresses skin blood
# flow (factor 2**(err_sk/6) plus the cold signal in vasoconstriction) and
# sweating (2**(err_sk/10) and the cold signal in the sweat drive). During
# running in cool weather the model skin ends up ~9 K below set point and the
# core runs too hot (no "prescriptive zone"); JOS-3 itself was validated only
# at rest (Takahashi et al. 2020). In Emmen 17-10 the model chest skin was
# 2.9 degC colder than the CORE skin reading; with a limit of 2 K it was
# 0.5 degC colder. COLD_SKIN_LIMIT_K = x limits err_sk to >= -x K in the
# skin-blood-flow and sweating functions only (shivering etc. untouched).
# None = JOS-3 unchanged (bit-identical). Diagnostic value 2.0 K, not fitted.
# Override per process with the environment variable HESTIA_COLD_SKIN_LIMIT_K
# (needed for worker processes, which import this module afresh).
COLD_SKIN_LIMIT_K = None
_COLD = {"limit": (float(os.environ["HESTIA_COLD_SKIN_LIMIT_K"])
                   if os.environ.get("HESTIA_COLD_SKIN_LIMIT_K", "").strip() not in ("", "none", "None")
                   else COLD_SKIN_LIMIT_K)}


def set_cold_skin_limit(limit_k=None) -> None:
    """Set the cold-skin limit for this process (None = off)."""
    _COLD["limit"] = None if limit_k is None else float(limit_k)


def cold_skin_limit():
    return _COLD["limit"]


def _cold_wrap(fn):
    """Wrap a JOS-3 thermoregulation function (err_cr, err_sk, ...) so that
    err_sk is limited to >= -limit when a limit is set. JOS-3 calls these
    functions with keywords; positional calls are handled too."""
    def wrapped(*args, **kwargs):
        lim = _COLD["limit"]
        if lim is not None:
            if "err_sk" in kwargs:
                kwargs["err_sk"] = np.maximum(np.asarray(kwargs["err_sk"], dtype=float), -lim)
            elif len(args) >= 2:
                args = list(args)
                args[1] = np.maximum(np.asarray(args[1], dtype=float), -lim)
        return fn(*args, **kwargs)
    wrapped.__name__ = getattr(fn, "__name__", "wrapped")
    wrapped.__wrapped__ = fn
    return wrapped


# -----------------------------------------------------------------------------
# [2026-12-22] FLOOR UNDER THE LOCAL SKIN GATE ON SKIN BLOOD FLOW.
#
# JOS-3 computes bf_skin = bfb * (1 + a*sig_dilat)/(1 + b*sig_stric) * 2**(err_sk/6).
# The core drive sits INSIDE the fraction (sig_dilat = 100.5*err_cr[0] + ...), while
# the last factor is a purely local skin-temperature gate that multiplies the result
# and has no lower bound. So however hyperthermic the core becomes, cold skin can
# still divide the skin blood flow down without limit.
#
# Measured consequence (onderzoek_warmtebalans_kleding_2026-12-22.md): at 10.5 degC
# air, clo 0.15 and 9 m/s, the suite gives a skin blood flow of 18.1 L/h = 0.30 L/min
# with the core at 39.2 degC -- 4.5 % of its own cardiac output. The published range
# is about 250 to 300 mL/min at rest in thermoneutral conditions, as low as 100 in
# cold, and 6 to 8 L/min in hyperthermia, up to 60 % of cardiac output (Charkoudian
# 2003, doi 10.4065/78.5.603). The suite puts a hyperthermic runner at the skin blood
# flow of someone resting in comfort. That is what produces the clothing paradox:
# thinner clothing buys 9.9 W of dry loss and costs 28.1 W of evaporation.
#
# THE ESTIMATE, and the reasoning behind its one number. Local cooling genuinely
# reduces vessel responsiveness, so the gate is not wrong in itself; what is wrong is
# that a large CENTRAL drive cannot override it. The floor therefore rises with the
# core error and reaches 1 -- no local suppression at all -- when the core is
# BF_GATE_FLOOR_ERR_CR above its set point. At 1.0 K the reasoning is that a person a
# full degree above set point is unambiguously heat-stressed, and in that state the
# reflex vasodilator system carries 80 to 90 % of cutaneous control, so a local
# cold signal should no longer be able to divide the result down. Below 1 K it
# interpolates linearly, so nothing changes for a thermoneutral or cold person, where
# the gate is doing its proper job.
#
# Note what this does NOT remove: cold still constricts through sig_stric inside the
# fraction, which is the reflex pathway and is meant to be there. Only the local
# multiplicative term is bounded. That is the difference from COLD_SKIN_LIMIT_K,
# which clamps err_sk at the function boundary and so damps the reflex signals too.
#
# 1.0 K IS AN ESTIMATE, not a fitted or measured value -- but it is not an arbitrary
# point on a continuum either. [2026-12-23] Swept open loop at 10.5 degC, clo 0.15,
# 1.5 m/s, MET 10.6: thresholds of 0.25, 0.50, 1.00 and 1.50 K give bit-identical
# results (core 38.747, skin 33.74, skin blood flow 203.7 L/h), because the
# equilibrium core error at this condition exceeds the threshold and the floor
# saturates. From 2.0 K up the suppression returns (38.837, 38.886 at 3 K, 38.891 at
# 5 K, against 38.896 with no floor at all). So the effective statement is "at most
# about 1.5 K", 1.0 K sits in the middle of that plateau, and every value in
# [0.25, 1.5] is the same model. That is a better defence of the number than the
# Charkoudian reasoning, which supports the SHAPE of the repair but cannot pin a value.
#
# Two things to know when reading this: `kern` below is err_cr[0], the HEAD core
# error, following JOS-3's own convention in sig_dilat -- so "1.0 K above set point"
# is not a rectal statement, and at the probe point the head sits about 0.3 K above
# the trunk. And the warm arm is untouched STRUCTURALLY, not by luck: above set-point
# skin the gate already exceeds 1, so max(gate, floor) cannot bite, whatever the core
# error.
#
# [2026-12-23] CAVEAT on the mechanism account that motivated this floor. The
# heat-balance decomposition of 2026-12-22 ran its open-loop probe at par 10.6, where
# MET 10.6 for that body is par 14.31; at the correct workload and 1.5 m/s the
# clothing inversion does not occur at all, and it appears only above about 3 m/s of
# air velocity. The inversion the floor was built to remove is real in the population
# runs, which use the correct par, but it is a wind-by-clothing interaction rather
# than a property of the clothing axis, and the attribution of it to this one term
# has not been re-established at the right workload. The floor's measured effects on
# the population and on both calibration arms are unaffected -- those ran closed loop
# through the suite. See onderzoek_warmtebalans_kleding_2026-12-22.md, the correction
# of 2026-12-23.
#
# [2026-12-23] DEFAULT ON at 1.0 K, the author's decision, taken with the measured
# consequences in front of him and against my advice to wait. What it does, measured
# over the clothing sweep at Veltmeijer's conditions before the suite was renumbered:
# the inverted left arm of the U-curve disappears (the share reaching 40 degC falls
# from 41.7 to 0.0 % at clo 0.15 and from 7.3 to 0.0 % at 0.20), the right arm is
# essentially untouched (35.3 to 34.0 % at 0.50), and the median at the as-worn 0.30
# falls from 39.133 to 38.624 against a field-observed 39.2. That last number is the
# cost: the suite's one agreement with a cool-weather field study was produced by the
# artefact this removes, so with the artefact gone the suite runs about 0.6 degC too
# cold there and its tail is still a factor five short. The repair is right in
# mechanism and makes the headline comparison worse; both are recorded here so that
# nobody has to rediscover either. onderzoek_poortvloer_2026-12-22.md.
#
# HESTIA_BF_GATE_FLOOR_ERR_CR overrides; setting it to 0 restores JOS-3 unchanged.
BF_GATE_FLOOR_ERR_CR = float(os.environ.get("HESTIA_BF_GATE_FLOOR_ERR_CR", 1.0))


def _gate_floor_wrap(fn):
    """Replace skin_blood_flow's local gate 2**(err_sk/6) by max(gate, floor).

    Calls the original, then rescales by the ratio of the floored gate to the
    original one, which leaves every other term of the function untouched.
    """
    def wrapped(*args, **kwargs):
        bf = fn(*args, **kwargs)
        drempel = BF_GATE_FLOOR_ERR_CR
        if not (drempel > 0.0):
            return bf
        err_cr = kwargs.get("err_cr", args[0] if args else None)
        err_sk = kwargs.get("err_sk", args[1] if len(args) > 1 else None)
        if err_cr is None or err_sk is None:
            return bf
        kern = float(np.atleast_1d(np.asarray(err_cr, dtype=float))[0])
        vloer = min(1.0, max(0.0, kern / drempel))
        poort = 2.0 ** (np.asarray(err_sk, dtype=float) / 6.0)
        return bf * np.maximum(poort, vloer) / poort
    wrapped.__name__ = getattr(fn, "__name__", "wrapped")
    wrapped.__wrapped__ = fn
    return wrapped


FITNESS_CURVE_ENABLED = True
FIT_FULL_DECREMENT = 0.80
FIT_NO_DECREMENT = 1.00
HEAT_ACCLIM_REDUCTION = 0.5
_PERSON = {"factor": 1.0, "acc": 0.0}

# -----------------------------------------------------------------------------
# [2026-11-01] HEAT-ACCLIMATION SWEAT GAIN (author's decision).
# Heat acclimation raises whole-body sweat rate by about 20 % (Buono et al.
# 2009, J Therm Biol 34:127: 0.55 -> 0.66, 8 days humid heat; Tyler et al.
# 2024 meta-analysis: small effect, g = 0.4). Until 2026-11-01 HESTIA put the
# acclimation effect only in the fluid bookkeeping (sweat_factor 0.8 -> 1.1,
# +37.5 % water loss) while JOS-3 itself sweated the same, so an acclimatised
# runner lost more water and gained no cooling. Now the JOS-3 sweat signal is
# multiplied by 1 + ACCLIM_SWEAT_GAIN x acclimatisation (0..1); the extra
# sweat cools where it can evaporate (JOS-3 caps wettedness at 1) and is
# counted in JOS-3's own water loss. The sweat_factor no longer depends on
# acclimatisation.
ACCLIM_SWEAT_GAIN = 0.20

# -----------------------------------------------------------------------------
# [2026-11-04] MAXIMUM SKIN WETTEDNESS AND DRIPPING SWEAT, as in HUTAS
# (author's decision). Source: the HUTAS "Thermal Audit Simulation" equations
# (N. Ravanelli, nicholasravanelli.ca/hutas; after Parsons, Human Thermal
# Environments 3rd ed., and The Biophysics of Human Heat Exchange 2019):
#   * maximum skin wettedness w_max 0.72 unacclimatised, 0.84 partly
#     acclimatised (Ravanelli et al. 2018), 1.0 fully acclimatised (Candas
#     et al. 1979). JOS-3 capped every segment at 1.0 for everybody. Here
#     w_max is interpolated linearly over the acclimatisation factor
#     (0 -> 0.72, 0.5 -> 0.84, 1 -> 1.0) and caps the WHOLE-BODY wettedness
#     (author's decision, as in HUTAS): sum(w E_max) / sum(E_max) <= w_max.
#     When the cap binds, the sweating part of every segment is scaled by the
#     same factor; segments stay capped at 1.0 as in JOS-3.
#   * sweating efficiency eta = 1 - w_req^2/2 (w_req < 1), (2 - w_req)^2/2
#     otherwise; required sweat = required evaporation / eta. JOS-3 counted
#     only evaporated sweat; the dripping part (required - evaporated) is now
#     added to the fluid loss. It does NOT cool (HUTAS: E_sk = E_req below
#     the cap, the extra sweat drips). Guards as in the ISO 7933 PHS model in
#     pythermalcomfort 4.6.2 (models/phs.py): eta >= 0.05, w_req >= 1.7 ->
#     maximum sweat rate; maximum sweat rate 400 W/m2 unacclimatised, 500 W/m2
#     acclimatised (ISO 7933:2023 branch), interpolated over the factor.
#     HUTAS states a maximum sweat rate but not its value.
# In JOS-3 terms w_req is the whole-body uncapped wettedness, the E_max-weighted
# mean of 0.06 + 0.94 E_sw/E_max, and the required sweat evaporation is the
# summed sweat signal E_sw.
# Dripped sweat is accumulated per JOS-3 call; the engine takes it after each
# simulate() call with drip_take_rate(n_steps) (g/s, averaged over the steps).
# HUTAS_SWEAT_ENABLED = False gives JOS-3 as before (w_max 1, no drip).
HUTAS_SWEAT_ENABLED = True
WMAX_POINTS = ((0.0, 0.72), (0.5, 0.84), (1.0, 1.0))
SWMAX_W_M2 = (400.0, 500.0)          # unacclimatised, acclimatised
JOS3_LATENT_HEAT_J_G = 2418.0        # as in pythermalcomfort jos3 (weight loss)
_DRIP = {"w": 0.0}


def wettedness_max() -> float:
    """[2026-11-04] Maximum skin wettedness for the current person."""
    if not HUTAS_SWEAT_ENABLED:
        return 1.0
    xs, ys = zip(*WMAX_POINTS)
    return float(np.interp(_PERSON["acc"], xs, ys))


def _wmax_apply(wet, e_max):
    """Cap the whole-body wettedness at wettedness_max() (segments already <= 1)."""
    if not HUTAS_SWEAT_ENABLED:
        return wet
    w = np.asarray(wet, dtype=float)
    e = np.maximum(np.asarray(e_max, dtype=float), 0.0)
    e_tot = float(e.sum())
    if e_tot <= 0.0:
        return wet
    cap = wettedness_max() * e_tot
    if float((w * e).sum()) <= cap:
        return wet
    sweat_part = float(((w - 0.06) * e).sum())
    f = (cap - 0.06 * e_tot) / sweat_part if sweat_part > 0 else 0.0
    return 0.06 + (w - 0.06) * min(max(f, 0.0), 1.0)


def _drip(raw_sweat, w_seg_uncapped, e_max, e_sweat_eff, bsa) -> None:
    if not HUTAS_SWEAT_ENABLED:
        return
    e = np.maximum(np.asarray(e_max, dtype=float), 0.0)
    e_tot = float(e.sum())
    w = float((np.asarray(w_seg_uncapped, dtype=float) * e).sum() / e_tot) if e_tot > 0 else 2.0
    w = max(w, 0.0)
    eff = max((2.0 - w) ** 2 / 2.0 if w > 1.0 else 1.0 - w ** 2 / 2.0, 0.05)
    acc = _PERSON["acc"]
    swmax = (SWMAX_W_M2[0] + (SWMAX_W_M2[1] - SWMAX_W_M2[0]) * acc) * float(np.sum(bsa))
    raw = float(np.maximum(np.asarray(raw_sweat, dtype=float), 0.0).sum())
    s_req = swmax if w >= 1.7 else min(raw / eff, swmax)
    _DRIP["w"] += max(s_req - float(np.sum(e_sweat_eff)), 0.0)


# -----------------------------------------------------------------------------
# [2026-12-12] NET FLUID DEFICIT -> THERMOREGULATION (author's decision
# 2026-12-12, points 1-6 of the research doc "Vochttekort en kerntemperatuur:
# onderbouwing voor HESTIA").
# Until now JOS-3 did not see the fluid balance: drinking acted only on the CVR
# module. In the laboratory a net deficit raises core temperature by about
# 0.12 degC per % body mass (range 0.1-0.25), linearly and independent of
# exercise intensity (Montain & Coyle 1992, J Appl Physiol 73:1340: 1.1-4.2 %,
# r = 0.98; Montain et al. 1998). The mechanism is a shift of the core
# thresholds for sweating and skin vasodilation (+0.06 degC per %) plus a lower
# sweat sensitivity (Montain et al. 1995, 3 and 5 %, 25-65 % VO2max), mainly by
# plasma hyperosmolality (Montain & Coyle 1992, J Appl Physiol 73:903: keeping
# blood volume up by infusion did not lower Tes, drinking did). The effect is
# large with a warm skin and small with a cool one (Kenefick et al. 2010).
# Implementation (no new fit; literature values):
#   D_eff = max(0, min(D, DEHYD_CAP_PCT) - DEHYD_THRESHOLD_PCT)   [% body mass]
#   g     = 0 at mean skin <= DEHYD_TSK_ZERO_C, 1 at >= DEHYD_TSK_FULL_C, linear
#   threshold shift  dT = DEHYD_SETPOINT_C_PER_PCT x D_eff x g   (degC)
#   sweat gain       x (1 - DEHYD_SWEAT_GAIN_PER_PCT x D_eff x g)
# The shift is applied by lowering err_cr in the sweating and skin-blood-flow
# functions only (= raising their core set point); shivering, AVA flow and the
# stored cr_set_point are untouched, so a cold, dehydrated person does not
# start to shiver. Only a deficit counts (no effect of a positive balance,
# Sawka 1996). The engine passes the CURRENT net deficit (sweat - drinking,
# % body mass) with set_deficit() before each JOS-3 step; maak_jos3() resets it
# to 0. The skin factor g uses the BSA-weighted mean skin temperature of the
# step being computed. The 28/34 degC skin limits are a model choice between
# Kenefick's cool and hot conditions, not fitted.
# DEHYD_ENABLED = False gives the previous behaviour (bit-identical).
DEHYD_ENABLED = True
DEHYD_THRESHOLD_PCT = 1.0
DEHYD_CAP_PCT = 5.0
DEHYD_SETPOINT_C_PER_PCT = 0.06
DEHYD_SWEAT_GAIN_PER_PCT = 0.06
DEHYD_TSK_ZERO_C = 28.0
DEHYD_TSK_FULL_C = 34.0
_HYD = {"pct": 0.0, "shift": 0.0, "gain": 1.0}


def set_deficit(pct) -> None:
    """Current net fluid deficit, % body mass (sweat minus drinking; <= 0 = none)."""
    try:
        v = float(pct)
    except (TypeError, ValueError):
        v = 0.0
    _HYD["pct"] = v if np.isfinite(v) else 0.0


def reset_deficit() -> None:
    _HYD["pct"], _HYD["shift"], _HYD["gain"] = 0.0, 0.0, 1.0


def current_deficit() -> float:
    return _HYD["pct"]


def deficit_effect(pct: float, t_skin_mean: float) -> tuple:
    """(threshold shift degC, sweat-gain factor) for a deficit and a mean skin temperature."""
    if not DEHYD_ENABLED:
        return 0.0, 1.0
    d_eff = max(0.0, min(float(pct), DEHYD_CAP_PCT) - DEHYD_THRESHOLD_PCT)
    if d_eff <= 0.0:
        return 0.0, 1.0
    span = max(1e-6, DEHYD_TSK_FULL_C - DEHYD_TSK_ZERO_C)
    g = float(np.clip((float(t_skin_mean) - DEHYD_TSK_ZERO_C) / span, 0.0, 1.0))
    return DEHYD_SETPOINT_C_PER_PCT * d_eff * g, 1.0 - DEHYD_SWEAT_GAIN_PER_PCT * d_eff * g


def last_effect() -> tuple:
    """(shift degC, sweat-gain factor) applied in the most recent JOS-3 step."""
    return _HYD["shift"], _HYD["gain"]


def _local_bsa():
    from pythermalcomfort.jos3_functions.parameters import Default
    return np.asarray(Default.local_bsa, dtype=float)


def _hyd_wrap(fn, sets_effect: bool):
    """Wrap evaporation (sets_effect=True: computes the effect from t_skin) or
    skin_blood_flow (uses the effect evaporation computed for the same step;
    JOS-3 calls evaporation first). err_cr is the first argument."""
    def wrapped(*args, **kwargs):
        if sets_effect:
            ts = kwargs.get("t_skin", args[2] if len(args) > 2 else None)
            if ts is None or _HYD["pct"] <= DEHYD_THRESHOLD_PCT or not DEHYD_ENABLED:
                _HYD["shift"], _HYD["gain"] = 0.0, 1.0
            else:
                ts = np.asarray(ts, dtype=float)
                a = _local_bsa()
                tsk = float((ts * a).sum() / a.sum()) if ts.size == a.size else float(ts.mean())
                _HYD["shift"], _HYD["gain"] = deficit_effect(_HYD["pct"], tsk)
        d = _HYD["shift"]
        if d:
            if "err_cr" in kwargs:
                kwargs["err_cr"] = np.asarray(kwargs["err_cr"], dtype=float) - d
            elif args:
                args = list(args)
                args[0] = np.asarray(args[0], dtype=float) - d
        return fn(*args, **kwargs)
    wrapped.__name__ = getattr(fn, "__name__", "wrapped")
    wrapped.__wrapped__ = fn
    return wrapped


def drip_reset() -> None:
    _DRIP["w"] = 0.0


def drip_take_rate(n_steps: int = 1) -> float:
    """Dripped sweat since the last call, as g/s averaged over n_steps JOS-3 steps."""
    rate = _DRIP["w"] / JOS3_LATENT_HEAT_J_G / max(1, int(n_steps))
    _DRIP["w"] = 0.0
    return rate



def vo2max_norm(age: float, sex: str) -> float:
    mu = 52.0 if str(sex).lower() in ("male", "man", "m") else 44.0
    return mu - 0.5 * max(0.0, float(age) - 35.0)


def person_factor(vo2max, age, sex, acclimatisation=0.0) -> float:
    """Fraction of the age decrement for this person (0..1)."""
    if not FITNESS_CURVE_ENABLED:
        return 1.0
    if vo2max is None or not np.isfinite(float(vo2max)) or float(vo2max) <= 0:
        g_fit = 1.0
    else:
        r = float(vo2max) / vo2max_norm(age, sex)
        span = max(1e-6, FIT_NO_DECREMENT - FIT_FULL_DECREMENT)
        g_fit = float(np.clip((FIT_NO_DECREMENT - r) / span, 0.0, 1.0))
    acc = float(np.clip(acclimatisation or 0.0, 0.0, 1.0))
    return g_fit * (1.0 - HEAT_ACCLIM_REDUCTION * acc)


def set_person(vo2max, age, sex, acclimatisation=0.0) -> float:
    _PERSON["factor"] = person_factor(vo2max, age, sex, acclimatisation)
    _PERSON["acc"] = float(np.clip(acclimatisation or 0.0, 0.0, 1.0))
    return _PERSON["factor"]


def reset_person() -> None:
    _PERSON["factor"] = 1.0
    _PERSON["acc"] = 0.0


def sweat_gain() -> float:
    """[2026-11-01] Multiplier on the JOS-3 sweat signal for heat acclimation;
    [2026-12-12] times the fluid-deficit sensitivity factor of this step."""
    return (1.0 + ACCLIM_SWEAT_GAIN * _PERSON["acc"]) * _HYD["gain"]


def current_person_factor() -> float:
    return _PERSON["factor"]

# [2026-10-30] The originals are kept on the pythermalcomfort module itself, so
# that re-importing this module (Spyder reloads changed user modules between
# runs) still finds JOS-3's own functions and not the already patched ones.
# Without this the second run failed with "could not get source code" and the
# cardiac-index factor could have been applied twice.
_ORIG = getattr(_threg, "_hestia_jos3_orig", None)
if _ORIG is None:
    _ORIG = {
        "evaporation": _threg.evaporation,
        "skin_blood_flow": _threg.skin_blood_flow,
        "bfb_rate": _cons.bfb_rate,
    }
    _threg._hestia_jos3_orig = _ORIG
_STATE = {"active": False, "reason": ""}


def weight(age: float) -> float:
    """Fraction of JOS-3's >=60 decrement applied at this age (0..1)."""
    if AGE_FULL <= AGE_START:
        w = 1.0 if age >= AGE_START else 0.0
    else:
        w = float(np.clip((float(age) - AGE_START) / (AGE_FULL - AGE_START), 0.0, 1.0))
    return w * _PERSON["factor"]


def ci_factor(age: float) -> float:
    """Cardiac-index age factor, linear between JOS-3's group values."""
    ci_age = float(np.interp(float(age), CI_AGE_POINTS, CI_FACTORS))
    return 1.0 - _PERSON["factor"] * (1.0 - ci_age)


def _rebuild(fn, var, anchor, gain=False):
    src = textwrap.dedent(inspect.getsource(fn))
    if src.count("if age < 60:") != 1 or src.count(anchor) != 1:
        raise RuntimeError(f"{fn.__name__}: source layout differs from pythermalcomfort 4.6.x")
    if gain:   # [2026-11-04] HUTAS maximum wettedness and dripping sweat
        cap = "    wet = np.minimum(wet, 1)  # Wettedness' upper limit\n"
        ret = "    return wet, e_sk, e_max, e_sweat\n"
        if src.count(cap) != 1 or src.count(ret) != 1:
            raise RuntimeError("evaporation: wettedness/return layout differs from pythermalcomfort 4.6.x")
        src = src.replace(cap, "    _w_req = np.array(wet, dtype=float)\n"
                               "    _raw = np.array(e_sweat, dtype=float)\n"
                               + cap +
                               "    wet = _JOS3_WMAX_APPLY(wet, e_max)\n", 1)
        src = src.replace(ret, "    _JOS3_DRIP(_raw, _w_req, e_max, e_sweat, bsa)\n" + ret, 1)
    # Always build the >=60 array, then scale it by the age weight.
    src = src.replace("if age < 60:", "if False:  # jos3_leeftijd: gradual decrement below")
    src = src.replace(
        anchor,
        f"    {var} = 1.0 - _JOS3_AGE_WEIGHT(age) * (1.0 - np.asarray({var}))\n"
        + (f"    {var} = {var} * _JOS3_SWEAT_GAIN()\n" if gain else "") + anchor,
        1,
    )
    ns = dict(_threg.__dict__)
    ns["_JOS3_AGE_WEIGHT"] = weight
    ns["_JOS3_SWEAT_GAIN"] = sweat_gain
    ns["_JOS3_WMAX_APPLY"] = _wmax_apply
    ns["_JOS3_DRIP"] = _drip
    exec(compile(src, f"<jos3_leeftijd.{fn.__name__}>", "exec"), ns)
    return ns[fn.__name__]


def _bfb_rate(height, weight, bsa_equation, age, ci):
    # Same signature as construction.bfb_rate (JOS-3 calls it with keywords).
    # JOS-3's own result for an age without CI adjustment (<50), times the
    # interpolated factor -- identical to JOS-3 at the group mid-points.
    return _ORIG["bfb_rate"](height=height, weight=weight, bsa_equation=bsa_equation,
                             age=30, ci=ci) * ci_factor(age)


try:
    _EVAP = _rebuild(_ORIG["evaporation"], "sd_sweat", "    e_sweat = skin_sweat", gain=True)
    _SBF = _rebuild(_ORIG["skin_blood_flow"], "sd_dilat", "    # Skin blood flow [L/h]")
    _BUILD_OK = True
except Exception as _e:   # pragma: no cover -- only on an incompatible pythermalcomfort
    _BUILD_OK = False
    _STATE["reason"] = str(_e)


def enable() -> bool:
    """Install the gradual age decrement. Returns True when active."""
    if not _BUILD_OK:
        raise RuntimeError("jos3_leeftijd: the JOS-3 age patch could not be built -- "
                           + _STATE["reason"] + f" (pythermalcomfort {_PTC_VERSION}). "
                           "Install pythermalcomfort==" + REQUIRED_PTC_VERSION + ".")
    _threg.evaporation = _hyd_wrap(_cold_wrap(_EVAP), True)
    _threg.skin_blood_flow = _hyd_wrap(_cold_wrap(_gate_floor_wrap(_SBF)), False)
    _cons.bfb_rate = _bfb_rate
    _STATE["active"] = True
    return True


def disable() -> None:
    """Restore JOS-3's original age steps."""
    # [2026-12-12] the fluid-deficit threshold shift stays (it is not part of
    # the age patch); the sweat-sensitivity factor needs the patched function.
    _threg.evaporation = _hyd_wrap(_cold_wrap(_ORIG["evaporation"]), True)
    _threg.skin_blood_flow = _hyd_wrap(_cold_wrap(_gate_floor_wrap(_ORIG["skin_blood_flow"])), False)
    _cons.bfb_rate = _ORIG["bfb_rate"]
    _STATE["active"] = False


def is_active() -> bool:
    return _STATE["active"]


if ENABLED:
    enable()
