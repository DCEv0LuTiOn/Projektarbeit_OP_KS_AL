import pytest

from servo.ax12_servo import AX12AServo


class FakePacketHandler:
    def __init__(self, write_result=(0, 0)):
        self.write_result = write_result
        self.writes = []

    def write2ByteTxRx(self, port_handler, servo_id, address, value):
        self.writes.append((servo_id, address, value))
        return self.write_result


@pytest.fixture
def servo_and_packet():
    packet = FakePacketHandler()
    servo = AX12AServo(dxl_id=1, port_handler=object(), packet_handler=packet)
    return servo, packet


def test_move_sends_speed_and_position(servo_and_packet):
    servo, packet = servo_and_packet

    assert servo.move(position=500, speed=200) is True
    assert packet.writes == [
        (1, AX12AServo._ADDR_MOVING_SPEED, 200),
        (1, AX12AServo._ADDR_GOAL_POSITION, 500),
    ]


@pytest.mark.parametrize(
    ("position", "expected_position"),
    [(-1, 0), (0, 0), (1023, 1023), (1024, 1023)],
)
def test_move_limits_position_to_servo_range(
    position, expected_position, servo_and_packet
):
    servo, packet = servo_and_packet

    assert servo.move(position=position) is True
    assert packet.writes[-1] == (
        1,
        AX12AServo._ADDR_GOAL_POSITION,
        expected_position,
    )


def test_move_returns_false_when_servo_communication_fails():
    packet = FakePacketHandler(write_result=(-1, 0))
    servo = AX12AServo(dxl_id=1, port_handler=object(), packet_handler=packet)

    assert servo.move(position=500) is False


def test_text_position_is_rejected_before_sending_a_command(servo_and_packet):
    servo, packet = servo_and_packet

    with pytest.raises(TypeError):
        servo.move(position="links")

    assert packet.writes == []
