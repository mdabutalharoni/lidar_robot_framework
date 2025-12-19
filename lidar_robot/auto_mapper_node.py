#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import numpy as np
import sys

sys.stdout.reconfigure(line_buffering=True)

class AutoMapper(Node):
    def __init__(self):
        super().__init__('auto_mapper')
        self.sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.safe_distance = 0.5       # meters
        self.linear_speed = 0.1       # m/s
        self.turn_speed = 0.3          # rad/s

        self.scan_received = False
        self.get_logger().info("AutoMapper running: scanning, avoiding obstacles & mapping")

    def scan_callback(self, msg):
        ranges = np.array(msg.ranges)
        ranges = np.where(np.isinf(ranges), np.nan, ranges)

        # define regions
        front = np.nanmin(np.concatenate((ranges[0:15], ranges[-15:])))
        left  = np.nanmin(ranges[60:120])
        right = np.nanmin(ranges[-120:-60])

        cmd = Twist()

        # Avoid obstacles
        if front < self.safe_distance:
            cmd.linear.x = 0.0
            cmd.angular.z = self.turn_speed
        elif left < self.safe_distance:
            cmd.linear.x = 0.0
            cmd.angular.z = -self.turn_speed
        elif right < self.safe_distance:
            cmd.linear.x = 0.0
            cmd.angular.z = self.turn_speed
        else:
            cmd.linear.x = self.linear_speed
            cmd.angular.z = 0.0

        self.pub.publish(cmd)
        self.scan_received = True

def main(args=None):
    rclpy.init(args=args)
    node = AutoMapper()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
