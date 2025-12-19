#!/usr/bin/env python3
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Use your saved RViz config (or default if missing)
    rviz_cfg = os.path.join(
        get_package_share_directory('lidar_robot'),
        'rviz',
        'auto_mapping_view.rviz'
    )

    return LaunchDescription([
        # 1️⃣ LiDAR driver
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

        # 2️⃣ Motor driver (your GPIO driver)
        Node(
            package='lidar_robot',
            executable='motor_pi',
            name='motor_pi',
            output='screen'
        ),

        # 3️⃣ Dummy odometry broadcaster (from teleop /cmd_vel)
        Node(
            package='lidar_robot',
            executable='dummy_tf',
            name='dummy_tf',
            output='screen'
        ),

        # 4️⃣ Static TF (base_link → laser)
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


        # 6️⃣ LiDAR reader (optional for console distance prints)
        Node(
            package='lidar_robot',
            executable='lidar_reader',
            name='lidar_reader',
            output='screen'
        ),

        # 7️⃣ Teleop keyboard for manual control
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_twist_keyboard',
            output='screen',
            remappings=[('/cmd_vel', '/cmd_vel')]
        ),

        # 8️⃣ RViz for visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_cfg],
            output='screen'
        ),
    ])
