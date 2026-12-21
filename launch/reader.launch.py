"""Read codes from a USB webcam.

    ros2 launch medisort reader.launch.py
    ros2 launch medisort reader.launch.py device:=/dev/video2 today:=2026-12-29

List cameras with: v4l2-ctl --list-devices
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("device", default_value="/dev/video0"),
        DeclareLaunchArgument("today", default_value=""),
        Node(
            package="v4l2_camera",
            executable="v4l2_camera_node",
            namespace="wrist_cam",
            parameters=[{"video_device": LaunchConfiguration("device"), "image_size": [1280, 720]}],
            remappings=[("image_raw", "image")],
        ),
        Node(
            package="medisort",
            executable="code_reader",
            namespace="wrist_cam",
            parameters=[{"today": LaunchConfiguration("today")}],
        ),
    ])
