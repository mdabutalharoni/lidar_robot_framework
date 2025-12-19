#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import numpy as np

class LidarReader(Node):
    def __init__(self):
        super().__init__('lidar_reader')
        self.sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.get_logger().info("📡 LidarReader node started — printing front distance...")

    def scan_callback(self, msg):
        # Convert ranges to numpy array (for convenience)
        ranges = np.array(msg.ranges)
        # Replace inf values with NaN
        ranges = np.where(np.isinf(ranges), np.nan, ranges)

        # Extract front (±5 degrees)
        num_points = len(ranges)
        front_range = np.nanmean(np.concatenate((ranges[0:5], ranges[-5:])))
        min_range = np.nanmin(ranges)
        max_range = np.nanmax(ranges)

        self.get_logger().info(f"Front ≈ {front_range:.2f} m | Min = {min_range:.2f} m | Max = {max_range:.2f} m")

def main(args=None):
    rclpy.init(args=args)
    node = LidarReader()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
