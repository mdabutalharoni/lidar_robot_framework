#!/usr/bin/env python3
import rclpy, serial
from rclpy.node import Node
from geometry_msgs.msg import Twist

class MotorSerial(Node):
    def __init__(self):
        super().__init__('motor_serial')

        # --- adjust this port to your Arduino ---
        self.port = serial.Serial('/dev/ttyUSB1', 115200, timeout=0.1)

        # robot geometry
        self.wheel_base = 0.25   # distance between wheels (m)
        self.max_speed = 0.5     # m/s  → full-scale motor command = 100

        # subscribe to velocity commands
        self.sub = self.create_subscription(Twist, '/cmd_vel', self.cb_cmd_vel, 10)
        self.get_logger().info("motor_serial node started. Listening to /cmd_vel")

    def cb_cmd_vel(self, msg):
        # convert from linear/angular velocity to left/right wheel speeds (m/s)
        v = msg.linear.x
        w = msg.angular.z
        v_l = v - (self.wheel_base / 2.0) * w
        v_r = v + (self.wheel_base / 2.0) * w

        # scale to -100…100 for Arduino
        left_val  = int(max(-self.max_speed, min(self.max_speed, v_l)) / self.max_speed * 100)
        right_val = int(max(-self.max_speed, min(self.max_speed, v_r)) / self.max_speed * 100)

        # send over serial
        cmd = f"{left_val} {right_val}\n"
        self.port.write(cmd.encode())

        # optional debug print
        self.get_logger().info(f"Sent → L:{left_val}  R:{right_val}")

def main(args=None):
    rclpy.init(args=args)
    node = MotorSerial()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__':
    main()
