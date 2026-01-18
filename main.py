from machine import I2C, Pin, UART
from pca9685 import PCA9685
from servo import Servo
import time


class PWMChannel:
    def __init__(self, pca, index):
        self.pca = pca
        self.index = index

    def duty_u16(self, value):
        duty_12bit = (value * 4095) // 65535
        self.pca.duty(self.index, duty_12bit)


class PCA9685Wrapper:
    def __init__(self, pca):
        self._pca = pca
        self.channels = [PWMChannel(pca, i) for i in range(16)]

    def freq(self, freq=None):
        return self._pca.freq(freq)

    def reset(self):
        return self._pca.reset()


class ServoController:
    def __init__(self):
        #initialize I2C and PCA9685
        self.i2c = I2C(0, scl=Pin(5), sda=Pin(4))
        self.pca_raw = PCA9685(self.i2c, address=0x40)
        self.pca_raw.freq(50)
        self.pca = PCA9685Wrapper(self.pca_raw)

        #initialize servos
        self.tilt = Servo(self.pca.channels[0])
        self.pan = Servo(self.pca.channels[1])
        self.tilt.angle = 0
        self.pan.angle = 0
        
        self.servos = {
            "pan": self.pan,
            "tilt": self.tilt,
        }

        #initialize UART
        self.uart = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1))
        print("📶 HM-10 Bluetooth Test Ready")
        print("Waiting for data...")

    def move_servo_relative(self, servo_name, delta):
        servo = self.servos.get(servo_name)
        
        if not servo:
            print(f"Unknown servo: {servo_name}")
            return

        new_angle = servo.angle + delta
        new_angle = max(0, min(new_angle, servo.angle_range))
        servo.angle = new_angle
        print(f"{servo_name} moved to {new_angle}°")

    def run_command(self, command_str):
        parts = command_str.strip().upper().split()
        if len(parts) != 1:
            print("Invalid command format. Use 1 or 0")
            return

        command = parts[0]
        
        
        #if command == "TILTF":
            #self.move_servo_relative("tilt", 4)
        #elif command == "TILTB":
            #self.move_servo_relative("tilt", -4)
        #elif command == "PANF":
            #self.move_servo_relative("pan", 4)
        #elif command == "PANB":
            #self.move_servo_relative("pan", -4)
        if command == "1":
            self.move_servo_relative("tilt", 40)
            self.move_servo_relative("pan", 40)
        elif command == "0":
            self.move_servo_relative("tilt", -40)
            self.move_servo_relative("pan", -40)
        else:
            print(f"Unknown command: {command}")


    def run(self):
        print("starting up! connect to DSD TECH bluetooth device")
        uart = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1))
        while True:
            
            if self.uart.any():
                data = uart.read().decode('utf-8').strip()
                print("Received:", data)
                self.run_command(data)
            time.sleep(0.1)


if __name__ == "__main__":
    controller = ServoController()
    controller.run()





