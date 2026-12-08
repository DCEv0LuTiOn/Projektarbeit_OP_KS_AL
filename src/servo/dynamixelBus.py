import sys
from dynamixel_sdk import PortHandler, PacketHandler
from servo.ax12_servo import AX12AServo


class DynamixelBus:
    """
    Verwaltet die serielle Hardware-Schnittstelle (COM-Port) und alle daran 
    angeschlossenen Dynamixel-Servos.
    """

    def __init__(
        self,
        device_name: str = '/dev/ttyUSB0',
        baudrate: int = AX12AServo._DEFAULT_BAUDRATE,
        protocol_version: float = AX12AServo._DEFAULT_PROTOCOL_VERSION,
        servo_ids: range | list[int] = range(1, 19),
    ):
        """
        Initialisiert die Bus-Schnittstelle und registriert die Servos.

        Args:
            device_name (str): Name der Schnittstelle ('COM12', '/dev/ttyUSB0').
            baudrate (int): Baudrate in bps.
            protocol_version (float): Protokollversion.
            servo_ids (range | list[int]): Zu registrierende Servo-IDs (Standard: 1 bis 18).
        """
        self._device_name = device_name
        self._baudrate = baudrate
        self._protocol_version = protocol_version
        self._servo_ids = servo_ids
        
        self._port_handler = PortHandler(device_name)
        self._packet_handler = PacketHandler(protocol_version)
        self._servos: dict[int, AX12AServo] = {}
        self.is_connected: bool = False

        # Verbindet den Bus und richtet die Servos direkt beim Erstellen ein
        self.init_servos(self._servo_ids)

    def connect(self) -> bool:
        """Öffnet den seriellen Port und stellt die Baudrate ein."""
        if not self._port_handler.openPort():
            print(f"Fehler: Konnte Port {self._device_name} nicht öffnen!")
            self.is_connected = False
            return False
        if not self._port_handler.setBaudRate(self._baudrate):
            print(f"Fehler: Konnte Baudrate {self._baudrate} nicht setzen!")
            self._port_handler.closePort()
            self.is_connected = False
            return False
        self.is_connected = True
        print(f"Bus-Verbindung hergestellt an {self._device_name} ({self._baudrate} bps).")
        return True

    def init_servos(self, servo_ids: range | list[int] = range(1, 19)) -> bool:
        """Verbindet den Bus und registriert alle angegebenen Servos mit aktivem Torque."""
        if not self.connect():
            return False

        self._servos.clear()
        # Füge Servos für alle angegebenen IDs hinzu (range(1, 19) = IDs 1 bis 18)
        for servo_id in servo_ids:
            servo: AX12AServo = self.add_servo(dxl_id=servo_id)
            servo.enable_torque()  # Aktiviere das Drehmoment für das Servo

        return True

    def add_servo(self, dxl_id: int) -> AX12AServo:
        """Erstellt ein AX12AServo-Objekt auf diesem Bus und registriert es."""
        servo = AX12AServo(dxl_id, self._port_handler, self._packet_handler)
        self._servos[dxl_id] = servo
        return servo

    def get_servo(self, dxl_id: int) -> AX12AServo | None:
        """Gibt ein bereits registriertes Servo-Objekt anhand seiner ID zurück."""
        return self._servos.get(dxl_id)

    def wait_until_all_stopped(self, timeout: float = 10.0):
        """Wartet, bis alle registrierten Servos am Bus ihre Bewegung beendet haben."""
        for servo in self._servos.values():
            servo.wait_until_stopped(timeout=timeout)

    def disconnect(self, wait_for_servos: bool = True, disable_torque: bool = True):
        """Trennt die Bus-Verbindung sauber und schaltet optional das Drehmoment ab."""
        if wait_for_servos and self.is_connected:
            print("Warte auf Abschluss aller Servo-Bewegungen...")
            self.wait_until_all_stopped()

        if self.is_connected and disable_torque:
            for servo in self._servos.values():
                servo.disable_torque()
            
        self._port_handler.closePort()
        self.is_connected = False
        print("Bus-Verbindung getrennt.")


# ==============================================================================
# DIREKTER TEST DER BUS-KLASSE (`python dynamixel_bus.py`)
# ==============================================================================
if __name__ == '__main__':
    _DEVICENAME = '/dev/ttyUSB0'   # 'COM12' (Windows) oder '/dev/ttyUSB0' (Linux/Pi)

    # Beim Erstellen werden Verbindung aufgebaut und IDs 1 bis 18 registriert
    bus = DynamixelBus(device_name=_DEVICENAME, servo_ids=range(1, 19))
    
    if not bus.is_connected:
        sys.exit(1)

    try:
        servo_9 = bus.get_servo(9)
        servo_10 = bus.get_servo(10)

        # Möglichkeit 1: Servo auf Position fahren
        # servo_9.move(position=512, speed=100)   # Mitte
        # servo_10.move(position=512, speed=100)  # Mitte

        # Möglichkeit 2: Servo auf Position fahren (Bus-Objekt)
        if servo_9 and servo_10:
            servo_9.move(position=1000, speed=200)
            servo_10.move(position=100, speed=200)

            # Telemetrie abfragen
            print(f"Aktuelle Spannung : {servo_9.get_voltage()} V")
            print(f"Aktuelle Temp     : {servo_9.get_temperature()} °C")

            print(f"Aktuelle Spannung : {servo_10.get_voltage()} V")
            print(f"Aktuelle Temp     : {servo_10.get_temperature()} °C")

    except KeyboardInterrupt:
        print("\nAbbruch durch Benutzer.")

    finally:
        # Schließt den Port und schaltet Torque erst ab, wenn die Bewegung fertig ist
        bus.disconnect(wait_for_servos=True)