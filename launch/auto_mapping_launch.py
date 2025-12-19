#!/usr/bin/env python3
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    rviz_cfg = os.path.join(
        get_package_share_directory('lidar_robot'),
        'rviz',
        'auto_mapping_view.rviz'
    )

    return LaunchDescription([
        # 1️⃣ LiDAR node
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

        # 2️⃣ Auto navigation node (obstacle avoidance)
        Node(
            package='lidar_robot',
            executable='auto_mapper',
            name='auto_mapper',
            output='screen'
        ),

        # 3️⃣ Motor driver (direct Pi GPIO → BTS7960)
        Node(
            package='lidar_robot',
            executable='motor_pi',
            name='motor_pi',
            output='screen'
        ),

        # 4️⃣ Static TFs for minimal TF tree
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom_tf',
            arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='odom_to_base_tf',
            arguments=['0', '0', '0', '0', '0', '0', 'odom', 'base_link'],
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'laser'],
        ),

        # 5️⃣ SLAM Toolbox (mapping mode)
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'map_frame': 'map',
                'odom_frame': 'odom',
                'base_frame': 'base_link',
                'scan_topic': '/scan',
                'mode': 'mapping'
            }],
        ),

        # 6️⃣ RViz visualization (custom layout)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_cfg],
            output='screen'
        ),
    ])
