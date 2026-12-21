"""Test the code reader without a camera: publish a still image of a labelled box.

    ros2 launch medisort reader_test.launch.py
    ros2 launch medisort reader_test.launch.py image:=/path/to/photo.png

Watch from the laptop: ros2 topic echo /wrist_cam/bin, and rqt_image_view on
/wrist_cam/image_annotated/compressed.
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    default_image = str(Path(get_package_share_directory("medisort")) / "test_images" / "box06_recalled.png")
    return LaunchDescription([
        DeclareLaunchArgument("image", default_value=default_image),
        DeclareLaunchArgument("today", default_value="2026-12-29"),
        Node(
            package="image_publisher",
            executable="image_publisher_node",
            namespace="wrist_cam",
            parameters=[{"filename": LaunchConfiguration("image"), "publish_rate": 2.0}],
            remappings=[("image_raw", "image")],
        ),
        Node(
            package="medisort",
            executable="code_reader",
            namespace="wrist_cam",
            # value_type=str: otherwise "2026-12-29" is read as a YAML date and rejected
            parameters=[{"today": ParameterValue(LaunchConfiguration("today"), value_type=str)}],
        ),
    ])
