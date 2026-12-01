from datetime import datetime
import database
from pathlib import Path
from flask import Flask, render_template, request, redirect
from servo.servo_programm_start import ProgrammStart
from database import *

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=BASE_DIR / "templates",
    static_folder=BASE_DIR / "static"
)

# Einfacher Zwischenspeicher für den aktuellen Systemzustand
system_status = {
    "laeuft": False,
    "fehler": False,
    "fehler_text": "Kein Fehler"
}

@app.route("/", methods=["GET", "POST"])
def index():
    # Daten für die rechte Spalte aus der Datenbank holen
    alle_programme = database.get_all_programs()
    durchlaeufe = database.get_letzte_durchlaeufe()
    logs = database.get_letzte_logs()


    # Für das Dropdown menü bei der Programmauswahl 
    ausgewaehlt = None
    if request.method == "POST":
        programm_id = request.form.get("programm_id")
        if programm_id:
            ausgewaehlt = database.get_program_by_id(int(programm_id))

        # FÜr starten und beenden des Programmes mit dem Status 
        button = request.form.get("start_stop")
        if button == "start":
            zyklen = request.form.get("programm_zyklen")
            endlos = request.form.get("endless")
            system_status["laeuft"] = True
            system_status["fehler"] = False
            system_status["fehler_text"] = "Kein Fehler"
            print(f"Start gedrückt! Programm-ID: {programm_id}, Zyklen: {zyklen}, Endlos: {endlos}")
            programm_start = ProgrammStart()


            programm_start.programmausführen(database.get_program_step_by_program_id(int(programm_id)))

        elif button == "stop":
            system_status["laeuft"] = False
            print("Stop Button wurde geklickt!")

    return render_template("index.html", programme=alle_programme, ausgewaehlt=ausgewaehlt, status=system_status, durchlaeufe=durchlaeufe, logs=logs)

# Route und Funktion für den Not-Aus
@app.route("/not-aus", methods=["POST"])
def not_aus():
    print("Not-Aus wurde betätigt")
    return redirect("/")

# Route und Funktion für die häufigen Programme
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



def current_time() -> str:
    """Aktueller Zeitpunkt als ISO-Text (SQLite speichert Datum/Zeit als Text)."""
    return  datetime.now().isoformat(timespec="seconds")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)