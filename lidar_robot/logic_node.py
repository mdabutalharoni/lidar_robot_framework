#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import numpy as np
import sys

# Flush print outputs immediately
sys.stdout.reconfigure(line_buffering=True)


class LidarRotate(Node):
    def __init__(self):
        super().__init__('lidar_rotate')

        # Subscribe to LIDAR data
        self.sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        # Publisher for velocity commands
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Parameters
        self.print_period = 0.3  # seconds
        self.last_print_time = self.get_clock().now()

        # Rotation sensitivity
        self.angle_tolerance = 5.0  # degrees considered "centered"
        self.rotation_speed = 0.3   # rad/s rotation rate

    def scan_callback(self, msg):
        # Convert distance array
        ranges = np.array(msg.ranges)
        ranges = np.where(np.isinf(ranges), np.nan, ranges)

        # Convert angles to degrees
        angles = np.degrees(np.linspace(msg.angle_min, msg.angle_max, len(ranges)))

        # Shift so front = 0° (lidar's 180° = front)
        shifted_angles = (angles + 180)
        shifted_angles = np.where(shifted_angles > 180, shifted_angles - 360, shifted_angles)

        # Take only the ±90° front semicircle
        mask = (shifted_angles >= -90) & (shifted_angles <= 90)
        front_ranges = ranges[mask]
        front_angles = shifted_angles[mask]

        if np.all(np.isnan(front_ranges)):
            return

        # Find nearest object
        min_index = np.nanargmin(front_ranges)
        min_dist = front_ranges[min_index]
        min_angle = front_angles[min_index]  # degrees, +left, -right

        # Compute rotation command
        cmd = Twist()
        # rotate left if obstacle on left, right if on right
        if abs(min_angle) > self.angle_tolerance:
            cmd.angular.z = self.rotation_speed * np.sign(min_angle)
        else:
            cmd.angular.z = 0.0  # centered on object

        # No forward movement
        cmd.linear.x = 0.0
        self.pub.publish(cmd)

        # Print info every few frames
        now = self.get_clock().now()
        if (now - self.last_print_time).nanoseconds * 1e-9 > self.print_period:
            print(f"Closest: {min_dist:5.2f} m at {min_angle:6.1f}°  |  ang.z={cmd.angular.z:+.2f}", flush=True)
            self.last_print_time = now


def main(args=None):
    rclpy.init(args=args)
    node = LidarRotate()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
