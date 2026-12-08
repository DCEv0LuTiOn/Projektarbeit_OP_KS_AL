from servo.dynamixelBus import DynamixelBus
from dcs import ProgrammschrittDC

class ProgrammStart:

    bus: DynamixelBus
    def __init__(self):
        self.bus = DynamixelBus()
            
        if not self.bus.init_servos():
            return
        


    def programmausführen(self, programmschritte: list[ProgrammschrittDC]):
        
        try:

            for schritt in programmschritte:

                    self.bus.get_servo(schritt.servo_id).move(position=schritt.zielposition, speed=schritt.geschwindigkeit) 

        except KeyboardInterrupt:
            print("Beende das Programm...")
        finally:
            self.bus.disconnect(wait_for_servos=True, disable_torque=False)
            # Trenne die Verbindung, aber lasse das Drehmoment (Haltemoment) aktiv

