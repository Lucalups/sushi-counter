"""Sushi Counter: conta i pezzi di sushi e conserva il record personale.

Progetto personale in Python/Tkinter, pensato per PyDroid 3 su telefono e
tablet. L'interfaccia si adatta alla larghezza disponibile: su schermi stretti
le categorie sono disposte su tre righe, così Roll e Nigiri non vengono
schiacciati.
"""

import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox
from typing import Any

try:
    CARTELLA_APP = Path(__file__).resolve().parent
except NameError:  # Utile se il codice viene incollato in una console.
    CARTELLA_APP = Path.cwd()

FILE_DATI = CARTELLA_APP / "sushi_record_pro.json"

SFONDO = "#12141d"
SUPERFICIE = "#1e222d"
SUPERFICIE_ATTIVA = "#2f3542"
TESTO = "#ffffff"
TESTO_SECONDARIO = "#a4b0be"
TESTO_MUTED = "#747d8c"
ORO = "#f1c40f"
CIANO = "#00cec9"
BLU = "#0984e3"
BLU_ATTIVO = "#74b9ff"


def _intero_non_negativo(valore: Any) -> int:
    """Restituisce un intero >= 0, oppure 0 se il valore non è valido."""
    if isinstance(valore, bool):
        return 0
    try:
        return max(0, int(valore))
    except (TypeError, ValueError):
        return 0


def carica_dati(categorie: list[str]) -> dict[str, Any]:
    """Carica record e sessione, tollerando file assenti o danneggiati."""
    dati_default: dict[str, Any] = {
        "record_totale": 0,
        "conteggi": {categoria: 0 for categoria in categorie},
    }

    try:
        with FILE_DATI.open("r", encoding="utf-8") as file:
            dati = json.load(file)
    except (OSError, json.JSONDecodeError):
        return dati_default

    if not isinstance(dati, dict):
        return dati_default

    conteggi_salvati = dati.get("conteggi", {})
    if not isinstance(conteggi_salvati, dict):
        conteggi_salvati = {}

    return {
        "record_totale": _intero_non_negativo(dati.get("record_totale", 0)),
        "conteggi": {
            categoria: _intero_non_negativo(conteggi_salvati.get(categoria, 0))
            for categoria in categorie
        },
    }


def salva_dati(dati: dict[str, Any]) -> None:
    """Salva i dati in JSON senza bloccare l'app in caso di errore."""
    try:
        with FILE_DATI.open("w", encoding="utf-8") as file:
            json.dump(dati, file, ensure_ascii=False, indent=2)
    except OSError:
        pass


class ModernSushiCounter:
    """Interfaccia principale del Sushi Counter."""

    CATEGORIE = {
        "Roll": "#ff5252",
        "Nigiri": "#ffb142",
        "Temaki": "#2ed573",
        "Hosomaki": "#3498db",
        "Sashimi": "#9b59b6",
        "Gunkan": "#e84393",
        "Fritti": "#e67e22",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Sushi Counter Pro")
        self.root.geometry("390x760")
        self.root.minsize(320, 560)
        self.root.configure(bg=SFONDO)

        self.dati = carica_dati(list(self.CATEGORIE))
        self.record_iniziale = self.dati["record_totale"]
        self.tipi_sushi = {
            categoria: {
                "conteggio": self.dati["conteggi"][categoria],
                "colore": colore,
            }
            for categoria, colore in self.CATEGORIE.items()
        }
        self.categoria_attiva = "Roll"
        self._larghezza_precedente = 0

        self.crea_interfaccia()
        self.root.bind("<Configure>", self._adatta_interfaccia)
        self.root.bind("+", lambda _event: self.aggiungi_pezzo())
        self.root.bind("-", lambda _event: self.rimuovi_pezzo())

    def crea_interfaccia(self) -> None:
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        # Header
        header_frame = tk.Frame(self.root, bg=SFONDO)
        header_frame.grid(row=0, column=0, sticky="ew", padx=8, pady=(10, 6))
        header_frame.grid_columnconfigure(0, weight=1)

        self.lbl_titolo = tk.Label(
            header_frame,
            text="SUSHI COUNTER",
            font=("Helvetica", 13, "bold"),
            fg=TESTO,
            bg=SFONDO,
            anchor="w",
        )
        self.lbl_titolo.grid(row=0, column=0, sticky="w")

        self.lbl_record_storico = tk.Label(
            header_frame,
            text="",
            font=("Helvetica", 9, "bold"),
            fg=ORO,
            bg=SUPERFICIE,
            padx=10,
            pady=6,
        )
        self.lbl_record_storico.grid(row=0, column=1, sticky="e")
        self.lbl_record_storico.config(cursor="hand2")
        self.lbl_record_storico.bind("<Button-1>", self.chiedi_reset_record)

        # Categorie su tre righe: 3 + 2 + 2. Su telefono restano
        # leggibili e toccabili; su tablet si allargano senza deformarsi.
        self.tab_frame = tk.Frame(self.root, bg=SFONDO)
        tab_frame = self.tab_frame
        tab_frame.grid(row=1, column=0, sticky="ew", padx=4, pady=3)
        for colonna in range(6):
            tab_frame.grid_columnconfigure(colonna, weight=1, uniform="tab")

        posizioni = {
            "Roll": (0, 0, 2),
            "Nigiri": (0, 2, 2),
            "Temaki": (0, 4, 2),
            "Hosomaki": (1, 0, 3),
            "Sashimi": (1, 3, 3),
            "Gunkan": (2, 0, 3),
            "Fritti": (2, 3, 3),
        }

        self.tab_buttons: dict[str, tk.Button] = {}
        for categoria, (riga, colonna, span) in posizioni.items():
            pulsante = tk.Button(
                tab_frame,
                text=categoria,
                font=("Helvetica", 10, "bold"),
                bg=SUPERFICIE,
                fg=TESTO_SECONDARIO,
                activebackground=SUPERFICIE_ATTIVA,
                activeforeground=TESTO,
                bd=0,
                relief="flat",
                cursor="hand2",
                pady=9,
                command=lambda c=categoria: self.cambia_categoria(c),
            )
            pulsante.grid(
                row=riga,
                column=colonna,
                columnspan=span,
                sticky="ew",
                padx=2,
                pady=2,
            )
            self.tab_buttons[categoria] = pulsante

        # Card centrale
        self.card_frame = tk.Frame(self.root, bg=SUPERFICIE)
        self.card_frame.grid(
            row=2, column=0, sticky="nsew", padx=6, pady=(6, 5)
        )
        self.card_frame.grid_columnconfigure(0, weight=1)
        self.card_frame.grid_rowconfigure(2, weight=1)

        self.barra_colore = tk.Frame(self.card_frame, height=6)
        self.barra_colore.grid(row=0, column=0, sticky="ew")

        self.lbl_cat_attiva = tk.Label(
            self.card_frame,
            text="",
            font=("Helvetica", 12, "bold"),
            fg=TESTO,
            bg=SUPERFICIE,
        )
        self.lbl_cat_attiva.grid(row=1, column=0, pady=(16, 2))

        self.lbl_conteggio_cat = tk.Label(
            self.card_frame,
            text="0",
            font=("Helvetica", 64, "bold"),
            fg=TESTO,
            bg=SUPERFICIE,
        )
        self.lbl_conteggio_cat.grid(row=2, column=0, sticky="nsew")

        tk.Label(
            self.card_frame,
            text="pezzi in questa categoria",
            font=("Helvetica", 10),
            fg=TESTO_MUTED,
            bg=SUPERFICIE,
        ).grid(row=3, column=0, pady=(0, 12))

        pulsanti_conteggio = tk.Frame(self.card_frame, bg=SUPERFICIE)
        pulsanti_conteggio.grid(row=4, column=0, sticky="ew", padx=8, pady=(0, 12))
        pulsanti_conteggio.grid_columnconfigure(0, weight=1)
        pulsanti_conteggio.grid_columnconfigure(1, weight=3)

        self.btn_rimuovi = tk.Button(
            pulsanti_conteggio,
            text="−1",
            font=("Helvetica", 13, "bold"),
            bg=SUPERFICIE_ATTIVA,
            fg=TESTO,
            activebackground=TESTO_MUTED,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=12,
            command=self.rimuovi_pezzo,
        )
        self.btn_rimuovi.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.btn_aggiungi = tk.Button(
            pulsanti_conteggio,
            text="+ AGGIUNGI PEZZO",
            font=("Helvetica", 13, "bold"),
            fg=TESTO,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=12,
            command=self.aggiungi_pezzo,
        )
        self.btn_aggiungi.grid(row=0, column=1, sticky="ew")

        # Totale live
        self.lbl_totale_generale = tk.Label(
            self.root,
            text="",
            font=("Helvetica", 12, "bold"),
            fg=CIANO,
            bg=SFONDO,
        )
        self.lbl_totale_generale.grid(row=3, column=0, pady=(4, 2))

        # Azioni finali
        self.action_frame = tk.Frame(self.root, bg=SFONDO)
        action_frame = self.action_frame
        action_frame.grid(row=4, column=0, sticky="ew", padx=6, pady=(3, 10))

        self.btn_riepilogo = tk.Button(
            action_frame,
            text="FINE MANGIATA  •  RIEPILOGO",
            font=("Helvetica", 11, "bold"),
            bg=BLU,
            fg=TESTO,
            activebackground=BLU_ATTIVO,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=11,
            command=self.mostra_riepilogo,
        )
        self.btn_riepilogo.pack(fill="x", pady=(0, 6))

        self.btn_reset = tk.Button(
            action_frame,
            text="Nuova sessione / Reset",
            font=("Helvetica", 10),
            bg=SUPERFICIE_ATTIVA,
            fg=TESTO_SECONDARIO,
            activebackground=TESTO_MUTED,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self.reset_tutto,
        )
        self.btn_reset.pack(fill="x")

        self.cambia_categoria("Roll")
        self.aggiorna_totale_generale(salva=False)

    def _adatta_interfaccia(self, event: tk.Event) -> None:
        """Regola font e spazi quando cambia la larghezza della finestra."""
        if event.widget is not self.root:
            return

        larghezza = event.width
        altezza = max(1, event.height)
        schermo_largo = larghezza >= 700 and larghezza / altezza > 0.65
        if abs(larghezza - self._larghezza_precedente) < 24:
            return
        self._larghezza_precedente = larghezza

        if schermo_largo:  # Tablet / finestra larga
            font_tab = 13
            font_titolo = 18
            font_numero = 84
            pady_tab = 13
        elif larghezza >= 430:  # Telefono
            font_tab = 11
            font_titolo = 13
            font_numero = 70
            pady_tab = 10
        else:  # Telefono stretto
            font_tab = 10
            font_titolo = 12
            font_numero = 58
            pady_tab = 9

        margine = 48 if schermo_largo else 6
        self.tab_frame.grid_configure(padx=margine - 2)
        self.card_frame.grid_configure(padx=margine)
        self.action_frame.grid_configure(padx=margine)

        self.lbl_titolo.config(font=("Helvetica", font_titolo, "bold"))
        self.lbl_conteggio_cat.config(font=("Helvetica", font_numero, "bold"))
        for pulsante in self.tab_buttons.values():
            pulsante.config(font=("Helvetica", font_tab, "bold"), pady=pady_tab)

    def cambia_categoria(self, categoria: str) -> None:
        self.categoria_attiva = categoria

        for nome, pulsante in self.tab_buttons.items():
            if nome == categoria:
                pulsante.config(
                    bg=self.tipi_sushi[nome]["colore"],
                    fg=TESTO,
                    activebackground=self.tipi_sushi[nome]["colore"],
                )
            else:
                pulsante.config(
                    bg=SUPERFICIE,
                    fg=TESTO_SECONDARIO,
                    activebackground=SUPERFICIE_ATTIVA,
                )

        colore = self.tipi_sushi[categoria]["colore"]
        self.barra_colore.config(bg=colore)
        self.lbl_cat_attiva.config(text=f"CATEGORIA: {categoria.upper()}")
        self.btn_aggiungi.config(bg=colore, activebackground=colore)
        self.aggiorna_grafica_valori()

    def aggiungi_pezzo(self) -> None:
        self.tipi_sushi[self.categoria_attiva]["conteggio"] += 1
        self.aggiorna_grafica_valori()
        self.aggiorna_totale_generale()

    def rimuovi_pezzo(self) -> None:
        conteggio = self.tipi_sushi[self.categoria_attiva]["conteggio"]
        if conteggio == 0:
            return
        self.tipi_sushi[self.categoria_attiva]["conteggio"] = conteggio - 1
        self.aggiorna_grafica_valori()
        self.aggiorna_totale_generale()

    def aggiorna_grafica_valori(self) -> None:
        valore = self.tipi_sushi[self.categoria_attiva]["conteggio"]
        self.lbl_conteggio_cat.config(text=str(valore))
        self.btn_rimuovi.config(state="normal" if valore else "disabled")

        for categoria, pulsante in self.tab_buttons.items():
            conteggio = self.tipi_sushi[categoria]["conteggio"]
            pulsante.config(text=f"{categoria}\n{conteggio}")

    def totale_sessione(self) -> int:
        return sum(dati["conteggio"] for dati in self.tipi_sushi.values())

    def aggiorna_totale_generale(self, salva: bool = True) -> None:
        totale = self.totale_sessione()
        record = max(self.record_iniziale, totale)
        self.dati["record_totale"] = record
        self.dati["conteggi"] = {
            categoria: dati["conteggio"]
            for categoria, dati in self.tipi_sushi.items()
        }

        self.lbl_totale_generale.config(text=f"Totale pezzi ora: {totale}")
        self.lbl_record_storico.config(text=f"★ Record: {record}")

        if salva:
            salva_dati(self.dati)

    def mostra_riepilogo(self) -> None:
        totale = self.totale_sessione()
        if totale == 0:
            messagebox.showinfo("Riepilogo", "Nessun pezzo registrato finora!")
            return

        righe = [
            "SCONTRINO SUSHI FINALE",
            f"Totale complessivo: {totale} pezzi",
            "------------------------------",
        ]
        for categoria, dati in self.tipi_sushi.items():
            percentuale = round((dati["conteggio"] / totale) * 100, 1)
            righe.append(
                f"- {categoria}: {dati['conteggio']} pezzi ({percentuale}%)"
            )
        righe.append("------------------------------")

        if totale > self.record_iniziale:
            righe.append("NUOVO RECORD BATTUTO!")
        elif totale == self.record_iniziale and totale > 0:
            righe.append("Record storico pareggiato!")
        else:
            righe.append(f"Record storico: {self.record_iniziale} pezzi.")

        messagebox.showinfo("Riepilogo Mangiata", "\n".join(righe))

    def _finestra_conferma(
        self,
        titolo: str,
        testo: str,
        testo_conferma: str,
        colore_conferma: str,
        azione,
    ) -> None:
        """Popup stretto e lungo, così resta dentro i bordi del telefono."""
        finestra = tk.Toplevel(self.root)
        finestra.title(titolo)
        finestra.configure(bg=SFONDO)
        finestra.transient(self.root)
        finestra.grab_set()
        finestra.resizable(False, False)

        larghezza_root = max(320, self.root.winfo_width())
        altezza_root = max(560, self.root.winfo_height())
        larghezza = min(720, max(300, int(larghezza_root * 0.68)))
        altezza = min(1150, max(430, int(altezza_root * 0.62)))
        x = self.root.winfo_rootx() + max(
            0, (larghezza_root - larghezza) // 2
        )
        y = self.root.winfo_rooty() + max(
            30, int(altezza_root * 0.16)
        )
        finestra.geometry(f"{larghezza}x{altezza}+{x}+{y}")

        tk.Label(
            finestra,
            text=titolo,
            font=("Helvetica", 16, "bold"),
            fg=colore_conferma,
            bg=SFONDO,
            justify="center",
            wraplength=larghezza - 40,
        ).pack(pady=(34, 18), padx=20)

        tk.Label(
            finestra,
            text=testo,
            font=("Helvetica", 11),
            fg=TESTO,
            bg=SFONDO,
            justify="center",
            wraplength=larghezza - 48,
        ).pack(pady=(0, 28), padx=24)

        pulsanti = tk.Frame(finestra, bg=SFONDO)
        pulsanti.pack(fill="x", padx=28)

        tk.Button(
            pulsanti,
            text="Annulla",
            font=("Helvetica", 12, "bold"),
            bg=SUPERFICIE_ATTIVA,
            fg=TESTO,
            activebackground=TESTO_MUTED,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=14,
            command=finestra.destroy,
        ).pack(fill="x", pady=8)

        def conferma() -> None:
            azione()
            finestra.destroy()

        tk.Button(
            pulsanti,
            text=testo_conferma,
            font=("Helvetica", 12, "bold"),
            bg=colore_conferma,
            fg=TESTO,
            activebackground=colore_conferma,
            activeforeground=TESTO,
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=14,
            command=conferma,
        ).pack(fill="x", pady=8)

    def chiedi_reset_record(self, _event=None) -> None:
        """Chiede conferma prima di azzerare il record storico."""

        def conferma_reset() -> None:
            totale = self.totale_sessione()
            self.record_iniziale = totale
            self.dati["record_totale"] = totale
            self.aggiorna_totale_generale()

        self._finestra_conferma(
            "RESETTARE\nIL RECORD?",
            "Il record storico verrà azzerato.\n"
            "La sessione attuale non verrà cancellata.",
            "Resetta",
            "#ff3b30",
            conferma_reset,
        )

    def reset_tutto(self) -> None:
        if self.totale_sessione() == 0:
            return

        def conferma_reset() -> None:
            for dati in self.tipi_sushi.values():
                dati["conteggio"] = 0

            # La nuova sessione riparte dal record già raggiunto.
            self.record_iniziale = self.dati["record_totale"]
            self.aggiorna_grafica_valori()
            self.aggiorna_totale_generale()

        self._finestra_conferma(
            "NUOVA\nSESSIONE?",
            "Vuoi azzerare i conteggi?\n"
            "Il record storico non verrà cancellato.",
            "Azzera",
            BLU,
            conferma_reset,
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernSushiCounter(root)
    root.mainloop()
