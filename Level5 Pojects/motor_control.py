import curses
from gpiozero import Motor, PWMOutputDevice

class VehicleMotor:
    def __init__(self, forward_gpio, backward_gpio, pwm_gpio):
        self.motor = Motor(forward=forward_gpio, backward=backward_gpio, pwm=True)
        self.pwm = PWMOutputDevice(pin=pwm_gpio)
        self.pwm_value = 0

    def forward(self):
        self.motor.forward()
        self.pwm_value = 0.5

    def backward(self):
        self.motor.backward()
        self.pwm_value = 0.5

    def increase_speed(self):
        if self.pwm_value < 1.0:
            self.pwm_value += 0.1
        else:
            print("Maximum speed reached")

    def decrease_speed(self):
        if self.pwm_value > 0.0:
            self.pwm_value -= 0.1
        else:
            print("Minimum speed reached")
        
    def stop(self):
        self.motor.stop()
        self.pwm_value = 0

    def map_key_to_command(self, key):
        mapa = {
            curses.KEY_UP: self.increase_speed,
            curses.KEY_DOWN: self.decrease_speed,
            curses.KEY_RIGHT: self.backward,
            curses.KEY_LEFT: self.forward,
            curses.KEY_ENTER: self.stop,
        }
        return mapa[key]
    
    def control(self, key):
        return self.map_key_to_command(key)
    

rpi_left_motor = VehicleMotor(forward_gpio=5, backward_gpio=6, pwm_gpio=13)

def main(window):
    next_key = None
    while True:
        curses.halfdelay(1)
        if next_key is None:
            key = window.getch()
            print(key)
        else:
            key = next_key
            next_key = None
        if key != -1:
            # KEY Pressed
            curses.halfdelay(1)
            action = rpi_left_motor.control(key)
            if action:
                action()
            next_key = key
            while next_key == key:
                next_key = window.getch()
            # KEY Releases
            # rpi_left_motor.stop()

curses.wrapper(main)