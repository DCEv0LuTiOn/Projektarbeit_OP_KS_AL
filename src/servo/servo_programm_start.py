import time
from servo.dynamixelBus import DynamixelBus
from dcs import ProgrammschrittDC

class ProgrammStart:

    bus: DynamixelBus
    def __init__(self):
        self.bus = DynamixelBus()
        self.gestoppt = False

    def stoppen(self):
        self.gestoppt = True

    def programmausführen(self, programmschritte: list[ProgrammschrittDC]):
        try:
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

        except KeyboardInterrupt:
            print("Beende das Programm...")
        finally:
            self.bus.disconnect(wait_for_servos=True, disable_torque=False)
            # Trenne die Verbindung, aber lasse das Drehmoment (Haltemoment) aktiv