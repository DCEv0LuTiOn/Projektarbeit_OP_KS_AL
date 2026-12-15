import threading
import database
from pathlib import Path
from flask import Flask, render_template, request, redirect
from servo.servo_programm_start import ProgrammStart
from database import *

# Basisverzeichnis von server.py bestimmen (damit templates/ und static/ immer gefunden werden)
BASE_DIR = Path(__file__).resolve().parent

# Flask-App initialisieren
app = Flask(
    __name__,
    template_folder=BASE_DIR / "templates",
    static_folder=BASE_DIR / "static"
)

# Einfacher Zwischenspeicher für den aktuellen Systemzustand (wird in index.html angezeigt)
system_status = {
    "laeuft": False,
    "fehler": False,
    "fehler_text": "Kein Fehler"
}

# Merkt sich das aktuell laufende Programm-Objekt, damit Stop und Not-Aus darauf zugreifen können
aktuelles_programm = None


def programm_im_hintergrund(programm_name: str, schritte: list, zyklen: int = 1, endlos: bool = False):
    """
    Führt die Programmschritte in einem eigenen Thread aus,
    damit die Weboberfläche währenddessen bedienbar bleibt (z. B. für Stop).
    """
    global aktuelles_programm
    try:
        aktuelles_programm = ProgrammStart()
        aktuelles_programm.programmausführen(schritte, zyklen=zyklen, endlos=endlos)

        # Je nachdem ob das Programm gestoppt wurde oder normal durchlief, passenden Log-Eintrag schreiben
        if aktuelles_programm.gestoppt:
            database.create_Log_message(
                LogeintragDC(typ="WARNUNG", nachricht=f"Programm '{programm_name}' wurde gestoppt.")
            )
        else:
            database.create_Log_message(
                LogeintragDC(typ="INFO", nachricht=f"Programm '{programm_name}' abgeschlossen.")
            )
    except Exception as e:
        # Fehler im Status speichern und ins Log schreiben
        system_status["fehler"] = True
        system_status["fehler_text"] = str(e)
        database.create_Log_message(
            LogeintragDC(typ="FEHLER", nachricht=f"Fehler bei '{programm_name}': {e}")
        )
    finally:
        # Status am Ende immer sauber zurücksetzen
        system_status["laeuft"] = False
        aktuelles_programm = None


# Hauptroute der Weboberfläche
@app.route("/", methods=["GET", "POST"])
def index():
    # Ausgewähltes Programm für das Dropdown-Menü
    ausgewaehlt = None

    if request.method == "POST":
        # Ausgewählte Programm-ID aus dem Formular holen
        programm_id = request.form.get("programm_id")
        if programm_id:
            ausgewaehlt = database.get_program_by_id(int(programm_id))

        # Prüfen, ob Start oder Stop geklickt wurde
        button = request.form.get("start_stop")

        if button == "start":
            # Verhindern, dass ein zweites Programm gestartet wird, während schon eines läuft
            if system_status["laeuft"]:
                database.create_Log_message(
                    LogeintragDC(typ="WARNUNG", nachricht="Start abgelehnt: Es läuft bereits ein Programm.")
                )
            # Verhindern, dass ohne ausgewähltes Programm gestartet wird
            elif not programm_id:
                database.create_Log_message(
                    LogeintragDC(typ="WARNUNG", nachricht="Start abgelehnt: Kein Programm ausgewählt.")
                )
            else:
                # Zyklen und Endlosschleife aus dem Formular auslesen
                zyklen_text = request.form.get("programm_zyklen")
                if zyklen_text and zyklen_text.isdigit() and int(zyklen_text) >= 1:
                    zyklen = int(zyklen_text)
                else:
                    zyklen = 1

                endlos = request.form.get("endless") is not None

                # Systemstatus auf "läuft" setzen und alte Fehler zurücksetzen
                system_status["laeuft"] = True
                system_status["fehler"] = False
                system_status["fehler_text"] = "Kein Fehler"

                programm_name = ausgewaehlt.name if ausgewaehlt else f"ID {programm_id}"
                schritte = database.get_program_step_by_program_id(int(programm_id))

                modus_text = "Endlosschleife" if endlos else f"{zyklen} Zyklus/Zyklen"
                print(f"Start gedrückt! Programm-ID: {programm_id}, Modus: {modus_text}")
                database.create_Log_message(
                    LogeintragDC(typ="INFO", nachricht=f"Programm '{programm_name}' gestartet ({modus_text}).")
                )

                # Programm im Hintergrund-Thread starten, damit die Seite nicht blockiert
                thread = threading.Thread(
                    target=programm_im_hintergrund,
                    args=(programm_name, schritte, zyklen, endlos),
                    daemon=True
                )
                thread.start()

        elif button == "stop":
            print("Stop Button wurde geklickt!")
            # Falls gerade ein Programm läuft, das Stop-Signal setzen
            if aktuelles_programm is not None:
                aktuelles_programm.stoppen()

            system_status["laeuft"] = False
            database.create_Log_message(
                LogeintragDC(typ="WARNUNG", nachricht="Stop-Button wurde gedrückt.")
            )

    # Daten für Dropdown und rechte Spalte NACH dem POST aus der Datenbank holen,
    # damit neue Log-Einträge sofort auf der Seite sichtbar sind
    alle_programme = database.get_all_programs()
    durchlaeufe = database.get_letzte_durchlaeufe()
    logs = database.get_letzte_logs()

    return render_template(
        "index.html",
        programme=alle_programme,
        ausgewaehlt=ausgewaehlt,
        status=system_status,
        durchlaeufe=durchlaeufe,
        logs=logs
    )


# Route und Funktion für den Not-Aus
@app.route("/not-aus", methods=["POST"])
def not_aus():
    print("Not-Aus wurde betätigt")
    if aktuelles_programm is not None:
        aktuelles_programm.stoppen()

    system_status["laeuft"] = False
    system_status["fehler"] = True
    system_status["fehler_text"] = "Not-Aus ausgelöst!"
    database.create_Log_message(
        LogeintragDC(typ="FEHLER", nachricht="Not-Aus wurde betätigt!")
    )
    return redirect("/")


# Route und Funktion für die häufigen Programme (Schnellstart-Buttons)
@app.route("/haufige-programme", methods=["POST"])
def bhaufige_programme():
    butten = request.form.get("programe_butten")

    if butten == "p1":
        print("Button P1 wurde geklickt")
    elif butten == "p2":
        print("Button P2 wurde geklickt")
    elif butten == "p3":
        print("Button P3 wurde geklickt")
    elif butten == "p4":
        print("Button P4 wurde geklickt")
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)