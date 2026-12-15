import time
from dynamixel_sdk import PortHandler, PacketHandler

DEVICENAME = "/dev/ttyUSB0"
BAUDRATE = 1000000
PROTOCOL_VERSION = 1.0
SERVO_ID = 12          # Hier die betroffene Servo-ID eintragen
ADDR_TORQUE_ENABLE = 24
ADDR_PRESENT_POS = 36

port = PortHandler(DEVICENAME)
packet = PacketHandler(PROTOCOL_VERSION)

port.openPort()
port.setBaudRate(BAUDRATE)

# Drehmoment ausschalten, damit der Servo frei beweglich ist
packet.write1ByteTxRx(port, SERVO_ID, ADDR_TORQUE_ENABLE, 0)

try:
    while True:
        pos, comm_result, error = packet.read2ByteTxRx(port, SERVO_ID, ADDR_PRESENT_POS)
        if comm_result == 0:
            print(f"Servo {SERVO_ID} aktuelle Position: {pos}")
        time.sleep(0.2)
except KeyboardInterrupt:
    port.closePort()