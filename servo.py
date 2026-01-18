class Servo:
    def __init__(self, pwm_channel, min_us=600, max_us=2400, angle_range=180):
        self.channel = pwm_channel
        self.min_us = min_us
        self.max_us = max_us
        self.angle_range = angle_range
        self.frequency = 50
        self._angle = 0

    def set_pwm(self, us):
        duty = int(us * 65535 * self.frequency / 1000000)
        self.channel.duty_u16(duty)

    @property
    def angle(self):
        return self._angle

    @angle.setter
    def angle(self, angle):
        angle = max(0, min(angle, self.angle_range))  # Clamp between 0 and angle_range
        self._angle = angle
        us = self.min_us + (self.max_us - self.min_us) * angle / self.angle_range
        self.set_pwm(us)
