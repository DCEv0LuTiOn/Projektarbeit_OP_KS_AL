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
            for schritt in programmschritte:
                if self.gestoppt:
                    print("Programm wurde gestoppt.")
                    break

                servo = self.bus.get_servo(schritt.servo_id)
                if servo:
                    servo.move(position=schritt.zielposition, speed=schritt.geschwindigkeit)

        except KeyboardInterrupt:
            print("Beende das Programm...")
        finally:
            self.bus.disconnect(wait_for_servos=True, disable_torque=False)
            # Trenne die Verbindung, aber lasse das Drehmoment (Haltemoment) aktiv