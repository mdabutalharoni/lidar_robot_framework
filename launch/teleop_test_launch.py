from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Motor control node (direct GPIO)
        Node(
            package='lidar_robot',
            executable='motor_pi',
            name='motor_pi',
            output='screen'),

        # Keyboard teleoperation node
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_twist_keyboard',
            output='screen',
            prefix='xterm -e',  # optional: open in new terminal
            remappings=[('/cmd_vel', '/cmd_vel')],
        ),
    ])
