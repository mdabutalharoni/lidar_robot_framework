from setuptools import setup

package_name = 'lidar_robot'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', [
            'launch/robot_launch.py',
            'launch/auto_mapping_launch.py',
            'launch/teleop_test_launch.py',
            'launch/teleop_lidar_launch.py',
            'launch/manual_mapping_launch.py',
        ]),
        ('share/' + package_name + '/rviz', ['rviz/auto_mapping_view.rviz']),
    ],

    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='You',
    maintainer_email='you@example.com',
    description='LIDAR-based mobile robot using Arduino motor driver',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            # Main behavior nodes
            'logic_node = lidar_robot.logic_node:main',            # your LIDAR logic / rotation node
            # 'motor_driver = lidar_robot.motor_driver:main',        # optional old driver (if you still keep it)
            'tracker_node = lidar_robot.tracker_node:main',
            'auto_mapper = lidar_robot.auto_mapper_node:main',
            'motor_serial = lidar_robot.motor_driver_serial:main', # serial interface to Arduino
            'motor_pi = lidar_robot.motor_driver_pi:main', 
            'lidar_reader = lidar_robot.lidar_reader:main',
            'dummy_tf = lidar_robot.tf_broadcaster:main',

        ],
    },
)
