from gpiozero import Motor, PWMOutputDevice
from time import sleep
# Define two motors
motor1 = Motor(forward=5, backward=6)
motor2 = Motor(forward=27, backward=22)

# # Speed control for both motors
# motor1Speed = PWMOutputDevice(18)
# motor1Speed.value = 1

# motor2Speed = PWMOutputDevice(19)
# motor2Speed.value = 1

while True:
    print("Forward")
    motor1.forward()
    motor2.forward()
    sleep(2)

    print("Backward")
    motor1.backward()
    motor2.backward()
    sleep(2)

    print("Stop")
    motor1.stop()
    motor2.stop()
    sleep(2)


