# -*- coding: utf-8 -*-
"""
fit_analyse_ui.py
=================
[2026-12-10, verzoek van de auteur] Visueel scherm (Tkinter) om aangeleverde
FIT-bestanden van een horloge te analyseren: de GPS-route wordt gekoppeld aan
de ERA5-hindcast langs die route (route_weer.py) en HESTIA rekent de loop na
met de gemeten inspanning (fit_route.py). Meerdere bestanden tegelijk, bijv.
de dagen van een meerdaagse loop; elke dag wordt los gerekend.

De Thermo Clinic-keten (eerst voorspellen, dan pas de metingen) blijft in het
tekstmenu (start_thermopoulos.py, keuze 4), omdat die volgorde daar wordt
afgedwongen.

Status: research software (zie README). Niet voor operationele beslissingen.

Starten:  python fit_analyse_ui.py   (of via het startscherm, kaart FIT · ROUTE)
"""
from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path

HIER = Path(__file__).resolve().parent
if str(HIER) not in sys.path:
    sys.path.insert(0, str(HIER))

from taal import vt, getal  # noqa: E402

KLEDING = {"licht": 0.2, "normaal": 0.3, "lang": 0.5}


def _open(pad):
    pad = str(pad)
    try:
        if sys.platform.startswith("win"):
            os.startfile(pad)            # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", pad])
        else:
            subprocess.Popen(["xdg-open", pad])
    except Exception:
        pass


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

    LETTER = 12
    nl = getal

    class App:
        def __init__(self, root):
            self.root = root
            root.title(vt("FIT-analyse · loop met het weer langs de GPS-route  (research software)",
                          "FIT analysis · run with the weather along the GPS route  (research software)"))
            for naam in ("TkDefaultFont", "TkTextFont", "TkFixedFont", "TkMenuFont", "TkHeadingFont"):
                try:
                    tkfont.nametofont(naam).configure(size=LETTER)
                except tk.TclError:
                    pass
            ttk.Style().configure("Treeview", rowheight=ug.px(root, 26))
            ug.maximaliseer(root)
            self.bestanden: list[Path] = []
            self.resultaten: list[dict] = []
            self.q: queue.Queue = queue.Queue()
            self.bezig = False
            self.stop = threading.Event()
            self._bouw()
            root.protocol("WM_DELETE_WINDOW", self._sluit)
            root.after(150, self._lees_wachtrij)

        # ------------------------------------------------------------- opbouw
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
                "GPS-positie, hoogte, snelheid, hartslag en horlogetemperatuur komen uit het FIT-bestand. "
                "Het weer is de ERA5-hindcast op de plek waar de loper die minuut was.",
                "GPS position, altitude, speed, heart rate and watch temperature come from the FIT file. "
                "The weather is the ERA5 hindcast at the place where the runner was that minute."))

            f = ug.sectie(L, vt("FIT-bestanden", "FIT files"), "verplicht", LETTER,
                          vt("Eén bestand per dag of loop; elk bestand wordt los gerekend.",
                             "One file per day or run; each file is computed separately."))
            self.lst = tk.Listbox(f, height=5, font=("TkDefaultFont", LETTER - 1))
            self.lst.pack(fill="x")
            k = ttk.Frame(f)
            k.pack(fill="x", pady=(4, 0))
            ttk.Button(k, text=vt("Toevoegen…", "Add…"), command=self._voeg_toe).pack(side="left")
            ttk.Button(k, text=vt("Verwijderen", "Remove"), command=self._verwijder).pack(side="left", padx=4)
            tk.Label(f, text=vt("Let op: het bestand bevat de route (waar en wanneer iemand liep). "
                                "De uitvoer ook; niet doorsturen zonder toestemming.",
                                "Note: the file contains the route (where and when someone ran). So does "
                                "the output; do not pass it on without consent."),
                     fg="#9c4400", wraplength=ug.px(r, 420), justify="left",
                     font=("TkDefaultFont", LETTER - 2)).pack(anchor="w", pady=(4, 0))

            self.v = {}

            def veld(ouder, rij, label, sleutel, standaard="", breedte=10):
                ttk.Label(ouder, text=label).grid(row=rij, column=0, sticky="w", pady=2)
                var = tk.StringVar(value=str(standaard))
                ttk.Entry(ouder, textvariable=var, width=breedte).grid(row=rij, column=1, sticky="w", padx=4)
                self.v[sleutel] = var

            f = ug.sectie(L, vt("De loper", "The runner"), "verplicht", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            veld(g, 0, vt("Code (geen naam)", "Code (no name)"), "code", "L")
            ttk.Label(g, text=vt("Geslacht", "Sex")).grid(row=1, column=0, sticky="w")
            self.v["geslacht"] = tk.StringVar(value="man")
            ttk.Combobox(g, textvariable=self.v["geslacht"], values=["man", "vrouw"], width=8,
                         state="readonly").grid(row=1, column=1, sticky="w", padx=4)
            veld(g, 2, vt("Leeftijd (jaar)", "Age (years)"), "leeftijd")
            veld(g, 3, vt("Lengte (cm)", "Height (cm)"), "lengte_cm")
            veld(g, 4, vt("Gewicht (kg)", "Weight (kg)"), "gewicht_kg")
            tk.Label(f, text=vt("Gewicht met bepakking als de loper een rugzak droeg.",
                                "Weight including pack if the runner carried a backpack."),
                     fg="#555", font=("TkDefaultFont", LETTER - 2)).pack(anchor="w")

            f = ug.sectie(L, vt("Fitheid, kleding, drinken", "Fitness, clothing, drinking"), "optioneel", LETTER,
                          vt("Leeg = de suite schat of neemt een standaard.",
                             "Empty = the suite estimates or uses a default."))
            g = ttk.Frame(f); g.pack(fill="x")
            veld(g, 0, "VO2max (mL/kg/min)", "vo2max")
            veld(g, 1, vt("Maximale hartslag", "Maximum heart rate"), "hr_max")
            veld(g, 2, vt("Rusthartslag", "Resting heart rate"), "hr_rust")
            veld(g, 3, vt("Gedronken per etappe (ml)", "Drunk per stage (ml)"), "drank_ml")
            ttk.Label(g, text=vt("Kleding", "Clothing")).grid(row=4, column=0, sticky="w")
            self.v["kleding"] = tk.StringVar(value="licht")
            ttk.Combobox(g, textvariable=self.v["kleding"], values=list(KLEDING), width=8,
                         state="readonly").grid(row=4, column=1, sticky="w", padx=4)
            self.v_hitte = tk.BooleanVar(value=False)
            ttk.Checkbutton(g, text=vt("Aan warmte gewend", "Heat acclimatised"),
                            variable=self.v_hitte).grid(row=5, column=0, columnspan=2, sticky="w")
            # [2026-12-11] vrije toelichting: waar komen VO2max en drinken vandaan (komt in het rapport)
            ttk.Label(f, text=vt("Toelichting op de invoer (komt in het rapport)",
                                 "Note on the inputs (goes into the report)")).pack(anchor="w", pady=(6, 0))
            self.txt_toel = tk.Text(f, height=3, width=34, wrap="word", font=("TkDefaultFont", LETTER - 1))
            self.txt_toel.pack(fill="x")

            f = ug.sectie(L, vt("Model", "Model"), "model", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            ttk.Label(g, text=vt("Ondergrond", "Surface")).grid(row=0, column=0, sticky="w")
            self.v["ondergrond"] = tk.StringVar(value="verhard")
            ttk.Combobox(g, textvariable=self.v["ondergrond"],
                         values=[f"{k} ({getal(v, 1)})" for k, v in fr.ONDERGROND.items()], width=16,
                         state="readonly").grid(row=0, column=1, sticky="w", padx=4)
            self.v["ondergrond"].set(f"verhard ({getal(1.0, 1)})")
            self.v_helling = tk.BooleanVar(value=True)
            ttk.Checkbutton(g, text=vt("Helling meerekenen (ACSM, bergop)", "Include slope (ACSM, uphill)"),
                            variable=self.v_helling).grid(row=1, column=0, columnspan=2, sticky="w")
            veld(g, 2, vt("Aantal runs (spreiding)", "Number of runs (spread)"), "runs", 30, 6)
            tk.Label(f, text=vt("Ondergrond: factor op de inspanning boven rust. Zand kost 1,2 tot ruim 2 keer "
                                "zoveel; de hartslag laat zien of de keuze klopt.",
                                "Surface: factor on the effort above rest. Sand costs 1.2 to over 2 times as "
                                "much; heart rate shows whether the choice fits."),
                     fg="#555", wraplength=ug.px(r, 420), justify="left",
                     font=("TkDefaultFont", LETTER - 2)).pack(anchor="w")

            f = ug.sectie(L, vt("Uitvoeren", "Run"), "actie", LETTER)
            g = ttk.Frame(f); g.pack(fill="x")
            self.v["uitmap"] = tk.StringVar(value=str(Path.cwd() / "FIT_analyse"))
            ttk.Label(g, text=vt("Uitvoermap", "Output folder")).grid(row=0, column=0, sticky="w")
            ttk.Entry(g, textvariable=self.v["uitmap"], width=26).grid(row=0, column=1, sticky="w", padx=4)
            ttk.Button(g, text="…", width=3, command=self._kies_map).grid(row=0, column=2)
            self.knop = ttk.Button(f, text=vt("Analyseren", "Analyse"), command=self._start)
            self.knop.pack(fill="x", pady=(6, 2))
            self.pb = ttk.Progressbar(f, mode="determinate", maximum=1.0)
            self.pb.pack(fill="x")
            self.lbl_status = ttk.Label(f, text=vt("Kies een of meer FIT-bestanden.", "Choose one or more FIT files."),
                                        wraplength=ug.px(r, 420), justify="left")
            self.lbl_status.pack(anchor="w", pady=(2, 0))
            tk.Label(f, text=vt("Het weer wordt per roostercel bij Open-Meteo opgehaald (internet nodig) en "
                                "bewaard in de uitvoermap; een tweede analyse van dezelfde loop haalt niets op.",
                                "Weather is fetched per grid cell from Open-Meteo (internet needed) and kept in "
                                "the output folder; a second analysis of the same run fetches nothing."),
                     fg="#555", wraplength=ug.px(r, 420), justify="left",
                     font=("TkDefaultFont", LETTER - 2)).pack(anchor="w", pady=(4, 0))

            R = ttk.Frame(r)
            R.pack(side="left", fill="both", expand=True)
            self.herkomst = ug.Herkomst(R, LETTER)
            self.herkomst.pack(fill="x")
            self.herkomst.zet(vt("FIT-bestand (horloge) + ERA5-hindcast langs de route", "FIT file (watch) + ERA5 "
                                 "hindcast along the route"), "historisch",
                              vt("een meting van de kerntemperatuur of medisch advies",
                                 "a measurement of core temperature or medical advice"))
            self.nb = ttk.Notebook(R)
            self.nb.pack(fill="both", expand=True)
            ov = ttk.Frame(self.nb)
            self.nb.add(ov, text=vt("Overzicht", "Overview"))
            ug.tab_uitleg(ov, vt(
                "Per bestand één regel. Kern = HESTIA (model, geen meting); hartslag model min meting laat zien "
                "of de inspanning en fitheid in het model passen bij wat het horloge mat.",
                "One row per file. Core = HESTIA (model, not a measurement); heart rate model minus measurement "
                "shows whether effort and fitness in the model fit what the watch measured."), LETTER)
            kol = ("datum", "code", "km", "duur", "stil", "lucht", "wbgt", "horloge", "kern", "hr", "vocht")
            kop = (vt("Datum", "Date"), "Code", "km", vt("Duur", "Duration"), vt("Stil (min)", "Still (min)"),
                   vt("Lucht max", "Air max"), "WBGT max", vt("Horloge max", "Watch max"),
                   vt("Kern max (model)", "Core max (model)"), vt("HR model−meting", "HR model−measured"),
                   vt("Netto vocht %", "Net fluid %"))
            self.tv = ttk.Treeview(ov, columns=kol, show="headings", height=8)
            breed = {"kern": 150, "hr": 130, "horloge": 105, "datum": 100}
            for c, h in zip(kol, kop):
                self.tv.heading(c, text=h)
                self.tv.column(c, width=ug.px(r, breed.get(c, 80)), minwidth=ug.px(r, 60), anchor="center")
            self.tv.pack(fill="x", padx=6, pady=6)
            # [2026-12-11] overzichtsrapport voor meerdere dagen
            kb = ttk.Frame(ov); kb.pack(fill="x", padx=6)
            self.knop_ov = ttk.Button(kb, text=vt("Overzichtsrapport (alle dagen)", "Overview report (all days)"),
                                      command=self._maak_overzicht, state="disabled")
            self.knop_ov.pack(side="left")
            self.ov_rapport = None
            self.knop_ov_open = ttk.Button(kb, text=vt("Overzicht openen", "Open overview"),
                                           command=lambda: self.ov_rapport and _open(self.ov_rapport), state="disabled")
            self.knop_ov_open.pack(side="left", padx=4)
            self.ov_tekst = tk.Text(ov, height=12, wrap="word", font=("TkDefaultFont", LETTER - 1),
                                    relief="flat", bg="#fbfbfa")
            self.ov_tekst.pack(fill="both", expand=True, padx=6, pady=(0, 6))
            self.ov_tekst.insert("end", vt(
                "Nog geen uitkomst.\n\nWerkwijze: elke minuut van de registratie krijgt de positie van het horloge "
                "en het ERA5-weer van de roostercel (0,1°) op die plek. HESTIA rekent de loop na met de gemeten "
                "snelheid (ook wandelen en pauzes). De horlogetemperatuur wordt naast de lucht- en "
                "bolthermometertemperatuur gezet: de sensor zit tegen de pols in de zon en meet niet de lucht.",
                "No result yet.\n\nMethod: every minute of the recording gets the watch position and the ERA5 "
                "weather of the grid cell (0.1°) at that place. HESTIA recomputes the run with the measured "
                "speed (walking and breaks included). The watch temperature is set beside the air and globe "
                "temperature: the sensor sits against the wrist in the sun and does not measure the air."))
            self.ov_tekst.config(state="disabled")

        # ----------------------------------------------------------- invoer
        def _voeg_toe(self):
            paden = filedialog.askopenfilenames(title=vt("FIT-bestanden kiezen", "Choose FIT files"),
                                                filetypes=[("FIT", "*.fit *.FIT"), (vt("Alle", "All"), "*.*")])
            for p in paden:
                p = Path(p)
                if p not in self.bestanden:
                    self.bestanden.append(p)
            self._ververs_lijst()

        def _verwijder(self):
            for i in reversed(self.lst.curselection()):
                del self.bestanden[i]
            self._ververs_lijst()

        def _ververs_lijst(self):
            self.lst.delete(0, "end")
            for p in self.bestanden:
                self.lst.insert("end", p.name)
            self.lbl_status.config(text=vt(f"{len(self.bestanden)} bestand(en) gekozen.",
                                           f"{len(self.bestanden)} file(s) chosen."))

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

        def _persoon(self):
            return {
                "code": "".join(c for c in self.v["code"].get() if c.isalnum() or c in "-_") or "L",
                "geslacht": self.v["geslacht"].get(),
                "leeftijd": self._getal("leeftijd", True), "lengte_cm": self._getal("lengte_cm", True),
                "gewicht_kg": self._getal("gewicht_kg", True), "kleding": self.v["kleding"].get(),
                "hitte_gewend": bool(self.v_hitte.get()), "vo2max": self._getal("vo2max"),
                "hr_max": self._getal("hr_max"), "hr_rust": self._getal("hr_rust"),
                "drank_ml": self._getal("drank_ml"),
                "toelichting": self.txt_toel.get("1.0", "end").strip() or None,
            }

        # ----------------------------------------------------------- rekenen
        def _start(self):
            if self.bezig:
                return
            if not self.bestanden:
                messagebox.showinfo("FIT", vt("Kies eerst een of meer FIT-bestanden.", "Choose one or more FIT files first."))
                return
            try:
                persoon = self._persoon()
                runs = self._getal("runs", True, int)
            except ValueError as e:
                messagebox.showerror(vt("Invoer", "Input"), str(e))
                return
            ond = self.v["ondergrond"].get().split(" (")[0]
            opties = fr.Opties(ondergrond=ond, helling=bool(self.v_helling.get()),
                               n_ensemble=max(5, min(200, runs)))
            uitmap = Path(self.v["uitmap"].get())
            opties.cache = str(uitmap / "weer_cache")
            self.bezig = True
            self.stop.clear()
            self.knop.config(state="disabled")
            self.resultaten = []
            if hasattr(self, "knop_ov"):
                self.knop_ov.config(state="disabled"); self.knop_ov_open.config(state="disabled")
            for i in self.tv.get_children():
                self.tv.delete(i)
            for t in self.nb.tabs()[1:]:
                self.nb.forget(t)
            threading.Thread(target=self._werk, args=(list(self.bestanden), persoon, opties, uitmap),
                             daemon=True).start()

        def _werk(self, bestanden, persoon, opties, uitmap):
            n = len(bestanden)
            for i, pad in enumerate(sorted(bestanden), 1):
                if self.stop.is_set():
                    break
                p = dict(persoon, code=f"{persoon['code']}{i:02d}" if n > 1 else persoon["code"])

                def zeg(f, t, i=i):
                    self.q.put(("voortgang", ((i - 1) + f) / n, f"{pad.name}: {t}"))
                try:
                    g = fr.analyseer(pad, p, uitmap, opties, voortgang=zeg)
                    g["bron"] = pad.name
                    g["uitvoer"] = fr.maak_uitvoer(g)
                    self.q.put(("klaar", g))
                except Exception as e:
                    self.q.put(("fout", pad.name, f"{type(e).__name__}: {e}", traceback.format_exc()))
            self.q.put(("einde",))

        def _lees_wachtrij(self):
            try:
                while True:
                    m = self.q.get_nowait()
                    if m[0] == "voortgang":
                        self.pb["value"] = m[1]
                        self.lbl_status.config(text=m[2])
                    elif m[0] == "klaar":
                        self.resultaten.append(m[1])
                        self._toon(m[1])
                    elif m[0] == "fout":
                        self.lbl_status.config(text=vt(f"{m[1]}: mislukt ({m[2]})", f"{m[1]}: failed ({m[2]})"))
                        print(m[3])
                        messagebox.showerror("FIT", vt(f"{m[1]} kon niet worden geanalyseerd:\n{m[2]}",
                                                       f"{m[1]} could not be analysed:\n{m[2]}"))
                    elif m[0] == "einde":
                        self.bezig = False
                        self.knop.config(state="normal")
                        self.pb["value"] = 1.0
                        self.lbl_status.config(text=vt(f"Klaar: {len(self.resultaten)} bestand(en). Uitvoer in "
                                                       f"{self.v['uitmap'].get()}",
                                                       f"Done: {len(self.resultaten)} file(s). Output in "
                                                       f"{self.v['uitmap'].get()}"))
                        self._overzicht_tekst()
                        if len(self.resultaten) >= 2:
                            self.knop_ov.config(state="normal")
                            self._maak_overzicht()
            except queue.Empty:
                pass
            if self.root.winfo_exists():
                self.root.after(150, self._lees_wachtrij)

        # ------------------------------------------------------------ tonen
        def _toon(self, g):
            e, w, m, h, ho = g["etappe"], g["weer"], g["model"], g["hartslag"], g.get("horloge", {})
            self.tv.insert("", "end", values=(
                g["datum"], g["code"], nl(e["afstand_km"], 1),
                f"{e['duur_min'] // 60}:{e['duur_min'] % 60:02d}", e["stilstand_min"],
                nl(w["T_max"], 1), nl(w["WBGT_max"], 1), nl(ho.get("max", float("nan")), 1),
                f"{nl(m['kern_max'], 2)} ({nl(m['kern_max_lo'], 1)}–{nl(m['kern_max_hi'], 1)})",
                f"{nl(h['bias'], 0)} (±{nl(h['mae'], 0)})", nl(m.get("netto_pct", m["vocht_pct"]), 1)))
            tab = ttk.Frame(self.nb)
            self.nb.add(tab, text=f"{g['datum']} · {g['code']}")
            kop = ttk.Frame(tab)
            kop.pack(fill="x")
            ttk.Button(kop, text=vt("Word-rapport openen", "Open Word report"),
                       command=lambda: _open(g["uitvoer"]["rapport"])).pack(side="left", padx=4, pady=4)
            ttk.Button(kop, text=vt("Excel openen", "Open Excel"),
                       command=lambda: _open(g["uitvoer"]["excel"])).pack(side="left", padx=4)
            ttk.Button(kop, text=vt("Map openen", "Open folder"),
                       command=lambda: _open(Path(g["stam"]).parent)).pack(side="left", padx=4)
            tg = ug.Tegels(tab, LETTER)
            tg.pack(fill="x", padx=4, pady=2)
            tg.zet([
                {"titel": vt("Afstand · duur", "Distance · duration"),
                 "waarde": f"{nl(e['afstand_km'], 1)} km · {e['duur_min'] // 60}:{e['duur_min'] % 60:02d}",
                 "sub": vt(f"{e['stilstand_min']} min stil; {g['start']}–{g['eind']}",
                           f"{e['stilstand_min']} min still; {g['start']}–{g['eind']}"), "kleur": "#888780"},
                {"titel": vt("Lucht · WBGT (max)", "Air · WBGT (max)"),
                 "waarde": f"{nl(w['T_max'], 1)} · {nl(w['WBGT_max'], 1)} °C",
                 "sub": vt(f"bolthermometer tot {nl(w['bol_max'], 1)} °C", f"globe up to {nl(w['bol_max'], 1)} °C"),
                 "kleur": "#eb6834"},
                {"titel": vt("Horloge (max)", "Watch (max)"),
                 "waarde": f"{nl(ho.get('max', float('nan')), 1)} °C",
                 "sub": vt(f"in de zon gem. {nl(ho.get('verschil_lucht_zon', float('nan')), 1)} °C boven de lucht",
                           f"in sun avg. {nl(ho.get('verschil_lucht_zon', float('nan')), 1)} °C above air"),
                 "kleur": "#2c2c2a"},
                {"titel": vt("Kern max (model)", "Core max (model)"), "waarde": f"{nl(m['kern_max'], 2)} °C",
                 "sub": f"95 %: {nl(m['kern_max_lo'], 2)}–{nl(m['kern_max_hi'], 2)}", "kleur": "#2a78d6"},
                {"titel": vt("Hartslag model − meting", "Heart rate model − measured"),
                 "waarde": f"{nl(h['bias'], 0)} /min",
                 "sub": vt(f"gemiddeld; per minuut ±{nl(h['mae'], 0)}. Model {h.get('model_op_max_min', 0)} min "
                           f"op zijn maximum",
                           f"mean; per minute ±{nl(h['mae'], 0)}. Model {h.get('model_op_max_min', 0)} min "
                           f"at its maximum"),
                 "kleur": "#1baf7a"},
                {"titel": vt("Netto vochttekort (model)", "Net fluid deficit (model)"),
                 "waarde": f"{nl(m.get('netto_pct', m['vocht_pct']), 1)} %",
                 "sub": vt(f"zweet {nl(m['vocht_pct'], 1)} % − gedronken {nl(m.get('drank_pct', 0), 1)} %"
                           if g["persoon"].get("drank_ml") else "zonder drinken (niet opgegeven)",
                           f"sweat {nl(m['vocht_pct'], 1)} % − drunk {nl(m.get('drank_pct', 0), 1)} %"
                           if g["persoon"].get("drank_ml") else "without drinking (not stated)"),
                 "kleur": "#4a3aa7"},
            ], vt(f"Weer: {len(w['cellen'])} roostercel(len), kustcorrectie: "
                  f"{w['cellen'][0]['kustcorrectie'] if w['cellen'] else '–'}. VO2max {g['vo2max_bron']} "
                  f"{nl(g['vo2max'][g['vo2max_bron']], 1)}.",
                  f"Weather: {len(w['cellen'])} grid cell(s), coastal correction: "
                  f"{w['cellen'][0]['kustcorrectie'] if w['cellen'] else '–'}. VO2max {g['vo2max_bron']} "
                  f"{nl(g['vo2max'][g['vo2max_bron']], 1)}."))
            sub = ttk.Notebook(tab)
            sub.pack(fill="both", expand=True)
            for naam, maak, maat in ((vt("Kaart", "Map"), fr.figuur_kaart, (9, 6.5)),
                                     (vt("Verloop", "Time course"), fr.figuur_verloop, (9, 6.5)),
                                     (vt("Route", "Route"), fr.figuur_route, (9, 6.5)),
                                     (vt("Hartreserve", "Cardiac reserve"), fr.figuur_hartreserve, (9, 6.5)),
                                     (vt("Hittezones", "Heat zones"), fr.figuur_zones, (9, 4.6)),
                                     (vt("Zweten/drinken", "Sweat/drink"), fr.figuur_vocht, (9, 5))):
                fr_ = ttk.Frame(sub)
                sub.add(fr_, text=naam)
                fig = Figure(figsize=maat)
                maak(g, fig)
                c = FigureCanvasTkAgg(fig, master=fr_)
                c.get_tk_widget().pack(fill="both", expand=True)
                c.draw_idle()

        def _maak_overzicht(self):
            """[2026-12-11] Eén rapport over alle geanalyseerde dagen."""
            if len(self.resultaten) < 2:
                return
            try:
                uit = fr.maak_overzicht(self.resultaten, self.v["uitmap"].get(),
                                        code=self.v["code"].get().strip() or None)
                self.ov_rapport = uit["rapport"]
                self.knop_ov_open.config(state="normal")
                self.lbl_status.config(text=vt(f"Overzichtsrapport: {Path(uit['rapport']).name}",
                                               f"Overview report: {Path(uit['rapport']).name}"))
            except Exception as fout:
                messagebox.showerror("FIT", vt(f"Overzicht mislukt:\n{fout}", f"Overview failed:\n{fout}"))

        def _overzicht_tekst(self):
            if not self.resultaten:
                return
            t = self.ov_tekst
            t.config(state="normal")
            t.delete("1.0", "end")
            for g in self.resultaten:
                ho, h, m = g.get("horloge", {}), g["hartslag"], g["model"]
                t.insert("end", f"{g['datum']} ({g['bron']}): ")
                if ho:
                    t.insert("end", vt(
                        f"horloge tot {nl(ho['max'], 1)} °C, lucht (ERA5) tot {nl(ho['lucht_max'], 1)} °C, "
                        f"bolthermometer tot {nl(ho['bol_max'], 1)} °C. ",
                        f"watch up to {nl(ho['max'], 1)} °C, air (ERA5) up to {nl(ho['lucht_max'], 1)} °C, "
                        f"globe up to {nl(ho['bol_max'], 1)} °C. "))
                t.insert("end", vt(
                    f"Model-hartslag gemiddeld {nl(h['bias'], 0)} /min t.o.v. de meting (per minuut "
                    f"±{nl(h['mae'], 0)}; model {h.get('model_op_max_min', 0)} min op zijn maximum, horloge "
                    f"{h.get('gemeten_boven_90pct_max_min', 0)} min boven 90 % daarvan); kern (model) tot "
                    f"{nl(m['kern_max'], 2)} °C.\n",
                    f"Model heart rate on average {nl(h['bias'], 0)} /min vs measured (per minute "
                    f"±{nl(h['mae'], 0)}; model {h.get('model_op_max_min', 0)} min at its maximum, watch "
                    f"{h.get('gemeten_boven_90pct_max_min', 0)} min above 90 % of it); core (model) up to "
                    f"{nl(m['kern_max'], 2)} °C.\n"))
            t.insert("end", vt(
                "\nLezen: ligt de model-hartslag steeds onder de meting, dan rekent het model met te weinig "
                "inspanning (zand, rugzak) of een te hoge fitheid; kies dan een zwaardere ondergrond of geef "
                "het gewicht met bepakking op en reken opnieuw (het weer staat dan al in de cache). Zit het "
                "model lang op zijn maximale hartslag terwijl het horloge dat niet laat zien, dan rekent het "
                "model te veel belasting: een te zware ondergrond, een te lage VO2max, of te veel "
                "huiddoorbloeding in de hitte. Een hartreserve onder nul is dan een modeluitkomst.",
                "\nReading: if the model heart rate stays below the measurement, the model uses too little effort "
                "(sand, backpack) or too high a fitness; choose a heavier surface or enter the weight with pack "
                "and run again (the weather is then already in the cache). If the model sits at its maximum heart "
                "rate for long while the watch does not, the model computes too much strain: too heavy a surface, "
                "too low a VO2max, or too much skin blood flow in the heat. A cardiac reserve below zero is then "
                "a model outcome."))
            t.config(state="disabled")

        def _sluit(self):
            self.stop.set()
            self.root.destroy()

    root = tk.Tk()
    app = App(root)
    if na_start is not None:
        na_start(app, root)
    root.mainloop()


if __name__ == "__main__":
    os.chdir(HIER)
    _start_ui()
