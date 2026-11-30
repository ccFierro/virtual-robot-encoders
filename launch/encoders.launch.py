from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    config = Path(get_package_share_directory("virtual_robot_encoders")) / "config/encoders.yaml"
    return LaunchDescription([Node(package="virtual_robot_encoders", executable="encoders",
                                   name="virtual_robot_encoders", parameters=[str(config),
                                   {"use_sim_time": True}])])
