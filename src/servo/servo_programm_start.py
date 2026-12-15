import time
from servo.dynamixelBus import DynamixelBus
from dcs import ProgrammschrittDC


class ProgrammStart:

    bus: DynamixelBus

    def __init__(self):
        self.bus = DynamixelBus()
        self.gestoppt = False

    def stoppen(self):
        """Setzt das Stop-Signal, damit die laufende Bewegung sauber abgebrochen wird."""
        self.gestoppt = True

    def programmausführen(
        self,
        programmschritte: list[ProgrammschrittDC],
        zyklen: int = 1,
        endlos: bool = False
    ):
        """
        Führt alle Programmschritte aus der Datenbank aus.
        Unterstützt eine feste Anzahl an Zyklen oder eine Endlosschleife.
        """
        try:
            durchlauf = 0

            # Schleife läuft bis Stop gedrückt wurde oder alle Zyklen fertig sind (bei endlos=True unbegrenzt)
            while not self.gestoppt and (endlos or durchlauf < zyklen):
                durchlauf += 1
                if endlos:
                    print(f"Starte Durchlauf {durchlauf} (Endlosschleife)")
                else:
                    print(f"Starte Durchlauf {durchlauf} von {zyklen}")

                letzte_schritt_id = None
                letzte_dauer_ms = 0

                for schritt in programmschritte:
                    if self.gestoppt:
                        print("Programm wurde gestoppt.")
                        break

                    # Wenn eine neue Pose (neue schritt_id) beginnt, erst die Wartezeit der vorherigen Pose abwarten
                    if letzte_schritt_id is not None and schritt.schritt_id != letzte_schritt_id:
                        if letzte_dauer_ms > 0:
                            time.sleep(letzte_dauer_ms / 1000.0)

                    servo = self.bus.get_servo(schritt.servo_id)
                    if servo:
                        servo.move(position=schritt.zielposition, speed=schritt.geschwindigkeit)

                    letzte_schritt_id = schritt.schritt_id
                    letzte_dauer_ms = schritt.dauer_ms

                # Nach der letzten Pose eines Durchlaufs noch kurz warten, bevor der nächste Zyklus startet
                if not self.gestoppt and letzte_dauer_ms > 0:
                    time.sleep(letzte_dauer_ms / 1000.0)

        except KeyboardInterrupt:
            print("Beende das Programm...")
        finally:
            # Trenne die Verbindung, aber lasse das Drehmoment (Haltemoment) aktiv
            self.bus.disconnect(wait_for_servos=True, disable_torque=False)