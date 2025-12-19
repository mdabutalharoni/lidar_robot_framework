#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import RPi.GPIO as GPIO

class MotorPi(Node):
    def __init__(self):
        super().__init__('motor_pi')

        # === BTS7960 pin mapping ===
        self.LF = 13
        self.LB = 12
        self.RF = 19
        self.RB = 18

        # === Setup GPIO ===
        GPIO.setmode(GPIO.BCM)
        for p in [self.LF, self.LB, self.RF, self.RB]:
            GPIO.setup(p, GPIO.OUT)
        self.pwm_LF = GPIO.PWM(self.LF, 1000)
        self.pwm_LB = GPIO.PWM(self.LB, 1000)
        self.pwm_RF = GPIO.PWM(self.RF, 1000)
        self.pwm_RB = GPIO.PWM(self.RB, 1000)
        for pwm in [self.pwm_LF, self.pwm_LB, self.pwm_RF, self.pwm_RB]:
            pwm.start(0)

        # === Robot parameters ===
        self.wheel_base = 0.25
        self.max_speed = 0.5

        # === Dead-man timer setup ===
        self.timeout_s = 1.0                     # stop after 1 s of no commands
        self.last_cmd_time = self.get_clock().now()
        self.timer = self.create_timer(0.1, self.check_timeout)

        # === ROS2 subscriber ===
        self.sub = self.create_subscription(Twist, '/cmd_vel', self.cmd_callback, 10)
        self.get_logger().info("MotorPi driver with dead-man timer active.")

    # === Motor helpers ===
    def set_motor(self, pwm_f, pwm_b, speed):
        speed = max(-1.0, min(1.0, speed))
        duty = abs(speed) * 100
        if speed > 0:
            pwm_f.ChangeDutyCycle(duty)
            pwm_b.ChangeDutyCycle(0)
        elif speed < 0:
            pwm_f.ChangeDutyCycle(0)
            pwm_b.ChangeDutyCycle(duty)
        else:
            pwm_f.ChangeDutyCycle(0)
            pwm_b.ChangeDutyCycle(0)

    def stop_all(self):
        for pwm in [self.pwm_LF, self.pwm_LB, self.pwm_RF, self.pwm_RB]:
            pwm.ChangeDutyCycle(0)

    # === Timeout watcher ===
    def check_timeout(self):
        now = self.get_clock().now()
        dt = (now - self.last_cmd_time).nanoseconds * 1e-9
        if dt > self.timeout_s:
            self.stop_all()
            # Only warn once until next valid command
            if not hasattr(self, "_timeout_warned") or not self._timeout_warned:
                self.get_logger().warn("⚠️ No /cmd_vel received — motors stopped!")
                self._timeout_warned = True

    # === /cmd_vel callback ===
    def cmd_callback(self, msg):
        v = msg.linear.x
        w = msg.angular.z
        v_l = v - (self.wheel_base / 2.0) * w
        v_r = v + (self.wheel_base / 2.0) * w
        v_l = max(-self.max_speed, min(self.max_speed, v_l)) / self.max_speed
        v_r = max(-self.max_speed, min(self.max_speed, v_r)) / self.max_speed

        self.set_motor(self.pwm_LF, self.pwm_LB, v_l)
        self.set_motor(self.pwm_RF, self.pwm_RB, v_r)
        self.last_cmd_time = self.get_clock().now()
        self._timeout_warned = False
        self.get_logger().info(f"L:{v_l:+.2f}  R:{v_r:+.2f}")

    # === Clean shutdown ===
    def destroy_node(self):
        self.stop_all()
        for pwm in [self.pwm_LF, self.pwm_LB, self.pwm_RF, self.pwm_RB]:
            pwm.stop()
        GPIO.cleanup()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = MotorPi()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
