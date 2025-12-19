#!/usr/bin/env python3
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    port = LaunchConfiguration('serial_port', default='/dev/ttyUSB0')
    baud = LaunchConfiguration('serial_baudrate', default='256000')

    rviz_cfg = os.path.join(
        get_package_share_directory('rplidar_ros'),
        'rviz',
        'rplidar_ros.rviz')

    return LaunchDescription([
        # Serial port + baudrate parameters for RPLIDAR
        DeclareLaunchArgument('serial_port', default_value=port),
        DeclareLaunchArgument('serial_baudrate', default_value=baud),

        # 1️⃣ RPLIDAR node (sensor)
        Node(
            package='rplidar_ros',
            executable='rplidar_node',
            name='rplidar_node',
            parameters=[{
                'serial_port': port,
                'serial_baudrate': baud,
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True,
            }],
            output='screen'),

        # 2️⃣ Logic node (decides which way to rotate)
        # Node(
        #     package='lidar_robot',
        #     executable='logic_node',
        #     name='logic_node',
        #     output='screen'),
        
        Node(
            package='lidar_robot',
            executable='tracker_node',
            name='tracker_node',
            output='screen'),


        # 3️⃣ Motor serial node (sends commands to Arduino)
        Node(
            package='lidar_robot',
            executable='motor_serial',
            name='motor_serial',
            output='screen'),

        # 4️⃣ RViz2 visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_cfg],
            output='screen'),
    ])
