#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import numpy as np
import sys

sys.stdout.reconfigure(line_buffering=True)

class LidarTracker(Node):
    def __init__(self):
        super().__init__('lidar_tracker')

        # --- Subscriptions & Publications ---
        self.sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # --- Parameters ---
        self.range_limit = 1.0       # meters, only track objects within this distance
        self.kp = 0.01               # proportional gain for angular velocity
        self.max_rot_speed = 1.0     # rad/s cap
        self.center_tolerance = 2.0  # degrees tolerance (consider aligned)

        # remember previous target
        self.last_time = self.get_clock().now()

        self.get_logger().info("LIDAR tracker active: tracking objects between ±120° (front 180°)")

    def scan_callback(self, msg):
        # --- Convert LIDAR data to arrays ---
        ranges = np.array(msg.ranges)
        ranges = np.where(np.isinf(ranges), np.nan, ranges)
        angles = np.degrees(np.linspace(msg.angle_min, msg.angle_max, len(ranges)))

        # Shift so that 180° = front, range = -180°..+180°
        shifted = (angles + 180)
        shifted = np.where(shifted > 180, shifted - 360, shifted)

        # --- Select only ±120° field ---
        mask_sector = (shifted >= -45) & (shifted <= 45)
        sector_ranges = ranges[mask_sector]
        sector_angles = shifted[mask_sector]

        # --- Keep only objects within range_limit ---
        valid_mask = (sector_ranges < self.range_limit)
        if not np.any(valid_mask):
            self.publish_rotation(0.0)
            return

        valid_ranges = sector_ranges[valid_mask]
        valid_angles = sector_angles[valid_mask]

        # --- Pick the closest object ---
        idx = np.nanargmin(valid_ranges)
        obj_angle = valid_angles[idx]
        obj_dist = valid_ranges[idx]

        # --- Compute rotation ---
        angle_error = obj_angle  # want 0° at front
        angular_z = -self.kp * angle_error
        angular_z = float(np.clip(angular_z, -self.max_rot_speed, self.max_rot_speed))

        # stop when nearly centered
        if abs(angle_error) < self.center_tolerance:
            angular_z = 0.0

        # --- Publish to /cmd_vel ---
        cmd = Twist()
        cmd.angular.z = angular_z
        self.pub.publish(cmd)

        print(f"Closest {obj_dist:4.2f} m @ {obj_angle:6.1f}° → ω={angular_z:+.2f} rad/s", flush=True)

    def publish_rotation(self, angular_z):
        cmd = Twist()
        cmd.angular.z = angular_z
        self.pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = LidarTracker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
