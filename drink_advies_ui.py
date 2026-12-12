# -*- coding: utf-8 -*-
"""
drink_advies_ui.py
==================
[2026-12-12, verzoek van de auteur] Visueel scherm (Tkinter) voor een
drinkadvies vooraf: de loper geeft lichaamsmaten, een GPX van het parcours,
de starttijd en de verwachte snelheid. Het weer komt langs de route uit de
Data Engine (verwachting voor een komende dag, archief voor een dag in het
verleden). HESTIA zoekt per half uur het minimale drinken waarmee de
hartreserve boven 0, de kerntemperatuur onder 40,5 °C en het netto
vochttekort onder de richtlijngrens blijven (drink_advies.py). De hartslag is
een waarschuwing, geen eis.

Status: research software (zie README). Een modelschatting, geen medisch advies.

Starten:  python drink_advies_ui.py   (of via het startscherm, kaart DRINKADVIES)
"""
from __future__ import annotations

import os
import queue
import sys
import threading
import traceback
from datetime import datetime, timedelta
from pathlib import Path

HIER = Path(__file__).resolve().parent
if str(HIER) not in sys.path:
    sys.path.insert(0, str(HIER))

from taal import vt, getal  # noqa: E402
from fit_analyse_ui import _open, KLEDING  # noqa: E402


def _start_ui(na_start=None):
    """na_start: optioneel callable(app, root), alleen voor tests."""
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    import tkinter.font as tkfont
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    import ui_gemeen as ug
    import fit_route as fr
    import drink_advies as da

    LETTER = 12
    nl = getal

    class App:
        def __init__(self, root):
            self.root = root
            root.title(vt("Drinkadvies vooraf · parcours, weer en lichaam  (research software)",
                          "Drinking advice in advance · course, weather and body  (research software)"))
            for naam in ("TkDefaultFont", "TkTextFont", "TkFixedFont", "TkMenuFont", "TkHeadingFont"):
                try:
                    tkfont.nametofont(naam).configure(size=LETTER)
                except tk.TclError:
                    pass
            ttk.Style().configure("Treeview", rowheight=ug.px(root, 26))
            ug.maximaliseer(root)
            self.gpx: Path | None = None
            self.g = None
            self.uit = None
            self.q: queue.Queue = queue.Queue()
            self.bezig = False
            self._bouw()
            root.protocol("WM_DELETE_WINDOW", root.destroy)
            root.after(150, self._lees_wachtrij)

        def _bouw(self):
            r = self.root
            links_buiten = ttk.Frame(r)
            links_buiten.pack(side="left", fill="y")
            can = tk.Canvas(links_buiten, width=ug.px(r, 470), highlightthickness=0)
            sb = ttk.Scrollbar(links_buiten, orient="vertical", command=can.yview)
            L = ttk.Frame(can)
            L.bind("<Configure>", lambda e: can.configure(scrollregion=can.bbox("all")))
            can.create_window((0, 0), window=L, anchor="nw")
            can.configure(yscrollcommand=sb.set)
            can.pack(side="left", fill="y")
            sb.pack(side="left", fill="y")
            can.bind_all("<MouseWheel>", lambda e: can.yview_scroll(int(-e.delta / 120), "units")
                         if str(e.widget).startswith(str(can)) else None)

            ug.invoer_legenda(L, LETTER, vt(
                "Het parcours komt uit het GPX-bestand, het weer uit de Data Engine langs de route: de verwachting "
                "voor een komende dag (tot 16 dagen vooruit), het archief voor een dag in het verleden.",
                "The course comes from the GPX file, the weather from the Data Engine along the route: the forecast "
                "for a coming day (up to 16 days ahead), the archive for a day in the past."))
            self.v = {}

            def veld(ouder, rij, label, sleutel, standaard="", breedte=12):
                ttk.Label(ouder, text=label).grid(row=rij, column=0, sticky="w", pady=2)
                var = tk.StringVar(value=str(standaard))
                ttk.Entry(ouder, textvariable=var, width=breedte).grid(row=rij, column=1, sticky="w", padx=4)
                self.v[sleutel] = var

            f = ug.sectie(L, vt("Parcours en start", "Course and start"), "verplicht", LETTER)
            k = ttk.Frame(f); k.pack(fill="x")
            ttk.Button(k, text=vt("GPX kiezen…", "Choose GPX…"), command=self._kies_gpx).pack(side="left")
            self.lbl_gpx = ttk.Label(k, text=vt("geen bestand", "no file"))
            self.lbl_gpx.pack(side="left", padx=6)
            g = ttk.Frame(f); g.pack(fill="x", pady=(4, 0))
            morgen = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            veld(g, 0, vt("Datum (JJJJ-MM-DD)", "Date (YYYY-MM-DD)"), "datum", morgen)
            veld(g, 1, vt("Starttijd (UU:MM, lokaal)", "Start time (HH:MM, local)"), "tijd", "09:00")
            veld(g, 2, vt("Verwachte snelheid (km/u)", "Expected speed (km/h)"), "snelheid", "10")
            ttk.Label(g, text=vt("Ondergrond", "Surface")).grid(row=3, column=0, sticky="w")
            self.v["ondergrond"] = tk.StringVar(value=f"verhard ({getal(1.0, 1)})")
            ttk.Combobox(g, textvariable=self.v["ondergrond"],
                         values=[f"{a} ({getal(b, 1)})" for a, b in fr.ONDERGROND.items()], width=16,
                         state="readonly").grid(row=3, column=1, sticky="w", padx=4)
            veld(g, 4, vt("Weer van andere dag (leeg = de datum)", "Weather of other day (empty = the date)"),
                 "weer_datum", "")
            tk.Label(f, text=vt("'Weer van' gebruikt het weer van een gekozen dag uit het verleden, bijvoorbeeld "
                                "een warme dag vorig jaar, als het evenement verder weg ligt dan de verwachting.",
                                "'Weather of' uses the weather of a chosen past day, e.g. a hot day last year, "
                                "when the event is further away than the forecast reaches."),
                     fg="#555", wraplength=ug.px(r, 420), justify="left",
                     font=("TkDefaultFont", LETTER - 2)).pack(anchor="w")

            f = ug.sectie(L, vt("De loper", "The runner"), "verplicht", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            veld(g, 0, vt("Code (geen naam)", "Code (no name)"), "code", "L01")
            ttk.Label(g, text=vt("Geslacht", "Sex")).grid(row=1, column=0, sticky="w")
            self.v["geslacht"] = tk.StringVar(value="man")
            ttk.Combobox(g, textvariable=self.v["geslacht"], values=["man", "vrouw"], width=8,
                         state="readonly").grid(row=1, column=1, sticky="w", padx=4)
            veld(g, 2, vt("Leeftijd (jaar)", "Age (years)"), "leeftijd")
            veld(g, 3, vt("Lengte (cm)", "Height (cm)"), "lengte_cm")
            veld(g, 4, vt("Gewicht (kg)", "Weight (kg)"), "gewicht_kg")
            ttk.Label(g, text=vt("Kleding", "Clothing")).grid(row=5, column=0, sticky="w")
            self.v["kleding"] = tk.StringVar(value="licht")
            ttk.Combobox(g, textvariable=self.v["kleding"], values=list(KLEDING), width=8,
                         state="readonly").grid(row=5, column=1, sticky="w", padx=4)
            self.v_hitte = tk.BooleanVar(value=False)
            ttk.Checkbutton(g, text=vt("Aan warmte gewend", "Heat acclimatised"),
                            variable=self.v_hitte).grid(row=6, column=0, columnspan=2, sticky="w")

            f = ug.sectie(L, vt("Optioneel", "Optional"), "optioneel", LETTER,
                          vt("Leeg = een gemiddelde voor leeftijd en geslacht.",
                             "Empty = an average for age and sex."))
            g = ttk.Frame(f); g.pack(fill="x")
            veld(g, 0, "VO2max (mL/kg/min)", "vo2max")
            veld(g, 1, vt("Maximale hartslag", "Maximum heart rate"), "hr_max")
            veld(g, 2, vt("Rusthartslag", "Resting heart rate"), "hr_rust")

            f = ug.sectie(L, vt("Grenzen", "Limits"), "model", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            self.v_tekort = tk.BooleanVar(value=True)
            ttk.Checkbutton(g, text=vt("Vochttekort begrenzen (richtlijn ACSM) op", "Limit fluid deficit (ACSM "
                                       "guideline) at"), variable=self.v_tekort).grid(row=0, column=0, sticky="w")
            self.v["tekort"] = tk.StringVar(value="2")
            ttk.Entry(g, textvariable=self.v["tekort"], width=5).grid(row=0, column=1, sticky="w")
            ttk.Label(g, text="%").grid(row=0, column=2, sticky="w")
            veld(g, 1, vt("Hooguit drinken (liter per uur)", "At most drinking (litres per hour)"), "max_l", "1.0", 6)
            veld(g, 2, vt("Aantal runs (spreiding)", "Number of runs (spread)"), "runs", 30, 6)
            tk.Label(f, text=vt("Eisen uit het model: hartreserve boven 0 en kerntemperatuur onder 40,5 °C. De "
                                "hartslag is alleen een waarschuwing. De vochtgrens komt uit de richtlijn, niet uit "
                                "het model: zonder die grens laat het model soms een groot tekort toe.",
                                "Model requirements: cardiac reserve above 0 and core temperature below 40.5 °C. "
                                "Heart rate is only a warning. The fluid limit comes from the guideline, not the "
                                "model: without it the model sometimes allows a large deficit."),
                     fg="#555", wraplength=ug.px(r, 420), justify="left",
                     font=("TkDefaultFont", LETTER - 2)).pack(anchor="w")

            f = ug.sectie(L, vt("Uitvoeren", "Run"), "actie", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            self.v["uitmap"] = tk.StringVar(value=str(Path.cwd() / "Drinkadvies"))
            ttk.Label(g, text=vt("Uitvoermap", "Output folder")).grid(row=0, column=0, sticky="w")
            ttk.Entry(g, textvariable=self.v["uitmap"], width=26).grid(row=0, column=1, sticky="w", padx=4)
            ttk.Button(g, text="…", width=3, command=self._kies_map).grid(row=0, column=2)
            self.knop = ttk.Button(f, text=vt("Bereken drinkadvies", "Compute drinking advice"), command=self._start)
            self.knop.pack(fill="x", pady=(6, 2))
            self.pb = ttk.Progressbar(f, mode="determinate", maximum=1.0)
            self.pb.pack(fill="x")
            self.lbl_status = ttk.Label(f, text=vt("Kies een GPX en vul de loper in.", "Choose a GPX and fill in "
                                                   "the runner."), wraplength=ug.px(r, 420), justify="left")
            self.lbl_status.pack(anchor="w", pady=(2, 0))

            R = ttk.Frame(r)
            R.pack(side="left", fill="both", expand=True)
            self.herkomst = ug.Herkomst(R, LETTER)
            self.herkomst.pack(fill="x")
            self.herkomst.zet(vt("GPX + weer langs de route (Data Engine) + HESTIA", "GPX + weather along the route "
                                 "(Data Engine) + HESTIA"), "prognose",
                              vt("medisch advies; het eigen zweetverlies is onbekend",
                                 "medical advice; the runner's own sweat rate is unknown"))
            kop = ttk.Frame(R); kop.pack(fill="x")
            self.k_rap = ttk.Button(kop, text=vt("Word-rapport openen", "Open Word report"), state="disabled",
                                    command=lambda: self.uit and _open(self.uit["rapport"]))
            self.k_rap.pack(side="left", padx=4, pady=4)
            self.k_map = ttk.Button(kop, text=vt("Map openen", "Open folder"), state="disabled",
                                    command=lambda: _open(self.v["uitmap"].get()))
            self.k_map.pack(side="left", padx=4)
            self.tg = ug.Tegels(R, LETTER)
            self.tg.pack(fill="x", padx=4, pady=2)
            self.nb = ttk.Notebook(R)
            self.nb.pack(fill="both", expand=True)
            t = ttk.Frame(self.nb); self.nb.add(t, text=vt("Schema", "Schedule"))
            kol = ("tijd", "km", "wbgt", "zweet", "drink", "band")
            kopt = (vt("Tijd", "Time"), "km", "WBGT", vt("Zweten (midden)", "Sweat (middle)"),
                    vt("Drinken (midden)", "Drink (middle)"), vt("Weinig – veel zweten", "Low – high sweat"))
            self.tv = ttk.Treeview(t, columns=kol, show="headings", height=14)
            for c, h in zip(kol, kopt):
                self.tv.heading(c, text=h)
                self.tv.column(c, width=ug.px(r, 140 if c in ("tijd", "band") else 110), anchor="center")
            self.tv.pack(fill="x", padx=6, pady=6)
            self.txt = tk.Text(t, height=10, wrap="word", font=("TkDefaultFont", LETTER - 1), relief="flat",
                               bg="#fbfbfa")
            self.txt.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        def _kies_gpx(self):
            p = filedialog.askopenfilename(title=vt("GPX kiezen", "Choose GPX"),
                                           filetypes=[("GPX", "*.gpx *.GPX"), (vt("Alle", "All"), "*.*")])
            if p:
                self.zet_gpx(Path(p))

        def zet_gpx(self, p: Path):
            self.gpx = Path(p)
            try:
                d = da.lees_gpx(self.gpx)
                km = d["afstand_m"].iat[-1] / 1000.0
                self.lbl_gpx.config(text=f"{self.gpx.name}  ({nl(km, 1)} km)")
            except Exception as e:
                self.gpx = None
                messagebox.showerror("GPX", str(e))

        def _kies_map(self):
            m = filedialog.askdirectory(title=vt("Uitvoermap", "Output folder"))
            if m:
                self.v["uitmap"].set(m)

        def _getal(self, sleutel, verplicht=False, soort=float):
            t = self.v[sleutel].get().strip().replace(",", ".")
            if t == "":
                if verplicht:
                    raise ValueError(vt(f"Vul '{sleutel}' in.", f"Fill in '{sleutel}'."))
                return None
            try:
                return soort(float(t))
            except ValueError:
                raise ValueError(vt(f"'{sleutel}' is geen getal: {t}", f"'{sleutel}' is not a number: {t}"))

        def _start(self):
            if self.bezig:
                return
            if self.gpx is None:
                messagebox.showinfo(vt("Drinkadvies", "Drinking advice"), vt("Kies eerst een GPX.", "Choose a GPX first."))
                return
            try:
                loper = da.Loper(geslacht=self.v["geslacht"].get(), leeftijd=self._getal("leeftijd", True),
                                 lengte_cm=self._getal("lengte_cm", True), gewicht_kg=self._getal("gewicht_kg", True),
                                 kleding=self.v["kleding"].get(), hitte_gewend=bool(self.v_hitte.get()),
                                 vo2max=self._getal("vo2max"), hr_max=self._getal("hr_max"),
                                 hr_rust=self._getal("hr_rust"),
                                 code="".join(c for c in self.v["code"].get() if c.isalnum() or c in "-_") or "L01")
                start = f"{self.v['datum'].get().strip()} {self.v['tijd'].get().strip()}"
                datetime.strptime(start, "%Y-%m-%d %H:%M")
                wd = self.v["weer_datum"].get().strip() or None
                if wd:
                    datetime.strptime(wd, "%Y-%m-%d")
                uitmap = Path(self.v["uitmap"].get())
                plan = da.Plan(gpx=str(self.gpx), start_lokaal=start, snelheid_kmh=self._getal("snelheid", True),
                               ondergrond=self.v["ondergrond"].get().split(" (")[0], weer_datum=wd,
                               n_ensemble=max(10, min(100, self._getal("runs", True, int))),
                               max_l_per_uur=self._getal("max_l", True),
                               max_tekort_pct=self._getal("tekort", True) if self.v_tekort.get() else None,
                               cache=str(uitmap / "weer_cache"))
            except ValueError as e:
                messagebox.showerror(vt("Invoer", "Input"), str(e))
                return
            self.bezig = True
            self.knop.config(state="disabled")
            self.k_rap.config(state="disabled")
            for t in self.nb.tabs()[1:]:
                self.nb.forget(t)
            threading.Thread(target=self._werk, args=(loper, plan, uitmap), daemon=True).start()

        def _werk(self, loper, plan, uitmap):
            try:
                g = da.bereken(loper, plan, voortgang=lambda f, t: self.q.put(("voortgang", f, t)))
                uit = da.maak_rapport(g, uitmap)
                self.q.put(("klaar", g, uit))
            except Exception as e:
                self.q.put(("fout", f"{type(e).__name__}: {e}", traceback.format_exc()))

        def _lees_wachtrij(self):
            try:
                while True:
                    m = self.q.get_nowait()
                    if m[0] == "voortgang":
                        self.pb["value"] = m[1]
                        self.lbl_status.config(text=m[2])
                    elif m[0] == "klaar":
                        self.bezig = False
                        self.knop.config(state="normal")
                        self.g, self.uit = m[1], m[2]
                        self._toon()
                    elif m[0] == "fout":
                        self.bezig = False
                        self.knop.config(state="normal")
                        print(m[2])
                        self.lbl_status.config(text=vt("Mislukt: ", "Failed: ") + m[1])
                        messagebox.showerror(vt("Drinkadvies", "Drinking advice"), m[1])
            except queue.Empty:
                pass
            if self.root.winfo_exists():
                self.root.after(150, self._lees_wachtrij)

        def _toon(self):
            g = self.g
            self.k_rap.config(state="normal"); self.k_map.config(state="normal")
            self.pb["value"] = 1.0
            self.lbl_status.config(text=vt(f"Klaar. Rapport: {Path(self.uit['rapport']).name}",
                                           f"Done. Report: {Path(self.uit['rapport']).name}"))
            self.herkomst.zet(vt(f"GPX + weer langs de route ({g['weer_bron']}) + HESTIA",
                                 f"GPX + weather along the route ({g['weer_bron']}) + HESTIA"),
                              "historisch" if g["weer_bron"].startswith("archief") else "prognose",
                              vt("medisch advies; het eigen zweetverlies is onbekend",
                                 "medical advice; the runner's own sweat rate is unknown"))
            st = g["status"]
            if st == "advies":
                wa = f"{nl(g['advies_totaal_l'], 1)} l"
                sub = vt(f"weinig – veel zweten: {nl(g['advies_band_l'][0], 1)} – {nl(g['advies_band_l'][1], 1)} l",
                         f"low – high sweat: {nl(g['advies_band_l'][0], 1)} – {nl(g['advies_band_l'][1], 1)} l")
                kl = "#1baf7a"
            elif st == "geen_drinken":
                wa, sub, kl = vt("drink op dorst", "drink to thirst"), vt("volgens het model niet meer nodig",
                                                                       "no more needed according to the model"), "#1baf7a"
            else:
                wa, sub, kl = vt("niet haalbaar", "not feasible"), vt("tempo, starttijd of afstand aanpassen",
                                                                    "adjust pace, start time or distance"), "#d03b3b"
            self.tg.zet([
                {"titel": vt("Parcours", "Course"), "waarde": f"{nl(g['afstand_km'], 1)} km",
                 "sub": f"{g['start']}–{g['eind']} · {g['duur_min'] // 60}:{g['duur_min'] % 60:02d}", "kleur": "#888780"},
                {"titel": vt("Drinkadvies (minimaal)", "Drinking advice (minimum)"), "waarde": wa, "sub": sub,
                 "kleur": kl},
                {"titel": vt("Zweetverlies (model)", "Sweat loss (model)"),
                 "waarde": f"{nl(g['zweet_totaal']['p50'], 1)} l",
                 "sub": f"80 %: {nl(g['zweet_totaal']['p10'], 1)}–{nl(g['zweet_totaal']['p90'], 1)} l",
                 "kleur": "#2a78d6"},
                {"titel": vt("Kern max (model)", "Core max (model)"), "waarde": f"{nl(g['kern_max'], 1)} °C",
                 "sub": vt(f"{nl(100 * g['fractie_kern_te_hoog'], 0)} % van de runs boven 40,5",
                           f"{nl(100 * g['fractie_kern_te_hoog'], 0)} % of runs above 40.5"), "kleur": "#eb6834"},
                {"titel": vt("Hartslag (waarschuwing)", "Heart rate (warning)"),
                 "waarde": vt(f"{g['hr_waarschuwing_min']} min op max", f"{g['hr_waarschuwing_min']} min at max"),
                 "sub": vt(f"maximum {g['hr_max']:.0f} /min", f"maximum {g['hr_max']:.0f} /min"), "kleur": "#4a3aa7"},
            ], vt(f"Weer: {g['weer_bron']}; {len(g['cellen'])} roostervak(ken). VO2max {nl(g['vo2max'], 1)} "
                  f"({g['vo2_bron']}).", f"Weather: {g['weer_bron']}; {len(g['cellen'])} grid cell(s). VO2max "
                  f"{nl(g['vo2max'], 1)} ({g['vo2_bron']})."))
            for i in self.tv.get_children():
                self.tv.delete(i)
            for _, rr in g["blokken"].iterrows():
                self.tv.insert("", "end", values=(
                    f"{rr['van']}–{rr['tot']}", f"{nl(rr['km_van'], 1)}–{nl(rr['km_tot'], 1)}", nl(rr["WBGT_gem"], 1),
                    f"{nl(rr['zweet_p50'], 2)} l",
                    f"{nl(rr['advies_l'], 2)} l" if st != "niet_haalbaar" else "–",
                    f"{nl(rr['advies_p10'], 2)} – {nl(rr['advies_p90'], 2)} l" if st != "niet_haalbaar" else "–"))
            self.txt.config(state="normal")
            self.txt.delete("1.0", "end")
            self.txt.insert("end", vt(
                "Het advies is het minimale drinken voor iemand die gemiddeld zweet; wie weinig zweet heeft minder "
                "nodig, wie veel zweet meer (kolom rechts). Drink niet meer dan je zweet: dat geeft risico op een te "
                "laag natriumgehalte in het bloed (hyponatriëmie). Weeg jezelf voor en na een trainingsloop in "
                "vergelijkbaar weer: gewichtsverlies plus wat je dronk is jouw zweetverlies.\n\n"
                "Drinken helpt in het model tegen een kleine hartreserve en een groot vochttekort, niet tegen een "
                "hoge kerntemperatuur. Staat er 'niet haalbaar', dan is langzamer lopen, eerder starten of een "
                "korter parcours nodig. Dit is een modelschatting, geen medisch advies.",
                "The advice is the minimum drinking for someone who sweats an average amount; low sweaters need "
                "less, high sweaters more (right column). Do not drink more than you sweat: that risks too low "
                "sodium in the blood (hyponatraemia). Weigh yourself before and after a training run in similar "
                "weather: weight loss plus what you drank is your sweat loss.\n\nIn the model drinking helps "
                "against a small cardiac reserve and a large fluid deficit, not against a high core temperature. "
                "If it says 'not feasible', running slower, starting earlier or a shorter course is needed. This "
                "is a model estimate, not medical advice."))
            self.txt.config(state="disabled")
            kg = da._kaart_g(g, str(Path(self.uit["rapport"]).with_suffix("")))
            for naam, maak, maat, arg in ((vt("Drinken per half uur", "Drinking per half hour"), da.figuur_schema,
                                           (9, 5), g),
                                          (vt("Effect", "Effect"), da.figuur_effect, (9, 7), g),
                                          (vt("Kaart", "Map"), fr.figuur_kaart, (9, 6), kg)):
                fr_ = ttk.Frame(self.nb)
                self.nb.add(fr_, text=naam)
                fig = Figure(figsize=maat)
                try:
                    maak(arg, fig)
                except Exception as e:
                    print(e)
                c = FigureCanvasTkAgg(fig, master=fr_)
                c.get_tk_widget().pack(fill="both", expand=True)
                c.draw_idle()

    root = tk.Tk()
    app = App(root)
    if na_start is not None:
        na_start(app, root)
    root.mainloop()


if __name__ == "__main__":
    os.chdir(HIER)
    _start_ui()
