#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class MotorDriver(Node):
    def __init__(self):
        super().__init__('motor_driver')
        self.sub = self.create_subscription(Twist, '/cmd_vel', self.cmd_callback, 10)
        self.wheel_base = 0.25   # meters between wheels

    def cmd_callback(self, msg):
        v = msg.linear.x
        w = msg.angular.z
        v_l = v - (self.wheel_base / 2.0) * w
        v_r = v + (self.wheel_base / 2.0) * w
        # replace prints with actual motor commands
        # self.get_logger().info(f"Left: {v_l:.2f} m/s | Right: {v_r:.2f} m/s")

def main(args=None):
    rclpy.init(args=args)
    node = MotorDriver()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
