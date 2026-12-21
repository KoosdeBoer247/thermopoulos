"""
generate_event_report.py -- HESTIA event report generator (rev1, 2026-07)

Genereert een vast modelrapport uit de uitkomst van een HESTIA Monte
Carlo-run (run_hestia.monte_carlo_adult). Doel: organisaties en hulpverlening
kunnen zelf conclusies trekken uit de cijfers -- dit rapport bevat daarom
uitsluitend door het model berekende waarden en hun herkomst,
geen aanbevelingen, adviezen of interpretatie van wat er "zou moeten"
gebeuren.

Gebruik
-------
    from thermopoulos_loader import ThermopoulosData
    from run_hestia import monte_carlo_adult
    from generate_event_report import generate_report

    data = ThermopoulosData("Thermopoulos_DataEngine_Utrecht_....xlsx")
    all_results, stats, df = monte_carlo_adult(
        data, start_time="2026-04-19 09:00", duration_hours=3.5,
        met_value=11.0, clo_value=0.2, n_simulations=1000,
        training_factor=0.4, acclimatization_factor=0.4,
        sheet="Historical_Custom", random_seed=42,
    )
    generate_report(
        event_name="Marathon Utrecht 2026",
        data=data, stats=stats, results_df=df,
        start_time="2026-04-19 09:00", duration_hours=3.5,
        activity_description="Marathon, wedstrijdtempo (MET 11.0)",
        n_simulations=1000,
        output_path="rapport_utrecht_2026.md",
    )

Het sjabloon is vast (dezelfde secties, dezelfde volgorde, ongeacht
evenement) zodat rapporten van verschillende evenementen direct naast
elkaar te leggen zijn.
"""

from taal import vt, getal, duizend

NB = vt("n.b.", "n/a")   # not available


def _g(x) -> str:
    """Kortste notatie (:g) met de decimale komma van de taal."""
    return f"{x:g}".replace(".", vt(",", "."))


def criteria_betekenis() -> dict:
    """[2026-11-26] Kerncijfer 'deelnemers in de problemen': het EHS- en het
    EHE-criterium naast elkaar, met hun betekenis. Gedeeld met het
    populatievenster (hestia_populatie_ui), zodat venster en rapport hetzelfde
    zeggen. Alleen tekst; de criteria zelf staan in hestia_bridge /
    individual_engine."""
    return {
        "ehs_naam": vt("EHS-criterium (ernstig)", "EHS criterion (severe)"),
        "ehe_naam": vt("EHE-criterium (in de problemen)", "EHE criterion (in trouble)"),
        "ehs_def": vt("kerntemperatuur ≥ 40,5 °C én hartreserve op (≤ 0,05 L/min) op hetzelfde moment, "
                      "tijdens de loop of in de 30 minuten na de finish",
                      "core temperature ≥ 40.5 °C and cardiac reserve used up (≤ 0.05 L/min) at the same moment, "
                      "during the run or in the 30 minutes after the finish"),
        "ehe_def": vt("kerntemperatuur > 39,5 °C én hartreserve op (≤ 0,05 L/min) op hetzelfde moment, "
                      "tijdens de loop",
                      "core temperature > 39.5 °C and cardiac reserve used up (≤ 0.05 L/min) at the same moment, "
                      "during the run"),
        "ehs_betekenis": vt(
            "EHS staat voor exertional heat stroke, inspanningsgebonden hitteberoerte. Bij een mens is dat "
            "een levensbedreigende noodsituatie: een kerntemperatuur boven ongeveer 40 °C met verstoring van de "
            "hersenfuncties (verwardheid, vreemd gedrag, bewusteloosheid). Snel koelen ter plaatse is nodig. "
            "Het model heeft geen hersenen; het telt iemand wanneer het lichaam zijn warmte niet meer kwijt kan, "
            "omdat het hart geen bloed meer over heeft om die naar de huid te brengen.",
            "EHS stands for exertional heat stroke. In a person it is a life-threatening emergency: a core "
            "temperature above about 40 °C with disturbed brain function (confusion, odd behaviour, loss of "
            "consciousness). Rapid cooling on site is needed. The model has no brain; it counts someone when the "
            "body can no longer lose its heat because the heart has no blood left to carry it to the skin."),
        "ehe_betekenis": vt(
            "EHE staat voor exertional heat exhaustion, hitte-uitputting. Iemand kan door de hitte niet meer "
            "verder: zwakte, duizeligheid, misselijkheid, soms flauwvallen, maar zonder de verstoring van de "
            "hersenfuncties van een hitteberoerte. Met rust, koelen en drinken herstelt het meestal snel; zonder "
            "behandeling kan het overgaan in een hitteberoerte. Het model telt iemand bij een lagere "
            "temperatuurgrens dan bij EHS, dus dit getal is meestal hoger.",
            "EHE stands for exertional heat exhaustion. The heat stops someone from going on: weakness, "
            "dizziness, nausea, sometimes fainting, but without the disturbed brain function of heat stroke. "
            "With rest, cooling and drinking it usually resolves quickly; without treatment it can progress to "
            "heat stroke. The model counts someone at a lower temperature limit than for EHS, so this number is "
            "usually higher."),
        "interval": vt(
            "Het 95%-interval (Clopper-Pearson) zegt hoe nauwkeurig het percentage is bij dit aantal "
            "gesimuleerde deelnemers. Het zegt niets over hoe goed het model zelf is. Het zijn tellingen van het "
            "model, niet van werkelijke patiënten, en ze zijn niet afgesteld op waargenomen aantallen. Bij weinig "
            "of geen treffers is het interval breed; meer deelnemers simuleren maakt het smaller.",
            "The 95% interval (Clopper-Pearson) shows how precise the percentage is for this number of "
            "simulated participants. It says nothing about how good the model itself is. These are counts by the "
            "model, not of real patients, and they are not tuned to observed numbers. With few or no hits the "
            "interval is wide; simulating more participants makes it narrower."),
    }


def pct_interval(res: dict) -> str:
    """'0,5% (95%-interval 0,1–1,8%)' in de taal van het venster/rapport."""
    d = 2 if res["hi"] < 0.01 else 1
    return vt(f"{getal(100 * res['point'], d)}% (95%-interval {getal(100 * res['lo'], d)}–{getal(100 * res['hi'], d)}%)",
              f"{100 * res['point']:.{d}f}% (95% interval {100 * res['lo']:.{d}f}–{100 * res['hi']:.{d}f}%)")


from datetime import datetime, timezone
import numpy as np

import hestia_model as hestia
from thermopoulos_loader import ThermopoulosData
from hestia_bridge import margin_to_threshold_stats, format_margin_lines


def _sig(x, n=2):
    """[2026-10-25] Round to n significant digits, Dutch decimal comma.
    Absolute model probabilities carry far less precision than 3-4 decimals
    suggest (one reference event per endpoint), so they are shown rounded."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return NB
    if not np.isfinite(x):
        return NB
    if x == 0:
        return "0"
    from math import floor, log10
    d = max(0, n - 1 - int(floor(log10(abs(x)))))
    return f"{round(x, d):.{d}f}".replace(".", vt(",", "."))


def _sig_band(x, lo, hi, scale=1.0, suffix=""):
    """'value (band lo-hi)' with significant-digit rounding; the band is the
    intercept-calibration uncertainty from hestia_model._intercept_sensitivity."""
    v = _sig(None if x is None else float(x) * scale)
    if lo is None or hi is None or v == NB:
        return v + suffix if v != NB else v
    return vt(f"{v}{suffix} (bandbreedte {_sig(float(lo) * scale)}–{_sig(float(hi) * scale)}{suffix})", f"{v}{suffix} (range {_sig(float(lo) * scale)}–{_sig(float(hi) * scale)}{suffix})")


def _ep_naam(stats: dict) -> str:
    """Naam van het in het venster gekozen eindpunt in gewone taal."""
    # [2026-12-18] ehe erbij; ehs afgesteld op beide events; het Engels bij
    # hospitalisation stond nog op 'hospital admission'; first_aid is exploratief.
    return {"ehs": vt("hitteberoerte, afgesteld op 13 edities van Falmouth en Boston",
                      "heat stroke, calibrated on 13 editions of Falmouth and Boston"),
            "ehe": vt("hitte-uitputting, afgesteld op acht edities van de Falmouth Road Race",
                      "heat exhaustion, calibrated on eight editions of the Falmouth Road Race"),
            "hospitalisation": vt("ambulancevervoer, afgesteld op de Dam tot Damloop 2024",
                                  "ambulance transport, calibrated on the Dam tot Damloop 2024"),
            "first_aid": vt("EHBO-contact, afgesteld op een eigen schatting (exploratief)",
                            "first-aid contact, calibrated on an own estimate (exploratory)")}.get(
        stats.get("active_endpoint", ""), stats.get("active_endpoint_label", ""))


def _ep_kort(stats: dict) -> str:
    """[2026-12-15] Alleen de uitkomst zelf, zonder bron: 'een hitteberoerte'.
    Voor een buitenstaander moet in sectie 5 bij elke regel staan waar de kans
    over gaat (auteursbesluit)."""
    return {"ehs": vt("een hitteberoerte", "a heat stroke"),
            "ehe": vt("hitte-uitputting", "heat exhaustion"),
            "hospitalisation": vt("vervoer per ambulance", "an ambulance transport"),
            "first_aid": vt("een EHBO-contact", "a first-aid contact")}.get(
        stats.get("active_endpoint", ""), vt("deze uitkomst", "this outcome"))


def gekalibreerde_eindpunten(stats: dict) -> list:
    """[2026-12-14] Kerncijfer (auteursbesluit): de gekalibreerde verwachting per
    1.000 deelnemers per eindpunt, met de bandbreedte (intercept +/- 0,5), in
    gewone taal. Gedeeld met het populatievenster, zodat venster en rapport
    hetzelfde zeggen. Leeg als de run geen 'endpoints_per_1000' heeft."""
    ep = stats.get("endpoints_per_1000") or {}
    tekst = {
        "ehs": (vt("Hitteberoerte (EHS)", "Heat stroke (EHS)"),
                vt("13 edities, Falmouth 2012-2019 en Boston 2015-2019, 1,02 per 1.000 (Stearns 2024, Breslow 2021)",
                   "13 editions, Falmouth 2012-2019 and Boston 2015-2019, 1.02 per 1,000 (Stearns 2024, Breslow 2021)"),
                vt("levensbedreigend: oververhit met verwardheid of bewusteloosheid; direct koelen ter plaatse",
                   "life-threatening: overheated with confusion or unconsciousness; cool on site at once")),
        "ehe": (vt("Hitte-uitputting (EHE)", "Heat exhaustion (EHE)"),
                vt("acht edities, Falmouth 2012-2019, 2,76 per 1.000 (Stearns 2024)",
                   "eight editions, Falmouth 2012-2019, 2.76 per 1,000 (Stearns 2024)"),
                vt("oververhit zonder verwardheid of bewusteloosheid; uit de wedstrijd halen en koelen",
                   "overheated without confusion or unconsciousness; take out of the race and cool")),
        "hospitalisation": (vt("Ambulancevervoer", "Ambulance transport"),
                vt("Dam tot Damloop 2024: 50 op 35.000", "Dam tot Damloop 2024: 50 in 35,000"),
                vt("alle oorzaken samen, niet alleen hitte", "all causes together, not only heat")),
        "first_aid": (vt("EHBO-contact", "First-aid contact"),
                vt("Dam tot Damloop 2024: ongeveer 150 op 35.000 (schatting)",
                   "Dam tot Damloop 2024: about 150 in 35,000 (estimate)"),
                vt("alle incidenten samen, dus ook blaren, vallen en niet-hittegevallen",
                   "all incidents together, so also blisters, falls and non-heat cases")),
    }
    rijen = []
    # [2026-12-18] first_aid eruit: de 150 is een eigen schatting van de auteur, geen
    # telling, dus het eindpunt hoort niet naast drie geijkte eindpunten te staan waar
    # een lezer het verschil niet kan zien. Zie README punt 22.
    for k in ("ehs", "ehe", "hospitalisation"):
        if k not in ep:
            continue
        e = ep[k]
        naam, afgesteld, betekenis = tekst[k]
        # [2026-12-15] steekproefmarge erbij: tweede, andere soort onzekerheid
        _sl, _sh = e.get("steek_lo"), e.get("steek_hi")
        _steek = (vt(f"{_sig(_sl)}–{_sig(_sh)}", f"{_sig(_sl)}–{_sig(_sh)}")
                  if _sl is not None and _sh is not None and np.isfinite(_sl) and np.isfinite(_sh) else None)
        rijen.append({"sleutel": k, "naam": naam,
                      "kalibratie_jaren": (hestia.COLLAPSE_ENDPOINTS.get(k) or {}).get("kalibratie_jaren"), "per_1000": e["per_1000"], "lo": e["lo"], "hi": e["hi"],
                      "steek_lo": _sl, "steek_hi": _sh, "steek": _steek,
                      "n_deelnemers": e.get("n_deelnemers"),
                      "waarde": vt(f"{_sig(e['per_1000'])} (bandbreedte {_sig(e['lo'])}–{_sig(e['hi'])})",
                                   f"{_sig(e['per_1000'])} (range {_sig(e['lo'])}–{_sig(e['hi'])})"),
                      "afgesteld": afgesteld, "betekenis": betekenis, "bron": e.get("source", "")})
    if stats.get("eac_buiten_bereik"):
        w = vt("zeer hoog (boven WBGT 28 °C geen getal)", "very high (no number above WBGT 28 °C)")
        pk = None
    else:
        pk = stats.get("eac_per_1000")
        w = _sig(pk)
    if pk is not None or stats.get("eac_buiten_bereik"):
        rijen.append({"sleutel": "eac", "naam": vt("Flauwvallen na de finish (EAC)", "Collapse after the finish (EAC)"),
                      "per_1000": pk, "lo": None, "hi": None, "steek": None, "waarde": w,
                      "afgesteld": vt("Dam tot Damloop, 1,5 per 1.000 (Naidoo 2022)",
                                      "Dam tot Damloop, 1.5 per 1,000 (Naidoo 2022)"),
                      "betekenis": vt("vooral door staan na de finish; meestal snel herstel bij liggen",
                                      "mainly from standing after the finish; usually quick recovery lying down"),
                      "bron": "Naidoo 2022"})
    return rijen


def _fmt(x, decimals=2, suffix=""):
    """Format a scalar, or the final value of a time series, as text.
    Returns 'n.b.' (niet beschikbaar) if the value is missing/NaN/empty."""
    if x is None:
        return NB
    arr = np.asarray(x)
    if arr.size == 0:
        return NB
    if arr.ndim > 0:
        x = arr[-1]  # final value of the time series (end of simulated window)
    try:
        if np.isnan(x):
            return NB
    except TypeError:
        return NB
    return f"{getal(float(x), decimals)}{suffix}"


def generate_report(event_name: str,
                     data: ThermopoulosData,
                     stats: dict,
                     results_df,
                     start_time: str,
                     duration_hours: float,
                     activity_description: str,
                     n_simulations: int,
                     output_path: str,
                     documented_reference: str = None,
                     bridge_summary: dict = None,
                     plot_paths: list = None,
                     interp_data: list = None,
                     sample_pace: bool = False,
                     event_dist_km: float = None,
                     training_factor: float = None,
                     acclimatization_factor: float = None,
                     population: str = None) -> str:
    """
    Genereer een vast modelrapport en schrijf het weg als Markdown.

    Parameters
    ----------
    event_name : str
        Naam van het evenement, zoals het in het rapport moet verschijnen
        (bijv. "Marathon Utrecht 2026").
    data : ThermopoulosData
        De ingeladen weerdata voor deze locatie/dag (voor plaats/coördinaten
        in de kop van het rapport).
    stats : dict
        De stats-dict zoals geretourneerd door monte_carlo_adult().
    results_df : pandas.DataFrame
        De resultaten-dataframe zoals geretourneerd door monte_carlo_adult().
    start_time : str
        De starttijd zoals doorgegeven aan monte_carlo_adult() (voor de kop).
    duration_hours : float
        De simulatieduur in uren (voor de kop).
    activity_description : str
        Vrije tekstbeschrijving van de gekozen activiteit/tempo (bijv.
        "Marathon, wedstrijdtempo (MET 11.0)") -- puur voor leesbaarheid in
        de kop, geen invloed op de berekening zelf.
    n_simulations : int
        Aantal gesimuleerde deelnemers in deze run (voor de kop en de
        beperkingen-sectie).
    output_path : str
        Pad waar het rapport (.md) wordt weggeschreven.
    documented_reference : str, optional
        Vrije tekst met het gedocumenteerde, werkelijke incidentiecijfer
        voor dit evenement, indien bekend (bijv. "Gedocumenteerd: 3,7 per
        10.000 starters (EHS, Boston 2015-2019, Breslow et al. 2021)"). Puur ter feitelijke vermelding
        naast de modeluitkomst -- geen vergelijking of oordeel wordt
        toegevoegd; dat blijft aan de lezer.
    bridge_summary : dict, optional
        [2026-08-26] Uitvoer van hestia_bridge._summarize_results(all_results)
        voor dezelfde run (falmouth_ehs_per_1000, pct_true_ehe_criterion,
        pct_true_ehs_criterion, t_rect_co_reserve_pairs, ...) -- een analyse-
        laag die niet native in monte_carlo_adult()'s eigen stats-dict zit.
        None (de standaard) betekent: deze laag was niet beschikbaar voor
        deze run, en sectie 11 vermeldt dat expliciet in plaats van de
        cijfers te verzinnen of over te slaan zonder uitleg.
    plot_paths : list, optional
        [2026-09-01] Padnamen van al gegenereerde PNG-bestanden, zoals
        hestia_plots.generate_population_plots() teruggeeft (run_hestia.py's
        eigen "Generate plots?"-vraag, VÓÓR de rapportvraag zelf, roept die
        al aan). Elke bekende HESTIA_plotN_...-naam krijgt een eigen,
        toegankelijke verklaring in sectie 12; een pad dat niet bij een
        bekend patroon past, wordt overgeslagen. None of een lege lijst laat
        sectie 12 een "niet gegenereerd voor deze run"-vermelding tonen.
    interp_data : list, optional
        [2026-09] De geïnterpoleerde weerreeks voor het evenement-venster,
        zoals run_hestia.py's build_interpolated_weather() teruggeeft
        (dezelfde data die de fysiologische simulatie zelf als invoer
        gebruikt). Gebruikt voor sectie 2 (Meteorologische omstandigheden)
        -- min/gemiddelde/max van temperatuur, luchtvochtigheid, wind,
        globetemperatuur, MRT, en WBGT/UTCI (indien vooraf berekend
        meegegeven). None (de standaard) laat sectie 2 een "niet
        beschikbaar"-vermelding tonen in plaats van de sectie stilzwijgend
        over te slaan.
    sample_pace : bool
        [2026-09] Of deze run met per-persoon gesamplede pace/MET/duur is
        gedraaid (zie hestia_model.py's generate_base_population()/
        run_monte_carlo_adult()). Puur voor weergave in sectie 1 -- heeft
        zelf geen invloed op de berekening (die vindt al plaats vóórdat
        dit rapport wordt gegenereerd).

    Returns
    -------
    str
        Het volledige rapport als tekst (ook weggeschreven naar output_path).
    """
    meta = data.metadata()
    ep_label  = stats.get('active_endpoint_label', vt('onbekend', 'unknown'))
    ep_status = stats.get('active_endpoint_status', vt('onbekend', 'unknown'))
    ep_source = stats.get('active_endpoint_source', vt('onbekend', 'unknown'))
    ep_pobs   = stats.get('active_endpoint_p_obs', None)
    intercept = stats.get('collapse_intercept_kal', None)

    lines = []
    A = lines.append

    A(vt(f"# HESTIA-rapport — {event_name}", f"# HESTIA report — {event_name}"))
    A("")
    A(vt(f"*Automatisch gegenereerd op {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
      f"door generate_event_report.py (HESTIA-PYROX suite).*",
         f"*Generated automatically on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
      f"by generate_event_report.py (HESTIA-PYROX suite).*"))
    A("")
    # [2026-12-15] "feitelijk" beloofde meer zekerheid dan een model kan geven (besluit auteur)
    A(vt("**Dit rapport bevat modelberekeningen, geen metingen. De getallen zijn "
      "schattingen met een ruime onzekerheid: gebruik ze om situaties met elkaar "
      "te vergelijken, niet als voorspelling van werkelijke aantallen. Er zijn "
      "geen aanbevelingen of adviezen toegevoegd.**",
         "**This report contains model calculations, not measurements. The numbers "
      "are estimates with a wide uncertainty: use them to compare situations, "
      "not as a prediction of actual numbers. No recommendations or advice "
      "have been added.**"))
    A("")

    # [2026-12-14] Kerncijfer (auteursbesluit): de GEKALIBREERDE verwachting per
    # eindpunt. De ruwe criteriumtellingen (EHS/EHE) zijn niet afgesteld op
    # waargenomen aantallen en vallen 10-20x hoger uit; ze staan nu in de
    # technische bijlage (B1), bedoeld voor modelcontrole.
    A(vt("## Kerncijfer: verwacht aantal per 1.000 deelnemers", "## Key figure: expected number per 1,000 participants"))
    A("")
    _rijen = gekalibreerde_eindpunten(stats)
    if _rijen:
        # [2026-12-15] kolom met de steekproefmarge: het kerncijfer hangt sterk
        # aan enkele zwaarst belaste deelnemers, en verschuift daardoor met het
        # aantal gesimuleerde deelnemers (zie de alinea 'Hoe zeker is dit?').
        _heeft_steek = any(_r.get("steek") for _r in _rijen)
        if _heeft_steek:
            A(vt("| Uitkomst | Verwacht per 1.000 | Steekproefmarge (90%) | Wat het is | Afgesteld op |",
                 "| Outcome | Expected per 1,000 | Sampling margin (90%) | What it is | Calibrated on |"))
            A("|---|---|---|---|---|")
            for _r in _rijen:
                A(f"| {_r['naam']} | {_r['waarde']} | {_r.get('steek') or NB} | {_r['betekenis']} | {_r['afgesteld']} |")
        else:
            A(vt("| Uitkomst | Verwacht per 1.000 | Wat het is | Afgesteld op |",
                 "| Outcome | Expected per 1,000 | What it is | Calibrated on |"))
            A("|---|---|---|---|")
            for _r in _rijen:
                A(f"| {_r['naam']} | {_r['waarde']} | {_r['betekenis']} | {_r['afgesteld']} |")
        A("")
        A(vt("Het model rekent per gesimuleerde deelnemer hoe warm het lichaam wordt, hoeveel het hart nog kan "
             "leveren en hoeveel vocht er verloren gaat. Elke uitkomst in de tabel is daarna afgesteld op één "
             "werkelijk evenement, zodat het model onder die omstandigheden het waargenomen aantal teruggeeft. "
             "Daardoor liggen de absolute getallen in de orde van wat er in werkelijkheid gebeurt.",
             "For each simulated participant the model calculates how warm the body gets, how much the heart can "
             "still deliver and how much fluid is lost. Each outcome in the table is then calibrated on one real "
             "event, so that under those conditions the model returns the observed number. The absolute numbers "
             "are therefore of the order of what happens in reality."))
        A("")
        A(vt("**Hoe zeker is dit?** Hitteberoerte (EHS) is afgestemd op 13 edities van twee evenementen en "
             "hitte-uitputting (EHE) op acht edities van één; ambulancevervoer en EHBO-contact rusten elk op één "
             "editie van de Dam tot Damloop. De bandbreedte geeft de onzekerheid van die afstemming weer, niet "
             "alle onzekerheid van het model. De uitkomsten bewegen bovendien in een vaste verhouding mee: het "
             "model kan niet laten zien dat bijvoorbeeld op een koele dag het aandeel hitteberoertes sterker "
             "daalt dan het aandeel ambulancevervoer. De getallen zijn het betrouwbaarst om scenario's onderling "
             "te vergelijken (dag tegen dag, starttijd tegen starttijd).",
             "**How certain is this?** Heat stroke (EHS) is calibrated on 13 editions of two events and heat "
             "exhaustion (EHE) on eight editions of one; ambulance transport and first-aid contact each rest on a "
             "single edition of the Dam tot Damloop. The range shows the uncertainty of that calibration, not all "
             "uncertainty of the model. The outcomes also move in a fixed proportion: the model cannot show that, "
             "for example, on a cool day the share of heat strokes falls more than the share of ambulance "
             "transports. The numbers are most reliable for comparing scenarios (day against day, start time "
             "against start time)."))
        A("")
        # [2026-12-15] steekproefmarge in woorden, plus waarschuwing bij een kleine run
        _nd = next((_r.get("n_deelnemers") for _r in _rijen if _r.get("n_deelnemers")), None)
        if _heeft_steek and _nd:
            A(vt(f"**Hoeveel deelnemers?** Deze run simuleert {duizend(_nd)} deelnemers. Het verwachte aantal "
                 f"komt vooral van de zwaarst belaste deelnemers, en juist die zijn er weinig. Trek je opnieuw "
                 f"een even grote groep, dan ligt de uitkomst met 90% kans binnen de steekproefmarge in de tabel. "
                 f"Die marge staat los van de bandbreedte: de bandbreedte hoort bij de afstemming, de marge bij "
                 f"het aantal deelnemers. Meer deelnemers maken de marge kleiner, niet de bandbreedte.",
                 f"**How many participants?** This run simulates {duizend(_nd)} participants. The expected number "
                 f"comes mostly from the most heavily loaded participants, and there are few of those. Draw a new "
                 f"group of the same size and the outcome falls within the sampling margin in the table with 90% "
                 f"probability. That margin is separate from the range: the range belongs to the calibration, the "
                 f"margin to the number of participants. More participants make the margin smaller, not the range."))
            A("")
            if _nd < getattr(hestia, "STEEKPROEF_MIN_N", 4000):
                A(vt(f"> **Let op:** met {duizend(_nd)} deelnemers is de steekproefmarge groot. Gebruik dit "
                     f"kerncijfer dan niet als los getal; vergelijk scenario's, of draai de run met minstens "
                     f"{duizend(getattr(hestia, 'STEEKPROEF_MIN_N', 4000))} deelnemers.",
                     f"> **Note:** with {duizend(_nd)} participants the sampling margin is wide. Do not use this "
                     f"key figure as a standalone number; compare scenarios, or run with at least "
                     f"{duizend(getattr(hestia, 'STEEKPROEF_MIN_N', 4000))} participants."))
                A("")
        # [2026-12-18] De afstandsresponsie van de suite is netto vrijwel nul
        # (README punt 23): intensiteit en blootstellingsduur zijn even sterk en
        # tegengesteld langs de afstandsas. Een gebruiker die twee afstanden
        # vergelijkt moet dat weten; het staat tot nu toe alleen in de README.
        A(vt("> **Vergelijk afstanden met terughoudendheid.** De suite is afgesteld op "
             "evenementen van 11,3 en 42,2 km, maar haar netto reactie op de parcourslengte "
             "is vrijwel nul: een hogere intensiteit op de korte baan en een langere "
             "blootstelling op de lange heffen elkaar in het model bijna precies op "
             "(factor 0,99). De gepubliceerde cijfers wijzen op meer hitteberoertes bij "
             "kortere lopen, maar die samenhang is niet te scheiden van het weer. Twee "
             "uitkomsten van deze suite bij verschillende afstanden zijn dus niet zonder "
             "meer vergelijkbaar; bij gelijke afstand zijn ze dat wel.",
             "> **Compare distances with caution.** The suite is calibrated on events of "
             "11.3 and 42.2 km, but its net response to course length is close to zero: a "
             "higher intensity on the short course and a longer exposure on the long one "
             "almost exactly cancel in the model (factor 0.99). The published figures point "
             "to more heat stroke at shorter races, but that association cannot be separated "
             "from the weather. Two of this suite's outcomes at different distances are "
             "therefore not directly comparable; at equal distance they are."))
        A("")
        # [2026-12-18] EHBO staat niet meer in de tabel; zeg waarom, zodat een lezer
        # die het eindpunt in het venster ziet staan weet wat het waard is.
        # [2026-12-20] Bewaking op het kritieke thermische maximum. Boven
        # T_THERMAL_ONLY_CRITICAL extrapoleert het model voorbij de fysiologie waarop
        # het is gebouwd -- JOS-3 kent geen thermoregulatoir falen en geen collaps, dus
        # het blijft warmte stapelen in een lichaam dat in werkelijkheid gestopt zou
        # zijn -- en de logistische functie maakt daar een cijfer van alsof het gewone
        # hoge waarden zijn. Bij WBGT 27,9 met de kleding die de tabel zelf teruggeeft
        # komt 13 % van het veld erboven, bij WBGT 31,6 ruim de helft. Die cijfers
        # stonden alleen in een tabel verderop; dit zet ze voor de lezer.
        _ctm = stats.get('pct_thermal_only_critical')
        _st = hestia.buiten_geldig_bereik(_ctm)
        if _st != 'ok':
            _onb = _st == 'onbruikbaar'
            A(vt("> **%s** Bij %.1f %% van het gesimuleerde veld komt de piek-kerntemperatuur "
                 "boven %.0f °C, het kritieke thermische maximum. Daarboven rekent het model "
                 "buiten de fysiologie waarop het is gebouwd: het kent geen thermoregulatoir "
                 "falen en geen collaps, dus het blijft warmte stapelen in een lichaam dat in "
                 "werkelijkheid gestopt zou zijn. %s"
                 % ("DEZE CIJFERS ZIJN NIET BRUIKBAAR." if _onb else "Let op bij de cijfers hieronder.",
                    float(_ctm or 0.0), hestia.T_THERMAL_ONLY_CRITICAL,
                    "Gebruik de uitkomsten hieronder niet voor planning; ze zijn hier "
                    "alleen weergegeven om te laten zien hoe ver buiten bereik dit scenario "
                    "ligt." if _onb else
                    "De uitkomsten zijn voor dit scenario minder betrouwbaar dan de "
                    "bandbreedte suggereert."),
                 "> **%s** In %.1f %% of the simulated field the peak core temperature exceeds "
                 "%.0f °C, the critical thermal maximum. Above it the model computes outside the "
                 "physiology it is built from: it has no thermoregulatory failure and no "
                 "collapse, so it keeps accumulating heat into a body that in reality would have "
                 "stopped. %s"
                 % ("THESE FIGURES ARE NOT USABLE." if _onb else "Note before reading the figures below.",
                    float(_ctm or 0.0), hestia.T_THERMAL_ONLY_CRITICAL,
                    "Do not use the outcomes below for planning; they are shown only to make "
                    "visible how far out of range this scenario is." if _onb else
                    "The outcomes are less reliable for this scenario than the range suggests.")))
            A("")
        A(vt("> **EHBO-contacten staan hier niet bij.** De suite kan ze schatten, maar het "
             "getal waarop die schatting is afgesteld (ongeveer 150 op 35.000 bij de Dam tot "
             "Damloop 2024) is een aanname van de auteur en geen telling. Het model geeft die "
             "aanname per constructie terug, dus de uitkomst zegt niets meer dan de aanname "
             "zelf. Zodra de organisatie of de GHOR het werkelijke aantal EHBO-contacten "
             "levert, kan het eindpunt mee in deze tabel.",
             "> **First-aid contacts are not listed here.** The suite can estimate them, but "
             "the figure that estimate is calibrated on (about 150 in 35,000 at the Dam tot "
             "Damloop 2024) is an assumption by the author and not a count. The model returns "
             "that assumption by construction, so the output says no more than the assumption "
             "itself. Once the organisation or the GHOR supply the actual number of first-aid "
             "contacts, the endpoint can join this table."))
        A("")
        import re as _re0
        _jaar = set(_re0.findall(r"\b(?:19|20)\d{2}\b", str(start_time)))
        # [2026-12-18] op de expliciete ijkjaren, niet op elk jaartal in de bronregel:
        # die bevat ook een publicatiejaar (Stearns 2024 gaat over Falmouth 2012-2019),
        # waardoor EHE bij een simulatie in 2024 ten onrechte werd aangemerkt.
        def _ijkjaren(_r):
            _kj = _r.get("kalibratie_jaren")
            if _kj:
                return {str(_y) for _y in _kj}
            # Geen expliciete ijkjaren (zoals de EAC-regel): terug op de oude
            # heuristiek, die elk jaartal in de bronregel neemt.
            return set(_re0.findall(r"\b(?:19|20)\d{2}\b", str(_r.get("bron", ""))))
        _zelf = [_r["naam"] for _r in _rijen if _jaar & _ijkjaren(_r)]
        if _zelf:
            _lijst = (" en ".join(_zelf) if len(_zelf) <= 2 else ", ".join(_zelf[:-1]) + " en " + _zelf[-1])
            _list_en = (" and ".join(_zelf) if len(_zelf) <= 2 else ", ".join(_zelf[:-1]) + " and " + _zelf[-1])
            A(vt(f"> **Let op:** {_lijst} {'is' if len(_zelf) == 1 else 'zijn'} afgesteld op een evenement uit "
                 "hetzelfde jaar als deze simulatie. Onder de omstandigheden van die afstemming (starttijd, weer) "
                 "geeft het model het waargenomen aantal per constructie terug. Wijkt deze simulatie daarvan af, "
                 "bijvoorbeeld een andere starttijd, dan verschilt het getal, maar ook dan is de vergelijking met "
                 "het waargenomen aantal geen onafhankelijke toets van het model.",
                 f"> **Note:** {_list_en} {'is' if len(_zelf) == 1 else 'are'} calibrated on an event from the same "
                 "year as this simulation. Under the conditions of that calibration (start time, weather) the model "
                 "returns the observed number by construction. If this simulation differs, for example another "
                 "start time, the number differs, but even then the comparison with the observed number is no "
                 "independent test of the model."))
            A("")
        A(vt("*Dit zijn berekende modelverwachtingen, geen tellingen van werkelijke patiënten en geen medisch advies. "
             "De ruwe modeltellingen en andere vergelijkingsschattingen staan in de technische bijlage (B1).*",
             "*These are calculated model expectations, not counts of real patients and not medical advice. The "
             "raw model counts and other comparison estimates are in the technical appendix (B1).*"))
    else:
        A(vt("Niet beschikbaar voor deze run (geen gekalibreerde eindpunten in de resultaten).",
             "Not available for this run (no calibrated endpoints in the results)."))
    A("")
    # De ruwe tellingen: apart opgebouwd, later vooraan bijlage B1 ingevoegd.
    _ruw = []
    if bridge_summary and bridge_summary.get("n_simulations_used"):
        from uncertainty import fraction_interval
        _cb = criteria_betekenis()
        _n = int(bridge_summary["n_simulations_used"])
        _ruw.append(vt("**Ruwe modeltellingen.** Het model telt hoeveel gesimuleerde deelnemers over een vaste grens "
                       "gaan. Deze tellingen zijn niet afgesteld op waargenomen aantallen en vallen daarom meestal "
                       "10 tot 20 keer hoger uit dan het kerncijfer. Ze zijn bedoeld om het model te controleren en "
                       "scenario's te vergelijken, niet als verwachting.",
                       "**Raw model counts.** The model counts how many simulated participants cross a fixed limit. "
                       "These counts are not tuned to observed numbers and are therefore usually 10 to 20 times "
                       "higher than the key figure. They are meant for checking the model and comparing scenarios, "
                       "not as an expectation."))
        _ruw.append("")
        _ruw.append(vt("| Criterium | Wanneer telt het model iemand | Aantal | Percentage |",
                       "| Criterion | When the model counts someone | Number | Percentage |"))
        _ruw.append("|---|---|---|---|")
        for _k in ("ehs", "ehe"):
            _hits = int(bridge_summary.get(f"n_true_{_k}_hits", 0))
            _ruw.append(f"| {_cb[_k + '_naam']} | {_cb[_k + '_def']} | {_hits} / {duizend(_n)} | "
                        f"{pct_interval(fraction_interval(_hits, _n))} |")
        _ruw += ["", _cb["ehs_betekenis"], "", _cb["ehe_betekenis"], "", "*" + _cb["interval"] + "*", ""]
    A("---")
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 1. Gesimuleerd scenario", "## 1. Simulated scenario"))
    A("")
    A(f"| | |")
    A(f"|---|---|")
    A(vt(f"| Evenement | {event_name} |", f"| Event | {event_name} |"))
    # [2026-12-14] land en provincie erbij: 'Amsterdam' kan ook Amsterdam (NY, VS) zijn
    _plaats = meta['city'] + (f", {meta['admin1']}" if meta.get('admin1') else "") + \
        (f" ({meta['country_code']})" if meta.get('country_code') else "")
    A(vt(f"| Plaats | {_plaats} ({getal(meta['latitude'], 4)}; {getal(meta['longitude'], 4)}) |", f"| Location | {_plaats} ({getal(meta['latitude'], 4)}, {getal(meta['longitude'], 4)}) |"))
    A(vt(f"| Starttijd simulatie | {start_time} |", f"| Simulation start time | {start_time} |"))
    # [2026-10-14] Distance was missing from the report, and with
    # sample_pace=True the displayed duration was the user-entered value,
    # not the window actually simulated (run_hestia widens it to
    # PACE_MIN_PER_KM_CEILING * event_dist_km so the slowest runner fits).
    if event_dist_km:
        A(vt(f"| Afstand | {_g(event_dist_km)} km |", f"| Distance | {_g(event_dist_km)} km |"))
    _eff_hours = duration_hours
    if sample_pace and event_dist_km:
        _eff_hours = max(duration_hours, hestia.race_window_hours(event_dist_km))
    if abs(_eff_hours - duration_hours) > 1e-6:
        A(vt(f"| Duur simulatie | {getal(_eff_hours, 2)} uur (opgegeven {getal(duration_hours, 2)} uur; "
          f"verlengd zodat de langzaamste gesamplede deelnemer binnen het venster valt",
             f"| Simulation duration | {getal(_eff_hours, 2)} h (entered {getal(duration_hours, 2)} h; "
          f"extended so that the slowest sampled participant falls within the window")
          + (vt(f", plus ruimte voor vertragen tot de bezemwagen (×{_g(hestia.RACE_SWEEP_FACTOR)})", f", plus room for slowing down until the sweeper bus (×{_g(hestia.RACE_SWEEP_FACTOR)})")
             if hestia.RACE_DISTANCE_MODE else "") + ") |")
    else:
        A(vt(f"| Duur simulatie | {getal(duration_hours, 2)} uur |", f"| Simulation duration | {getal(duration_hours, 2)} h |"))
    A(vt(f"| Activiteit | {activity_description} |", f"| Activity | {activity_description} |"))
    # [2026-09] Previously absent from the report entirely: whether
    # sample_pace was used changes the collapse-risk/CVS-index/EHE
    # figures below by a factor of 2-10x on some metrics (confirmed this
    # session comparing Amsterdam 2024-09-22 with and without it), yet a
    # reader had no way to tell which mode produced a given report short
    # of comparing its numbers against other runs by hand. Made explicit.
    pace_note = (vt("ja: elke deelnemer heeft een eigen tempo en daarmee een eigen looptijd",
                    "Yes -- each participant has their own sampled pace/MET/"
                "exposure duration (see hestia_model.py's sample_recreational_"
                "pace_min_per_km(); TECHNICAL_REFERENCE.md \u00a74.6)")
                if sample_pace else
                vt("nee: alle deelnemers lopen hetzelfde tempo", "No -- all participants share the MET/duration above"))
    A(vt(f"| Eigen tempo per deelnemer | {pace_note} |", f"| Per-person pace/MET/duration (`sample_pace`) | {pace_note} |"))
    if population:   # [2026-11-02]
        A(vt("| Populatie | ", "| Population | ") + (vt("wandelaars (Vierdaagse-type: leeftijd, BMI en VO2max van "
                              "wandelaars, zie TECHNICAL_REFERENCE \u00a74.6.3)",
                                 "walkers (Vierdaagse type: age, BMI and VO2max of "
                              "walkers, see TECHNICAL_REFERENCE \u00a74.6.3)")
                              if str(population).lower().startswith("w") else
                              vt("recreatieve hardlopers", "recreational runners")) + " |")
    # [2026-10-14] With sample_pace the header MET above is nominal only;
    # show the distribution that was actually simulated.
    if results_df is not None and 'pct_vo2max' in getattr(results_df, 'columns', []):
        _pv = results_df['pct_vo2max'].astype(float)
        _met = results_df['implied_met_initial'].astype(float) if 'implied_met_initial' in results_df.columns else None
        _txt = (vt(f"mediaan {getal(_pv.median()*100, 0)}% (90% tussen {getal(_pv.quantile(.05)*100, 0)} en "
                f"{getal(_pv.quantile(.95)*100, 0)}%)",
                   f"median {getal(_pv.median()*100, 0)}% (P05-P95: {getal(_pv.quantile(.05)*100, 0)}-"
                f"{getal(_pv.quantile(.95)*100, 0)}%)"))
        if _met is not None:
            _txt += vt(f"; MET mediaan {getal(_met.median(), 1)} (90% tussen {getal(_met.quantile(.05), 1)} en {getal(_met.quantile(.95), 1)})", f"; MET median {getal(_met.median(), 1)} (P05-P95: {getal(_met.quantile(.05), 1)}-{getal(_met.quantile(.95), 1)})")
        A(vt(f"| Inspanning (% van de maximale zuurstofopname; MET) | {_txt} |", f"| Simulated intensity (% VO2max; MET) | {_txt} |"))
        if 'finish_time_h' in results_df.columns and (results_df['finish_time_h'] > 0).any():
            _ft = results_df['finish_time_h'].astype(float)
            def _hm(h):
                _m = int(round(h * 60))          # [2026-12-14] eerst afronden: voorkomt "1:60"
                return f"{_m // 60}:{_m % 60:02d}"
            _line = vt(f"mediaan {_hm(_ft.median())} (90% tussen {_hm(_ft.quantile(.05))} en {_hm(_ft.quantile(.95))})", f"median {_hm(_ft.median())} (P05-P95: {_hm(_ft.quantile(.05))}-{_hm(_ft.quantile(.95))})")
            if 'gender' in results_df.columns:
                _parts = []
                for _gs, _lab in (('male', vt('mannen', 'men')), ('female', vt('vrouwen', 'women'))):
                    _sub = _ft[results_df['gender'] == _gs]
                    if len(_sub):
                        _parts.append(f"{_lab} {_hm(_sub.median())}")
                if _parts:
                    _line += "; " + ", ".join(_parts)
            A(vt(f"| Gesimuleerde finishtijd (uu:mm) | {_line} |", f"| Simulated finish time (hh:mm) | {_line} |"))
    # [2026-10-15] Both shift MET, RPE and sweat response noticeably
    # (training_offset = training_factor x 5% of MET) but were not shown,
    # so two reports could not be compared on the same footing.
    if training_factor is not None or acclimatization_factor is not None:
        A(vt(f"| Training / gewenning aan hitte (0 = geen, 1 = volledig) | "
          f"{_fmt(training_factor, 2)} / {_fmt(acclimatization_factor, 2)} |",
             f"| Training / acclimatisation (factor 0-1) | "
          f"{_fmt(training_factor, 2)} / {_fmt(acclimatization_factor, 2)} |"))
    A(vt(f"| Aantal gesimuleerde deelnemers | {duizend(n_simulations)} |", f"| Number of simulated participants | {duizend(n_simulations)} |"))
    # [2026-12-14] eindpunt in gewone taal; bron, doel en intercept staan in bijlage B6
    A(vt(f"| Eindpunt voor sectie 5 (in het venster gekozen) | {_ep_naam(stats)} (voorlopig) |",
         f"| Collapse-risk endpoint used | {ep_label} ({ep_status}) |"))
    if documented_reference:
        A(vt(f"| Gedocumenteerd referentiecijfer voor dit evenement | {documented_reference} |", f"| Documented reference figure for this event | {documented_reference} |"))
    A("")

    # [2026-09] Circularity warning: some endpoints (hospitalisation,
    # first_aid) are calibrated directly FROM a specific real event's own
    # observed outcome (e.g. "GHOR Noord-Holland Noord, Dam tot Damloop
    # 2024" for the 50/35,000 hospitalisation rate). If THIS run simulates
    # that same event, comparing its collapse-risk output back against
    # that same observed rate is not an independent check -- the
    # intercept was fit to reproduce (an aggregate version of) exactly
    # that number by construction, so approximate agreement confirms the
    # fitting procedure worked, not that the model correctly predicted an
    # unseen outcome. Detected here by a shared 4-digit year between the
    # endpoint's source string and the simulated start_time, rather than
    # hardcoding "Dam tot Damloop 2024" specifically, so this also fires
    # correctly for any future self-referential endpoint added the same
    # way.
    import re as _re
    _source_years = set(_re.findall(r"\b(?:19|20)\d{2}\b", ep_source))
    _event_years = set(_re.findall(r"\b(?:19|20)\d{2}\b", str(start_time)))
    if _source_years and _event_years and (_source_years & _event_years):
        A(vt("> **Let op -- mogelijke circulariteit.** Het kalibratiedoel van "
          f"dit eindpunt komt uit *{ep_source}*, hetzelfde jaar als het "
          "hier gesimuleerde evenement. Als dit een simulatie van "
          "datzelfde evenement betreft, is een vergelijking tussen de "
          "hieronder berekende collapse-risicocijfers en dat "
          "kalibratiedoel geen onafhankelijke toets -- de intercept is "
          "juist zo vastgezet dat het (geaggregeerde) model dat getal "
          "benadert. Overeenkomst bevestigt dan dat de kalibratiestap "
          "werkte, niet dat het model een niet-eerder-geziene uitkomst "
          "correct heeft voorspeld.",
             "> **Note -- possible circularity.** The calibration target of "
          f"this endpoint comes from *{ep_source}*, the same year as the "
          "event simulated here. If this is a simulation of that same "
          "event, a comparison between the collapse-risk figures "
          "calculated below and that calibration target is not an "
          "independent test -- the intercept was set precisely so that the "
          "(aggregated) model approaches that number. Agreement then "
          "confirms that the calibration step worked, not that the model "
          "correctly predicted an outcome it had not seen."))
        A("")

    # ------------------------------------------------------------------ #
    A(vt("## 2. Weer tijdens het evenement", "## 2. Weather during the event"))
    A("")
    if interp_data:
        def _stat_row(label, key, unit, precision=1):
            vals = [e.get(key) for e in interp_data if e.get(key) is not None]
            if not vals:
                return   # [2026-12-14] rij zonder gegevens weggelaten (was: drie keer n.b.)
            A(f"| {label} | {getal(min(vals), precision)}{unit} | "
              f"{getal(sum(vals)/len(vals), precision)}{unit} | {getal(max(vals), precision)}{unit} |")
        A(vt("| Grootheid | Minimum | Gemiddelde | Maximum |", "| Quantity | Minimum | Mean | Maximum |"))
        A("|---|---|---|---|")
        _stat_row(vt("Luchttemperatuur, buiten de stad", "Air temperature, outside the city"), "temp_rural", " °C")
        _stat_row(vt("Luchttemperatuur, in de stad (met warmte-eiland)", "Air temperature, in the city (with heat island)"), "temp", " °C")
        _stat_row(vt("Relatieve luchtvochtigheid", "Relative humidity"), "rh", "%", 0)
        _stat_row(vt("Windsnelheid", "Wind speed"), "wind", " m/s", 1)
        _stat_row(vt("Globetemperatuur, buiten de stad", "Globe temperature, outside the city"), "globe_temp_rural", " °C")
        _stat_row(vt("Globetemperatuur (zon en straling), in de stad", "Globe temperature (sun and radiation), in the city"), "globe_temp", " °C")
        _stat_row(vt("Stralingstemperatuur (MRT), buiten de stad", "Radiant temperature (MRT), outside the city"), "mrt_rural", " °C")
        _stat_row(vt("Stralingstemperatuur (MRT), in de stad", "Radiant temperature (MRT), in the city"), "mrt", " °C")
        _stat_row(vt("WBGT, buiten de stad", "WBGT, outside the city"), "wbgt_rural", " °C")
        _stat_row(vt("WBGT (hitte-index voor sport), in de stad", "WBGT (heat index for sport), in the city"), "wbgt_precomputed", " °C")
        _stat_row(vt("UTCI, buiten de stad", "UTCI, outside the city"), "utci_rural", " °C")
        _stat_row(vt("UTCI (gevoelstemperatuur), in de stad", "UTCI (feels-like temperature), in the city"), "utci_precomputed", " °C")
        A("")
        A(vt(f"Gebaseerd op {len(interp_data)} geïnterpoleerde tijdstappen over de volledige "
          f"gesimuleerde periode ({start_time}, {getal(_eff_hours, 2)} uur). De simulatie gebruikt de "
          f"waarden in de stad. Grootheden die de weerbron niet meegaf, zijn weggelaten.",
             f"Based on {len(interp_data)} interpolated time steps over the full "
          f"simulated period ({start_time}, {getal(_eff_hours, 2)} h). The simulation uses the "
          f"values in the city. Quantities the weather source did not provide are left out."))
    else:
        A(vt("Niet beschikbaar voor deze run (geen weerdata meegegeven aan generate_report()).", "Not available for this run (no weather data passed to generate_report())."))
    A("")

    # ------------------------------------------------------------------ #
    # [2026-10-14] Was "aan het einde van de gesimuleerde periode": with
    # sample_pace=True the final timestep only contains the slowest
    # runners still on course, so those values described a small,
    # unrepresentative subgroup. Now: each participant's own PEAK value
    # (finish-independent), from the per-participant export.
    A(vt("## 3. Lichaamstemperatuur en inspanning (per deelnemer de eigen hoogste waarde)", "## 3. Body temperature and exertion (each participant's own highest value)"))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    _has_df = results_df is not None and 'max_t_rect' in getattr(results_df, 'columns', [])
    if _has_df:
        _pk = results_df['max_t_rect'].astype(float)
        A(vt(f"| Hoogste kerntemperatuur tijdens de loop, gemiddeld | {getal(_pk.mean(), 1)} °C |", f"| Highest core temperature during the run, mean | {getal(_pk.mean(), 1)} °C |"))
        A(vt(f"| Hoogste kerntemperatuur, 90% van de deelnemers tussen | {getal(_pk.quantile(.05), 1)} en {getal(_pk.quantile(.95), 1)} °C |", f"| Highest core temperature, 90% of participants between | {getal(_pk.quantile(.05), 1)} and {getal(_pk.quantile(.95), 1)} °C |"))
        A(vt(f"| Hoogste kerntemperatuur, de warmste 2,5% boven | {getal(_pk.quantile(.975), 1)} °C |", f"| Highest core temperature, the hottest 2.5% above | {getal(_pk.quantile(.975), 1)} °C |"))
        A(vt(f"| Hoogste kerntemperatuur, de warmste 1% boven | {getal(_pk.quantile(.99), 1)} °C |", f"| Highest core temperature, the hottest 1% above | {getal(_pk.quantile(.99), 1)} °C |"))
        if 'max_t_rect_incl_postfinish' in results_df.columns:
            _pk2 = results_df['max_t_rect_incl_postfinish'].astype(float)
            A(vt(f"| Idem, inclusief 30 min na de finish: gemiddeld / warmste 1% boven | "
              f"{getal(_pk2.mean(), 1)} / {getal(_pk2.quantile(.99), 1)} °C |",
                 f"| Peak T_rect incl. 30 min after the finish, mean / P99 | "
              f"{getal(_pk2.mean(), 2)} / {getal(_pk2.quantile(.99), 2)} °C |"))
        if 'max_rpe' in results_df.columns:
            A(vt(f"| Hoogste ervaren inspanning (Borg-schaal 6–20; 17 = zeer zwaar), gemiddeld | {getal(results_df['max_rpe'].astype(float).mean(), 1)} |", f"| Peak perceived exertion (RPE, Borg 6-20), mean | {getal(results_df['max_rpe'].astype(float).mean(), 1)} |"))
        if 'pacing_reductie_pct' in results_df.columns:
            _pr = results_df['pacing_reductie_pct'].astype(float)
            A(vt(f"| Vertraging door de hitte (tempo-aanpassing), mediaan / de 5% die het meest vertraagt | "
              f"{getal(_pr.median(), 1)}% / {getal(_pr.quantile(.95), 1)}% |",
                 f"| Pace adjustment by the pacing control loop (max. MET reduction), median / P95 | "
              f"{getal(_pr.median(), 1)}% / {getal(_pr.quantile(.95), 1)}% |"))
    else:
        A(vt(f"| Gemiddelde kern-temperatuur (T_rect), laatste tijdstap | {_fmt(stats.get('mean_t_rect'), 2, ' °C')} |", f"| Mean core temperature (T_rect), last time step | {_fmt(stats.get('mean_t_rect'), 2, ' °C')} |"))
    # [2026-12-15] rij 'gestopt wegens uitputting' verwijderd (besluit auteur): het stopmodel kan bij
    # trainingsfactor > ~0,17 niet afgaan (Borg-maximum 20*(1-0,15*tf) < drempel 19,5), dus het getal misleidt.
    # [2026-10-14] 'percent_ehbo' never existed in stats (always "n.b."),
    # while plot 1 showed a "% First Aid" curve up to ~80%. That curve is
    # hestia_model's broad screening flag (T_rect>=40.5 OR water loss>=2%
    # OR RPE>=17), NOT a first-aid prediction. Reported under its real name.
    _fa = stats.get('percent_first_aid')
    _fa_max = (float(np.nanmax(np.asarray(_fa, dtype=float)))
               if _fa is not None and np.size(_fa) and not np.all(np.isnan(np.asarray(_fa, dtype=float)))
               else None)
    A(vt(f"| Ruime screeningsvlag (kern ≥ 40,5 °C óf vochtverlies ≥ 2% óf inspanning ≥ 17), hoogste aandeel van wie nog loopt | "
      f"{_fmt(_fa_max, 1, '%')} |",
         f"| Screening flag (T_rect≥40.5°C or fluid loss≥2% or RPE≥17), highest share of participants still active | "
      f"{_fmt(_fa_max, 1, '%')} |"))
    # [2026-11-26] Same flag at the end of each participant's run (what the
    # population window shows), so window and report show the same pair.
    if bridge_summary and bridge_summary.get("pct_first_aid") is not None:
        A(vt(f"| Ruime screeningsvlag aan het eind van de eigen loop | "
             f"{_fmt(bridge_summary.get('pct_first_aid'), 1, '%')} |",
             f"| Screening flag at the end of the run (last time step per participant) | "
             f"{_fmt(bridge_summary.get('pct_first_aid'), 1, '%')} |"))
    A(vt(f"| Op enig moment in een toestand die niet vol te houden is | {_fmt(stats.get('percent_unliveable'), 1, '%')} |", f"| % participants in a physiologically unsustainable state | {_fmt(stats.get('percent_unliveable'), 1, '%')} |"))
    A("")
    A(vt("De screeningsvlag is een bewust ruime signaleringsgrens, geen voorspelling "
      "van EHBO-contacten; een vochtverlies van 2% komt bij een lange inspanning "
      "bij een groot deel van de deelnemers voor.",
         "The screening flag is a deliberately wide signalling limit, not a prediction "
      "of first-aid contacts; a fluid loss of 2% occurs in a large share of participants "
      "during a long exertion."))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 4. Hart en bloedsomloop", "## 4. Heart and circulation"))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    A(vt(f"| Hart boven 90% van zijn maximale pompvermogen | {_fmt(stats.get('pct_cvs_above_90'), 1, '%')} |", f"| % participants with CVS index (CO/CO_max) > 90% | {_fmt(stats.get('pct_cvs_above_90'), 1, '%')} |"))
    A(vt(f"| Krappe hartreserve (minder dan 2 L/min extra) | {_fmt(stats.get('pct_decompensation'), 1, '%')} |", f"| % participants at risk of decompensation (CO_reserve < 2.0 L/min) | {_fmt(stats.get('pct_decompensation'), 1, '%')} |"))
    A(vt(f"| Laagste hartreserve, mediaan | {_fmt(stats.get('co_reserve_min_p50'), 2, ' L/min')} |", f"| Minimum CO_reserve, median (P50) | {_fmt(stats.get('co_reserve_min_p50'), 2, ' L/min')} |"))
    A(vt(f"| Laagste hartreserve, de 5% laagste onder | {_fmt(stats.get('co_reserve_min_p05'), 2, ' L/min')} |", f"| Minimum CO_reserve, P05 | {_fmt(stats.get('co_reserve_min_p05'), 2, ' L/min')} |"))
    A(vt(f"| Hoogste hartslag, mediaan | {_fmt(stats.get('hr_peak_p50'), 0, ' slagen/min')} |", f"| Peak heart rate, median (P50) | {_fmt(stats.get('hr_peak_p50'), 0, ' bpm')} |"))
    A(vt(f"| Hoogste hartslag, de 5% hoogste boven | {_fmt(stats.get('hr_peak_p95'), 0, ' slagen/min')} |", f"| Peak heart rate, P95 | {_fmt(stats.get('hr_peak_p95'), 0, ' bpm')} |"))
    A("")
    A(vt("De hartreserve is hoeveel bloed het hart per minuut nog extra kan rondpompen. Spieren, huid (om warmte "
         "kwijt te raken) en organen vragen allemaal bloed; bij hard lopen in de warmte raakt de reserve op. Een "
         "krappe reserve is bij hard lopen normaal; samen met een hete kern op hetzelfde moment is het een teken "
         "dat het lichaam zijn warmte niet meer kwijt kan.",
         "The cardiac reserve is how much more blood the heart can pump per minute. Muscles, skin (to lose heat) "
         "and organs all ask for blood; when running hard in the heat the reserve runs out. A tight reserve is "
         "normal when running hard; together with a hot core at the same moment it is a sign that the body can "
         "no longer lose its heat."))
    A("")

    # ------------------------------------------------------------------ #
    _kort = _ep_kort(stats)              # [2026-12-15] 'een hitteberoerte'
    _kort_z = _kort.split(" ", 1)[-1]    # zonder lidwoord: 'hitteberoerte'
    A(vt(f"## 5. Berekende kans op {_kort_z}, per deelnemer (gekalibreerd model)",
         "## 5. Collapse risk in detail (calibrated model)"))
    A("")
    # [2026-10-17] Make explicit that this is a model quantity, not a
    # diagnosis (external review 2026-10-17, point 4.1).
    A(vt(f"Deze sectie gaat over één uitkomst: **de kans dat een deelnemer {_kort} krijgt**. Het kerncijfer "
      f"vooraan telt die kansen bij elkaar op; hier staat hoe ze over de deelnemers verdeeld zijn. "
      f"Wie zwaar belast is, heeft een hogere kans dan de rest, en dat verschil is groot.\n\n"
      f"Het is een **berekende modelkans**, geen klinische diagnose. "
      "Ze volgt uit de kerntemperatuur, de hartreserve en het vochtverlies van "
      "elke gesimuleerde deelnemer, en is zo afgesteld dat het model onder de "
      "omstandigheden van het referentie-evenement het daar waargenomen aantal geeft. "
      "De drempelcriteria in bijlage B1 en B2 zijn screeningscriteria, ook geen diagnose.",
         "The collapse probability is a **calculated model probability**, not a clinical diagnosis. "
      "It follows from core temperature, cardiovascular reserve and fluid loss of "
      "each simulated participant, with an intercept calibrated so that "
      "the mean under the reference conditions equals the "
      "observed number of cases of the chosen endpoint (see section 1). "
      "The expectations per endpoint are in the key figure; below is the distribution over the participants "
      "for the endpoint chosen in the window. The threshold criteria in appendix B1 and B2 are screening "
      "criteria, not a diagnosis either."))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    # [2026-10-25] Rounded to 2 significant digits, with the calibration band.
    _lo, _hi = stats.get('p_collapse_mean_lo'), stats.get('p_collapse_mean_hi')
    A(vt(f"| Gemiddelde kans op {_kort} | {_sig_band(stats.get('p_collapse_mean'), _lo, _hi, 1.0, ' %')} |", f"| Mean individual collapse probability | {_sig_band(stats.get('p_collapse_mean'), _lo, _hi, 1.0, ' %')} |"))
    A(vt(f"| Kans op {_kort}: 95% van de deelnemers lager dan | {_sig(stats.get('p_collapse_p95'))} % |", f"| Collapse probability, P95 | {_sig(stats.get('p_collapse_p95'))} % |"))
    A(vt(f"| Deelnemers met een kans boven 50% op {_kort} | {_fmt(stats.get('pct_high_collapse_risk'), 1, '%')} |", f"| % participants with individual collapse probability > 50% | {_fmt(stats.get('pct_high_collapse_risk'), 1, '%')} |"))
    A(vt(f"| Verwacht aantal gevallen van {_kort_z} per 1.000 deelnemers | {_sig_band(stats.get('p_collapse_mean'), _lo, _hi, 10.0)} |", f"| Expected number per 1,000 participants | {_sig_band(stats.get('p_collapse_mean'), _lo, _hi, 10.0)} |"))
    A("")
    A(vt(f"Een kans van bijvoorbeeld 0,2% betekent: op 1.000 zulke deelnemers verwacht het model twee gevallen "
      f"van {_kort_z}. Voor één persoon zegt het getal weinig; over een heel deelnemersveld wel.",
         f"A probability of, say, 0.2% means: in 1,000 such participants the model expects two cases. For one "
         f"person the number says little; across a whole field it does."))
    A("")
    A(vt(f"Gekozen eindpunt: {_ep_naam(stats)}. Deze absolute getallen zijn onzeker: elk eindpunt is gekalibreerd op één "
      "referentie-evenement. Gebruik ze vooral om scenario's onderling te "
      "vergelijken (dag tegen dag, starttijd tegen starttijd).",
         f"Chosen endpoint: {ep_label}. These absolute numbers are uncertain: each endpoint is calibrated on one "
      "reference event. Use them mainly to compare scenarios with each other "
      "(day against day, start time against start time)."))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 6. Post-finish uitkomsten (30 minuten na de finish)", "## 6. Post-finish outcomes (30 minutes after the finish)"))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    A(vt(f"| % deelnemers dat de conjunctieve grens (T_rect>40,5°C ÉN hartreserve op, ≤ 0,05 L/min) bereikt in de 30 minuten na de finish | {_fmt(stats.get('pct_ehs_postfinish'), 2, '%')} |", f"| % participants reaching the conjunctive limit (T_rect>40.5°C AND cardiac reserve used up, ≤ 0.05 L/min) in the 30 minutes after the finish | {_fmt(stats.get('pct_ehs_postfinish'), 2, '%')} |"))
    # [2026-10-20 late] EAC-staan; above WBGT 28 degC no number, only "zeer hoog".
    if stats.get('eac_buiten_bereik'):
        _eac = (vt(f"zeer hoog (WBGT {_fmt(stats.get('wbgt_race_max_p50'), 1)} °C; boven 28 °C "
                f"bestaan geen praktijkgegevens, daarom geen getal)",
                   f"very high (WBGT {_fmt(stats.get('wbgt_race_max_p50'), 1)} °C; above 28 °C "
                f"there are no field data, so no number)"))
    else:
        _eac = _sig(stats.get('eac_per_1000'))
        if _eac != NB:
            _eac += vt(" (voorlopig: gekalibreerd op één referentiepunt, Dam tot Dam / Naidoo 2022; niet gevalideerd)", " (provisional: calibrated on one reference point, Dam tot Dam / Naidoo 2022; not validated)")
    A(vt(f"| EAC-kans (model): collaps bij staan na de finish, verwacht per 1.000 deelnemers | {_eac} |", f"| EAC probability (model): collapse when standing after the finish, expected per 1,000 participants | {_eac} |"))
    if bridge_summary and bridge_summary.get("n_true_eac_hits") is not None:
        A(vt(f"| EAC-criterium (telling): hartreserve onder nul in de nafase, deelnemers | "
             f"{bridge_summary['n_true_eac_hits']} / {duizend(n_simulations)} |",
             f"| EAC criterion (count): cardiac reserve below zero after the finish, participants | "
             f"{bridge_summary['n_true_eac_hits']} / {duizend(n_simulations)} |"))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 7. Temperatuurdosis en thermisch-kritische grens", "## 7. Temperature dose and thermally critical limit"))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    A(vt(f"| % deelnemers boven Roberts' klinische drempel (AUC_klinisch > 60 °C·min) | {_fmt(stats.get('pct_roberts_kritiek'), 2, '%')} |", f"| % participants above Roberts' clinical threshold (AUC_clinical > 60 °C·min) | {_fmt(stats.get('pct_roberts_kritiek'), 2, '%')} |"))
    A(vt(f"| AUC_klinisch, mediaan (P50) | {_fmt(stats.get('auc_klinisch_p50'), 2, ' °C·min')} |", f"| AUC_clinical, median (P50) | {_fmt(stats.get('auc_klinisch_p50'), 2, ' °C·min')} |"))
    A(vt(f"| AUC_klinisch, P95 | {_fmt(stats.get('auc_klinisch_p95'), 2, ' °C·min')} |", f"| AUC_clinical, P95 | {_fmt(stats.get('auc_klinisch_p95'), 2, ' °C·min')} |"))
    A(vt(f"| % deelnemers boven thermisch-kritische grens (piek T_rect > 42,0°C, los van CO_reserve) | "
      f"{_fmt(stats.get('pct_thermal_only_critical'), 2, '%')} |",
         f"| % participants above the thermally critical limit (peak T_rect > 42.0°C, regardless of CO_reserve) | "
      f"{_fmt(stats.get('pct_thermal_only_critical'), 2, '%')} |"))
    A("")
    A(vt("De laatste regel hierboven staat los van het "
      "EHS-criterium (sectie 11; dat vereist een opgebruikte hartreserve naast T_rect ≥ 40,5°C). "
      "Bij piek-kerntemperatuur boven ~42°C kan directe thermische celschade "
      "aan hersenweefsel optreden ongeacht cardiovasculaire status (Hubbard: "
      "humane kritieke-temperatuurgrens 41,6-42,0°C; Gähwiler et al. 1972: "
      "onomkeerbare neuronale schade vanaf 42-43°C) -- een tweede, van "
      "CO_reserve onafhankelijk pad naar CZS-uitval.",
         "The last row above is separate from the conjunctive clinical "
      "EHS criterion (section 11; it requires a used-up cardiac reserve as well as T_rect ≥ 40.5°C). "
      "At a peak core temperature above ~42°C, direct thermal cell damage "
      "to brain tissue can occur regardless of cardiovascular status (Hubbard: "
      "human critical temperature limit 41.6-42.0°C; Gähwiler et al. 1972: "
      "irreversible neuronal damage from 42-43°C) -- a second path to CNS "
      "failure, independent of CO_reserve."))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 8. Kwetsbare-staartgroep (top 2,5% naar piek T_rect)", "## 8. Vulnerable tail group (top 2.5% by peak T_rect)"))
    A("")
    A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
    A("|---|---|")
    A(vt(f"| Aantal deelnemers in deze groep | {stats.get('vulnerable_tail_n', 'n.b.')} |", f"| Number of participants in this group | {stats.get('vulnerable_tail_n', 'n/a')} |"))
    A(vt(f"| Gemiddelde leeftijd in deze groep | {_fmt(stats.get('vulnerable_tail_age_mean'), 1, ' jaar')} |", f"| Mean age in this group | {_fmt(stats.get('vulnerable_tail_age_mean'), 1, ' years')} |"))
    # [2026-10-14] Was _fmt(stats['vulnerable_tail_mean_t_rect']): that is
    # a TIME SERIES whose last value is NaN once the whole tail group has
    # finished -> always "n.b.". Now the mean of each member's own peak.
    _tail_peak = None
    if (results_df is not None and 'vulnerable_tail_top_2_5pct' in results_df.columns
            and 'max_t_rect' in results_df.columns):
        _sel = results_df['vulnerable_tail_top_2_5pct'] == 1
        if _sel.any():
            _tail_peak = float(results_df.loc[_sel, 'max_t_rect'].astype(float).mean())
    A(vt(f"| Gemiddelde piek T_rect in deze groep | {_fmt(_tail_peak, 2, ' °C')} |", f"| Mean peak T_rect in this group | {_fmt(_tail_peak, 2, ' °C')} |"))
    A(vt(f"| Minimale CO_reserve, mediaan, in deze groep | {_fmt(stats.get('vulnerable_tail_co_reserve_min_p50'), 2, ' L/min')} |", f"| Minimum CO_reserve, median, in this group | {_fmt(stats.get('vulnerable_tail_co_reserve_min_p50'), 2, ' L/min')} |"))
    # [2026-10-16] Row "% NSAID-gebruik in deze groep" removed: NSAID has no
    # thermal effect in the model (K_P_NSAID_FACTOR = 1.0), so the share in a
    # 2.5% group is pure sampling noise (12-44% across 20 seeds at n=1000).
    A("")

    # ------------------------------------------------------------------ #
    # [2026-09-27, gevonden via onderzoek met de auteur] collapse-kans, EHE en
    # het klinisch criterium zijn stuk voor stuk gebouwd rond een CONJUNCTIE
    # (thermisch EN cardiovasculair moeten allebei over hun grens gaan) of
    # een GEWOGEN SOM daarvan. Een deelnemer die op precies één van de twee
    # assen extreem scoort, maar op de andere normaal blijft, kan daardoor
    # onopvallend blijven in alle drie die cijfers -- empirisch bevestigd
    # met een deelnemer op het 99,8e T_rect-percentiel wiens collapse-kans
    # toch op een onopvallend 78e percentiel uitkwam. Deze sectie toont die
    # groep apart, puur op basis van twee al-bestaande, continue kolommen
    # (max_t_rect, cvr_cvs_index_max) -- geen nieuwe berekening. Dit is
    # een DIAGNOSTISCHE lijst, geen aanbeveling en geen aanvullend
    # risico-oordeel: of dit klinisch relevant is, is een vraag voor een
    # arts, niet voor dit model.
    EENZIJDIG_EXTREEM_PERCENTIEL = 97.5
    heeft_kolommen = all(c in results_df.columns for c in
                          ['thermisch_percentiel', 'cardiovasculair_percentiel',
                           'gemist_door_bestaande_criteria'])
    A(vt(f"## 9. Eenzijdig-extreme profielen (niet gevangen door bestaande criteria)", f"## 9. One-sided extreme profiles (not caught by existing criteria)"))
    A("")
    A(vt(f"Deelnemers die op minstens één van de twee onderliggende, continue "
      f"assen (piek-T_rect of cvs_index_max) op of boven het "
      f"{_g(EENZIJDIG_EXTREEM_PERCENTIEL)}e percentiel van déze run zitten, "
      f"maar niet al worden gesignaleerd door het EHE- of EHS-"
      f"criterium (die vereisen dat T_rect ÉN CO_reserve allebei over hun "
      f"grens gaan). Dit is een diagnostische aanvulling, geen apart "
      f"risicocijfer -- zie sectie 11 voor de bestaande (conjunctieve) "
      f"criteria.",
         f"Participants who are at or above the "
      f"{_g(EENZIJDIG_EXTREEM_PERCENTIEL)}th percentile of this run on at least one of the two "
      f"underlying continuous axes (peak T_rect or cvs_index_max), "
      f"but are not already flagged by the EHE or clinical "
      f"criterion (which require T_rect AND CO_reserve both to cross their "
      f"limit). This is a diagnostic addition, not a separate "
      f"risk figure -- see section 11 for the existing (conjunctive) "
      f"criteria."))
    A("")
    if heeft_kolommen:
        n_gemist = int(results_df['gemist_door_bestaande_criteria'].sum())
        A(vt(f"| Grootheid | Waarde |", f"| Quantity | Value |"))
        A(f"|---|---|")
        A(vt(f"| Drempel voor 'eenzijdig extreem' | {_g(EENZIJDIG_EXTREEM_PERCENTIEL)}e percentiel |", f"| Threshold for 'one-sided extreme' | {_g(EENZIJDIG_EXTREEM_PERCENTIEL)}th percentile |"))
        A(vt(f"| Aantal eenzijdig extreem, totaal | {int(results_df['eenzijdig_extreem'].sum())} |", f"| Number one-sided extreme, total | {int(results_df['eenzijdig_extreem'].sum())} |"))
        A(vt(f"| Waarvan niet al gevangen door EHE/klinisch | {n_gemist} |", f"| Of which not already caught by EHE/clinical | {n_gemist} |"))
        A("")
        if n_gemist > 0:
            gemist_df = results_df[results_df['gemist_door_bestaande_criteria'] == 1].sort_values(
                'thermisch_percentiel', ascending=False)
            A(vt("| Deelnemer-ID | Piek T_rect (°C) | Min. CO_reserve (L/min) | "
              "Thermisch percentiel | Cardiovasculair percentiel |",
                 "| Participant ID | Peak T_rect (°C) | Min. CO_reserve (L/min) | "
              "Thermal percentile | Cardiovascular percentile |"))
            A("|---|---|---|---|---|")
            for _, r in gemist_df.head(30).iterrows():
                A(f"| {int(r['participant_id'])} | {getal(r['max_t_rect'], 2)} | "
                  f"{getal(r['cvr_co_reserve_min'], 2)} | {getal(r['thermisch_percentiel'], 1)} | "
                  f"{getal(r['cardiovasculair_percentiel'], 1)} |")
            if n_gemist > 30:
                A(f"")
                A(vt(f"*(eerste 30 van {n_gemist} getoond, gesorteerd op thermisch percentiel; "
                  f"volledige lijst in de Excel-export.)*",
                     f"*(first 30 of {n_gemist} shown, sorted by thermal percentile; "
                  f"full list in the Excel export.)*"))
    else:
        A(vt("*(Deze kolommen zijn niet aanwezig in deze run -- vereist een "
          "suite-versie van 2026-09-27 of later.)*",
             "*(These columns are not present in this run -- requires a "
          "suite version of 2026-09-27 or later.)*"))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 10. Herkomst en status van dit model", "## 10. Provenance and status of this model"))
    A("")
    A(vt("Stand van zaken van het model op het moment van deze run "
      "(HESTIA-PYROX suite):",
         "State of the model at the time of this run "
      "(HESTIA-PYROX suite):"))
    A("")
    A(vt("- De cardiovasculaire respons (CO_max, CO_demand, HR) is berekend "
      "volgens Lloyd et al. (2022, J Appl Physiol 133:247-261), Eq. 12-31.",
         "- The cardiovascular response (CO_max, CO_demand, HR) is calculated "
      "following Lloyd et al. (2022, J Appl Physiol 133:247-261), Eq. 12-31."))
    A(vt("- De kernlichaamstemperatuur is berekend met het JOS-3-model "
      "(Takahashi et al. 2021).",
         "- The core body temperature is calculated with the JOS-3 model "
      "(Takahashi et al. 2021)."))
    A(vt(f"- Gekozen eindpunt: '{ep_label}', status '{ep_status}'; kalibratiedoel "
      + (f"{getal(ep_pobs*10000, 2)} per 10.000 " if ep_pobs is not None else "")
      + f"({ep_source}); gekalibreerd intercept {_fmt(intercept, 6)} "
      f"(zie COLLAPSE_ENDPOINTS in hestia_model.py voor de volledige "
      f"kalibratiegeschiedenis en -steekproefgrootte van dit eindpunt).",
         f"- The collapse-risk intercept for the endpoint used "
      f"('{ep_label}') has the status '{ep_status}' "
      f"(see COLLAPSE_ENDPOINTS in hestia_model.py for the full "
      f"calibration history and sample size of this endpoint)."))
    A(vt("- Windrichting wordt niet gemeten in de brondata; de relatieve wind "
      "die een deelnemer ondervindt (eigen voortbewegingssnelheid "
      "gecombineerd met omgevingswind) wordt per deelnemer met een "
      "willekeurige hoek gesimuleerd.",
         "- Wind direction is not measured in the source data; the relative wind "
      "a participant experiences (own speed of movement "
      "combined with ambient wind) is simulated per participant with a "
      "random angle."))
    A(vt(f"- Deze run gebruikte {duizend(n_simulations)} gesimuleerde deelnemers.", f"- This run used {duizend(n_simulations)} simulated participants."))
    A("")

    # ------------------------------------------------------------------ #
    A(vt("## 11. Details van het EHS- en EHE-criterium; Falmouth- en dosis-respons-EHS ter vergelijking", "## 11. Details of the EHS and EHE criteria; Falmouth and dose–response EHS for comparison"))
    A("")
    if bridge_summary is None:
        A(vt("Deze laag was niet beschikbaar voor deze run (geen `bridge_summary` "
          "meegegeven aan `generate_report()` -- vereist een aanroep van "
          "`hestia_bridge._summarize_results(all_results)` op dezelfde "
          "`all_results` als deze run).",
             "This layer was not available for this run (no `bridge_summary` "
          "passed to `generate_report()` -- requires a call of "
          "`hestia_bridge._summarize_results(all_results)` on the same "
          "`all_results` as this run)."))
        A("")
    else:
        A(vt("| Grootheid | Waarde |", "| Quantity | Value |"))
        A("|---|---|")
        A(vt(f"| Falmouth-EHS (epidemiologisch, temperatuur-alleen; DeMartini et al. 2014), per 1.000 | "
          f"{_sig(bridge_summary.get('falmouth_ehs_per_1000'))} |",
             f"| Falmouth EHS (epidemiological, temperature only; DeMartini et al. 2014), per 1,000 | "
          f"{_sig(bridge_summary.get('falmouth_ehs_per_1000'))} |"))
        # [2026-11-26] dose-response EHS, as the population window shows it
        try:
            from uncertainty import ehs_interval
            _ei = ehs_interval(bridge_summary.get("cumulative_doses_all") or [],
                               bridge_summary.get("mean_t_air_used_for_falmouth"))
        except Exception:
            _ei = {"error": "n/a"}
        if "error" not in _ei:
            A(vt(f"| Dosis-respons-EHS, per 1.000 (bereik: ondergrens van de onzekerheid, geen 95%-betrouwbaarheidsinterval) | "
                 f"{getal(_ei['point_per_1000'], 2)} ({getal(_ei['lo_per_1000'], 2)}–{getal(_ei['hi_per_1000'], 2)}) |",
                 f"| Dose–response EHS, per 1,000 (range: lower bound on the uncertainty, not a 95% confidence interval) | "
                 f"{getal(_ei['point_per_1000'], 2)} ({getal(_ei['lo_per_1000'], 2)}–{getal(_ei['hi_per_1000'], 2)}) |"))
        n_ehe = bridge_summary.get('n_true_ehe_hits')
        n_ehs = bridge_summary.get('n_true_ehs_hits')
        A(vt(f"| EHE-criterium (T_rect>39,5°C ÉN hartreserve ≤ 0,05 L/min, tijdens de loop), % deelnemers | "
          f"{_fmt(bridge_summary.get('pct_true_ehe_criterion'), 2, '%')} "
          f"({n_ehe if n_ehe is not None else '?'}/{duizend(n_simulations)}) |",
             f"| EHE criterion (T_rect>39.5°C AND cardiac reserve ≤ 0.05 L/min, during the run), % participants | "
          f"{_fmt(bridge_summary.get('pct_true_ehe_criterion'), 2, '%')} "
          f"({n_ehe if n_ehe is not None else '?'}/{duizend(n_simulations)}) |"))
        A(vt(f"| EHS-criterium (T_rect≥40,5°C ÉN hartreserve ≤ 0,05 L/min, loop + 30 min na de finish), % deelnemers | "
          f"{_fmt(bridge_summary.get('pct_true_ehs_criterion'), 2, '%')} "
          f"({n_ehs if n_ehs is not None else '?'}/{duizend(n_simulations)}) |",
             f"| EHS criterion (T_rect≥40.5°C AND cardiac reserve ≤ 0.05 L/min, run + 30 min after the finish), % participants | "
          f"{_fmt(bridge_summary.get('pct_true_ehs_criterion'), 2, '%')} "
          f"({n_ehs if n_ehs is not None else '?'}/{duizend(n_simulations)}) |"))
        A("")
        # [2026-10-14] Definitions made explicit: both criteria require the
        # two conditions at the SAME moment; EHE counts the race only, the
        # clinical criterion the race plus the 10-min post-finish window.
        A(vt("Beide criteria vereisen dat de twee voorwaarden op hetzelfde moment "
          "gelden. Het EHE-criterium telt alleen de race; het EHS-"
          "criterium telt de race én de 30 minuten na de finish.",
             "Both criteria require the two conditions to hold at the same "
          "moment. The EHE criterion counts only the race; the EHS "
          "criterion counts the race and the 30 minutes after the finish."))
        A("")
        if not n_ehe or not n_ehs:
            A(vt("Een uitkomst van 0% op een van beide criteria hierboven betekent niet "
              "vanzelfsprekend dat de drempel ver weg was -- zie de marge-analyse "
              "hieronder, gebaseerd op dezelfde onderliggende steekproefmomenten "
              "(T_rect, CO_reserve), voor hoe dichtbij het daadwerkelijk kwam. "
              "Omdat een conjunctief criterium BEIDE grenzen tegelijk vereist, is "
              "de bepalende marge steeds de as die als laatst zou sluiten, niet "
              "een van beide assen los.",
                 "An outcome of 0% on either criterion above does not "
              "necessarily mean that the threshold was far away -- see the margin analysis "
              "below, based on the same underlying sample moments "
              "(T_rect, CO_reserve), for how close it actually came. "
              "Because a conjunctive criterion requires BOTH limits at the same time, "
              "the deciding margin is always the axis that would close last, not "
              "either axis on its own."))
        else:
            A(vt("De marge-analyse hieronder laat zien hoe de onderliggende "
              "steekproefmomenten (T_rect, CO_reserve) zich tot beide drempels "
              "verhouden.",
                 "The margin analysis below shows how the underlying "
              "sample moments (T_rect, CO_reserve) relate to both "
              "thresholds."))
        A("")
        pairs = bridge_summary.get('t_rect_co_reserve_pairs') or []
        for label, tt, ct in ((vt("EHE-drempel", "EHE threshold"), 39.5, 0.0), (vt("EHS-drempel", "EHS threshold"), 40.5, 0.0)):
            margin_lines = format_margin_lines(label, margin_to_threshold_stats(pairs, tt, ct))
            if margin_lines:
                A(f"- {margin_lines[0]}")
                for line in margin_lines[1:]:
                    A(f"  {line}")
            A("")

    # ------------------------------------------------------------------ #
    A(vt("## 12. Grafieken", "## 12. Charts"))
    A("")
    # [2026-09-01] Elke naam volgt hestia_plots.generate_population_plots()'s
    # eigen, vaste naamgeving (HESTIA_plotN_<label>_<stad>_<datum>_n<N>.png)
    # -- matchen op het "plotN_"-substring is dus onafhankelijk van stad,
    # datum of deelnemersaantal, en werkt voor elke run.
    # [2026-12-14] Bijschriften herschreven in gewone taal, passend bij de aangepaste grafieken.
    PLOT_CAPTIONS = [
        ('plot1_', vt('Verloop over de tijd. Linksboven de kerntemperatuur: het gemiddelde, de band waarin 90% van de deelnemers zit, de warmste 2,5% en 1%, en in grijs hoeveel deelnemers nog onderweg zijn. Rechtsboven de ervaren inspanning. Linksonder het weer. Rechtsonder het aandeel deelnemers met een signaal: de ruime screeningsvlag (kern ≥ 40,5 °C of vochtverlies ≥ 2% of inspanning ≥ 17; geen voorspelling van EHBO-contacten) en het aandeel in een toestand die niet vol te houden is.',
                      'Course over time. Top left the core temperature: the mean, the band containing 90% of the participants, the hottest 2.5% and 1%, and in grey how many participants are still on course. Top right the perceived exertion. Bottom left the weather. Bottom right the share of participants with a signal: the wide screening flag (core ≥ 40.5 °C or fluid loss ≥ 2% or exertion ≥ 17; no forecast of first-aid contacts) and the share in a state that cannot be sustained.')),
        ('plot2_', vt('Hoogste kerntemperatuur, ervaren inspanning en vochtverlies per leeftijdsgroep, voor mannen en vrouwen apart. Laat zien of bepaalde groepen structureel hoger uitkomen dan het gemiddelde uit sectie 3.',
                      'Highest core temperature, perceived exertion and fluid loss per age group, for men and women separately. Shows whether certain groups come out structurally higher than the mean in section 3.')),
        ('plot3_', vt('De laagste hartreserve die elke deelnemer bereikte: hoeveel het hart op het zwaarste moment nog extra kon pompen. Oranje: onder 2 L/min is het krap. Rood: bij 0 zit het hart op zijn limiet; samen met een hete kern op hetzelfde moment is dat het criterium in bijlage B1.',
                      'The lowest cardiac reserve each participant reached: how much more the heart could still pump at the hardest moment. Orange: below 2 L/min it is tight. Red: at 0 the heart is at its limit; together with a hot core at the same moment that is the criterion in appendix B1.')),
        ('plot4_', vt('Verdeling van de berekende kans op het gekozen eindpunt per deelnemer (sectie 5), op logaritmische schalen. Bij de meeste deelnemers is de kans heel klein; een kleine groep heeft een veel hogere kans en bepaalt grotendeels het gemiddelde.',
                      'Distribution of the calculated probability per participant (the calibrated model of section 5), on logarithmic scales. For most participants the probability is very small; a small group has a much higher probability and largely sets the mean.')),
        ('plot5_', vt('Elke stip is één deelnemer: de hoogste kerntemperatuur tegen de laagste hartreserve, gekleurd naar de berekende kans. Wie linksboven staat, was heet en had het hart op zijn limiet. Let op: beide waarden zijn de uitersten van de hele loop en vallen niet altijd op hetzelfde moment; voor de criteria telt alleen hetzelfde moment (bijlage B1). Een stip in een zone kan toch groen zijn: de kans weegt mee hoe ver iemand over een grens gaat, niet alleen óf.',
                      'Each dot is one participant: the highest core temperature against the lowest cardiac reserve, coloured by the calculated probability. Whoever is at the top left was hot with the heart at its limit. Note: both values are the extremes of the whole run and do not always fall at the same moment; for the criteria only the same moment counts (appendix B1). A dot inside a zone can still be green: the probability weighs how far someone goes past a limit, not only whether.')),
        ('plot6_', vt('De berekende kans per deelnemer tegen leeftijd, voor mannen en vrouwen. Laat zien of het risico bij bepaalde leeftijden ligt of over alle leeftijden verspreid is.',
                      'The calculated probability per participant against age, for men and women. Shows whether the risk lies at certain ages or is spread over all ages.')),
        ('plot7_', vt('Verloop van kerntemperatuur en hartreserve, van de start tot 30 minuten na de finish, voor de tien deelnemers met de hoogste kerntemperatuur en de tien met de laagste hartreserve. Een stip markeert de finish van die deelnemer. Laat zien wanneer de problemen beginnen en of ze vóór of na de finish ontstaan.',
                      "Course of core temperature and cardiac reserve, from the start to 30 minutes after the finish, for the ten participants with the highest core temperature and the ten with the lowest cardiac reserve. A dot marks that participant's finish. Shows when the problems start and whether they arise before or after the finish.")),
        ('plot8_', vt("Voor dezelfde twee groepen: hoe lang en hoe ver iemand tegelijk boven 40,5 °C zat én een hartreserve onder 0 L/min had (TCF-dosis), opgeteld over de tijd. De legenda zegt hoe vaak en hoeveel minuten. Deze grens is strenger dan het criterium (≤ 0,05 L/min), dus wie daar meetelt kan hier 'geen' hebben. Experimentele maat, niet gevalideerd.",
                      "For the same two groups: how long and how far someone was above 40.5 °C and at the same time below 0 L/min cardiac reserve (TCF dose), summed over time. The legend says how often and for how many minutes. This limit is stricter than the criterion (≤ 0.05 L/min), so someone counted there can show 'none' here. Experimental measure, not validated.")),
        ('plot9_', vt('Hoe lang en hoe ver de kerntemperatuur boven 40,5 °C lag, opgeteld over de tijd (de klinische dosismaat van Roberts 2007), voor de deelnemers met de hoogste waarde. De stippellijn loopt tot het totaal inclusief de 30 minuten na de finish; de rode lijn is de klinische grens van 60 °C·min. Deze maat kijkt alleen naar de temperatuur, niet naar het hart.',
                      "How long and how far the core temperature was above 40.5 °C, summed over time (Roberts 2007's clinical dose measure), for the participants with the highest value. The dotted line runs to the total including the 30 minutes after the finish; the red line is the clinical limit of 60 °C·min. This measure looks only at temperature, not at the heart.")),
        ('plot10_', vt('Dezelfde soort maat, maar boven 39,0 °C. Die grens heeft geen vastgestelde klinische betekenis; de stippellijn is daarom de waarde waar 95% van deze deelnemers onder blijft.',
                      'The same kind of measure, but above 39.0 °C. That limit has no established clinical meaning; the dotted line is therefore the value that 95% of these participants stay below.')),
        ('plot11_', vt('Opgeteld tekort aan hartreserve onder 2 L/min, los van de temperatuur. Bij sommige deelnemers raakt de hartreserve al op door de bloedvraag van de spieren, vóórdat de temperatuur een probleem wordt. Geen klinische grens; de stippellijnen geven aan waar 95% en 99% van de deelnemers onder blijft.',
                      "Summed shortfall of cardiac reserve below 2 L/min, apart from temperature. In some participants the reserve is already used up by the muscles' demand for blood before the temperature becomes a problem. No clinical limit; the dotted lines show the values that 95% and 99% of the participants stay below.")),
    ]
    if plot_paths:
        import os as _os
        shown = 0
        for prefix, caption in PLOT_CAPTIONS:
            match = next((p for p in plot_paths if prefix in _os.path.basename(p)), None)
            if match is None:
                continue
            shown += 1
            A(f"![{prefix.rstrip('_')}]({_os.path.basename(match)})")
            A("")
            A(f"*{caption}*")
            A("")
        if shown == 0:
            A(vt("Geen van de verwachte HESTIA-plotbestanden werd herkend in de "
              "meegegeven lijst -- zie generate_report()'s plot_paths-parameter.",
                 "None of the expected HESTIA plot files was recognised in the "
              "list passed -- see generate_report()'s plot_paths parameter."))
    else:
        A(vt("Niet gegenereerd voor deze run (geen plot_paths meegegeven aan "
          "generate_report() -- run_hestia.py's eigen \"Generate plots?\"-"
          "vraag, vóór de rapportvraag, moet daarvoor bevestigend zijn "
          "beantwoord).",
             "Not generated for this run (no plot_paths passed to "
          "generate_report() -- run_hestia.py's own \"Generate plots?\" "
          "question, before the report question, must be answered "
          "yes for that)."))
        A("")

    A(vt("*Einde rapport.*", "*End of report.*"))

    lines = _herschik(lines, _ruw)
    report_text = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    return report_text


# [2026-12-14] Herindeling (auteursbesluit): hoofdtekst voor de lezer, technische
# bijlage voor modelcontrole. Oude sectienummers -> nieuwe.
_NIEUW = {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "12": "6",
          "11": "B1", "6": "B2", "7": "B3", "8": "B4", "9": "B5", "10": "B6"}
_VOLGORDE = ["1", "2", "3", "4", "5", "12", "11", "6", "7", "8", "9", "10"]


def _verwijzingen(regel: str) -> str:
    """Sectieverwijzingen ('sectie 11', 'secties 6 en 11', 'section 5') omnummeren:
    hoofdtekst blijft 'sectie N', bijlagedelen worden 'bijlage BN'."""
    import re

    def een(n):
        m = _NIEUW.get(n, n)
        return (vt("bijlage", "appendix"), m) if m.startswith("B") else (vt("sectie", "section"), m)

    def sub(mo):
        a, en, b = mo.group(2), mo.group(3), mo.group(4)
        wa, ma = een(a)
        if not b:
            return f"{wa} {ma}"
        wb, mb = een(b)
        if wa == wb:
            meer = {vt("sectie", "section"): vt("secties", "sections"),
                    vt("bijlage", "appendix"): vt("bijlagen", "appendices")}[wa]
            return f"{meer} {ma}{en}{mb}"
        return f"{wa} {ma}{en}{wb} {mb}"
    return re.sub(r"\b(secties|sectie|sections|section) (\d+)(?:( en | and )(\d+))?", sub, regel)


def _herschik(lines: list, ruw: list) -> list:
    """Splits op '## N. ' koppen, zet ze in de nieuwe volgorde met een kop
    'Technische bijlage', en past koppen en verwijzingen aan."""
    import re
    kop = re.compile(r"^## (\d+)\. (.*)$")
    voor, delen, huidig, staart = [], {}, None, []
    for r in lines:
        m = kop.match(r)
        if m:
            huidig = m.group(1)
            delen[huidig] = [r]
        elif huidig is None:
            voor.append(r)
        else:
            delen[huidig].append(r)
    # '*Einde rapport.*' zit aan het eind van het laatste deel; los halen
    for k, v in delen.items():
        while v and (v[-1].strip() in ("", vt("*Einde rapport.*", "*End of report.*"))):
            if v[-1].strip():
                staart = [v[-1]]
            v.pop()
    uit = list(voor)
    bijlage_begonnen = False
    for oud in _VOLGORDE:
        if oud not in delen:
            continue
        nieuw = _NIEUW[oud]
        deel = delen[oud]
        m = kop.match(deel[0])
        if nieuw.startswith("B") and not bijlage_begonnen:
            uit += ["---", "", vt("## Technische bijlage", "## Technical appendix"), "",
                    vt("*Deze bijlage is bedoeld voor modelcontrole en vakspecialisten. Ze bevat de ruwe "
                       "modeltellingen, vergelijkingsschattingen en diagnostische analyses. Voor de verwachting per "
                       "1.000 deelnemers: zie het kerncijfer.*",
                       "*This appendix is meant for model checking and specialists. It contains the raw model "
                       "counts, comparison estimates and diagnostic analyses. For the expectation per 1,000 "
                       "participants: see the key figure.*"), ""]
            bijlage_begonnen = True
        if nieuw.startswith("B"):
            uit.append(f"### {nieuw}. {m.group(2)}")
        else:
            uit.append(f"## {nieuw}. {m.group(2)}")
        rest = deel[1:]
        if oud == "11" and ruw:
            rest = [""] + list(ruw) + rest
        uit += rest
        uit.append("")
    uit += staart or [vt("*Einde rapport.*", "*End of report.*")]
    return [_verwijzingen(r) for r in uit]
