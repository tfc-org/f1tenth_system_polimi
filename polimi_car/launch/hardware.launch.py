"""The car's hardware as ROS topics: LiDAR, camera with its IMU, gamepad. The VESC (motor, steering, /odom) joins when the
car is built."""
from __future__ import annotations

import os
from collections.abc import Sequence

from ament_index_python.packages import get_package_share_directory
from launch import Action, LaunchContext, LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_entity import LaunchDescriptionEntity
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter, SetRemap

from polimi_car import camera_config, joy_config


def _driver(name: str) -> PythonLaunchDescriptionSource:
    return PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('orbbec_camera'), 'launch', name))


def _alone(*actions: Action) -> GroupAction:
    """Not forwarded: both drivers' files declare the same argument names, and the second would keep the first one's values."""
    return GroupAction(list(actions), scoped=True, forwarding=False)


def _setup(context: LaunchContext) -> Sequence[LaunchDescriptionEntity]:
    def argument(name: str) -> str:
        return LaunchConfiguration(name).perform(context)

    lidar, camera = _driver('lidar.launch.py'), _driver('gemini_330_series.launch.py')
    camera_file = os.path.expanduser(argument('camera_config'))
    camera_config.check(camera_file, [a.name for a in camera.get_launch_description(context).get_launch_arguments()])
    joy_file = os.path.expanduser(argument('joy_config'))
    joy_config.check(joy_file)
    return [
        # The driver's file has no argument for the frame's or the topic's name.
        _alone(SetParameter('lidar_frame_id', 'laser'), SetRemap('scan/points', '/scan'),
               IncludeLaunchDescription(lidar, launch_arguments=[
                   ('lidar_format', 'LIDAR_SCAN'), ('lidar_rate', argument('lidar_rate')), ('enumerate_net_device', 'false'),
                   ('net_device_ip', argument('lidar_ip')), ('net_device_port', '2228')])),
        _alone(IncludeLaunchDescription(camera, launch_arguments=[('config_file_path', camera_file)])),
        # Crashed, it starts again alone; the two Orbbec drivers' launch files have no such option.
        Node(package='joy', executable='joy_node', name='joy', output='screen', respawn=True, respawn_delay=2.0,
             parameters=[joy_file]),
    ]


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        DeclareLaunchArgument('lidar_ip', description="The SL450's address."),
        DeclareLaunchArgument('lidar_rate', description='Scans per second.'),
        DeclareLaunchArgument('camera_config', description='YAML file with arguments of gemini_330_series.launch.py.'),
        DeclareLaunchArgument('joy_config', description="joy_node's parameters, in a block named joy.", default_value=os.path.join(
            get_package_share_directory('f1tenth_stack'), 'config', 'joy_teleop.yaml')),
        OpaqueFunction(function=_setup),
    ])
