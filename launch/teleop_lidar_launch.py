#!/usr/bin/env python3
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1️⃣ LiDAR
        Node(
            package='rplidar_ros',
            executable='rplidar_node',
            name='rplidar_node',
            parameters=[{
                'serial_port': '/dev/ttyUSB0',
                'serial_baudrate': 256000,
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True
            }],
            output='screen'
        ),

        # 2️⃣ Motor driver
        Node(
            package='lidar_robot',
            executable='motor_pi',
            name='motor_pi',
            output='screen'
        ),

        # 3️⃣ TF broadcaster (moves robot)
        Node(
            package='lidar_robot',
            executable='dummy_tf',
            name='dummy_tf',
            output='screen'
        ),

        # 4️⃣ Static TF: base_link → laser
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'laser'],
        ),

        # 5️⃣ LiDAR reader (prints range)
        Node(
            package='lidar_robot',
            executable='lidar_reader',
            name='lidar_reader',
            output='screen'
        ),

        # 6️⃣ Teleop keyboard
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_twist_keyboard',
            output='screen',
            remappings=[('/cmd_vel', '/cmd_vel')]
        ),
    ])
