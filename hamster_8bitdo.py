import time
import keyboard
from roboid import *

# 8BitDo Micro (80EL) K 모드 커스텀 키 매핑
KEY_FORWARD = "c"      # 위쪽 (Up)
KEY_BACKWARD = "d"     # 아래쪽 (Down)
KEY_TURN_LEFT = "e"    # 왼쪽 (Left)
KEY_TURN_RIGHT = "f"   # 오른쪽 (Right)
KEY_HORN = "g"         # A 버튼
KEY_BLINK_LEFT = "k"   # L 버튼
KEY_BLINK_RIGHT = "m"  # R 버튼
KEY_QUIT = "esc"       # 필요 시 Home 버튼('s')으로 변경 가능

MOVE_SPEED = 60        # 기존 30 -> 60으로 상향 (최대 100 범위 내에서 조절)
TURN_SPEED = 35
HORN_FREQ = 880
HORN_DURATION = 0.15
BLINK_INTERVAL = 0.25


def main():
    hamster = Hamster()
    wait(100)

    last_horn_time = 0.0
    last_blink_time = 0.0
    blink_state = False

    print("8BitDo Micro 햄스터 조종 시작 (종료: ESC)")
    print(
        f"이동: {KEY_FORWARD}/{KEY_BACKWARD} (속도 {MOVE_SPEED}), "
        f"회전: {KEY_TURN_LEFT}/{KEY_TURN_RIGHT} (속도 {TURN_SPEED}), "
        f"경적: {KEY_HORN}, 깜빡이: {KEY_BLINK_LEFT}/{KEY_BLINK_RIGHT}"
    )

    try:
        while True:
            if keyboard.is_pressed(KEY_QUIT):
                break

            now = time.monotonic()

            # 1. 이동 및 제자리 회전 제어
            fwd = keyboard.is_pressed(KEY_FORWARD)
            bwd = keyboard.is_pressed(KEY_BACKWARD)
            left_turn = keyboard.is_pressed(KEY_TURN_LEFT)
            right_turn = keyboard.is_pressed(KEY_TURN_RIGHT)

            if left_turn and not right_turn:
                # 왼쪽 전환: 왼쪽 바퀴 뒤로(-), 오른쪽 바퀴 앞으로(+)
                hamster.wheels(-TURN_SPEED, TURN_SPEED)
            elif right_turn and not left_turn:
                # 오른쪽 전환: 왼쪽 바퀴 앞으로(+), 오른쪽 바퀴 뒤로(-)
                hamster.wheels(TURN_SPEED, -TURN_SPEED)
            elif fwd and not bwd:
                hamster.wheels(MOVE_SPEED, MOVE_SPEED)
            elif bwd and not fwd:
                hamster.wheels(-MOVE_SPEED, -MOVE_SPEED)
            else:
                hamster.stop()

            # 2. A 버튼('g') 경적
            if keyboard.is_pressed(KEY_HORN):
                if now - last_horn_time >= HORN_DURATION:
                    hamster.note(HORN_FREQ, 0.1)
                    last_horn_time = now

            # 3. L('k') / R('m') 깜빡이 LED 제어
            blink_left = keyboard.is_pressed(KEY_BLINK_LEFT)
            blink_right = keyboard.is_pressed(KEY_BLINK_RIGHT)

            if blink_left or blink_right:
                if now - last_blink_time >= BLINK_INTERVAL:
                    blink_state = not blink_state
                    last_blink_time = now

                led_val = Hamster.LED_YELLOW if blink_state else Hamster.LED_OFF
                if blink_left:
                    hamster.leds(led_val, Hamster.LED_OFF)
                if blink_right:
                    hamster.leds(Hamster.LED_OFF, led_val)
            else:
                blink_state = False
                hamster.leds(Hamster.LED_OFF, Hamster.LED_OFF)

            time.sleep(0.02)

    finally:
        hamster.stop()
        hamster.leds(Hamster.LED_OFF, Hamster.LED_OFF)
        hamster.dispose()


if __name__ == "__main__":
    main()