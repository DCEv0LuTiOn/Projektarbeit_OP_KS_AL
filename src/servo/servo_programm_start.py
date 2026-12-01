from servo.dynamixelBus import DynamixelBus
from src.dcs import ProgrammschrittDC

class ProgrammStart:

    def __init__(self):
        bus = DynamixelBus()
            
        if not bus.init_servos():
            return
        


    def programmausführen(self, programmschritte: list[ProgrammschrittDC]):
        
        try:

            for schritt in programmschritte:

                    self.bus.get_servo(schritt.servo_id).move(position=schritt.zielposition, speed=schritt.geschwindigkeit) 

        except KeyboardInterrupt:
            print("Beende das Programm...")
        finally:
            self.bus.disconnect(wait_for_servos=True)
            # Trenne die Verbindung und schalte das Drehmoment ab

