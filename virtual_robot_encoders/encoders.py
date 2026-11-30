"""Convierte ticks crudos a la resolución didáctica configurada."""
from __future__ import annotations

import math

from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
import rclpy
from sensor_msgs.msg import JointState
from std_msgs.msg import Int64MultiArray
from virtual_robot_interfaces.msg import EncoderRaw


def convert_ticks(raw: tuple[int, int], source_resolution: int,
                  output_resolution: int, directions: tuple[int, int]) -> tuple[int, int]:
    return tuple(round(value * output_resolution / source_resolution) * direction
                 for value, direction in zip(raw, directions))


class Encoders(Node):
    def __init__(self):
        super().__init__("virtual_robot_encoders")
        for name, value in (("source_ticks_per_rev", 4096), ("output_ticks_per_rev", 4096),
                            ("left_direction", 1), ("right_direction", 1),
                            ("left_joint_name", "left_wheel_joint"),
                            ("right_joint_name", "right_wheel_joint")):
            self.declare_parameter(name, value)
        source = int(self.param("source_ticks_per_rev"))
        output = int(self.param("output_ticks_per_rev"))
        if source <= 0 or output <= 0 or any(self.param(name) not in (-1, 1)
                                             for name in ("left_direction", "right_direction")):
            raise ValueError("Resoluciones positivas y direcciones +1/-1 requeridas")
        self.previous_ticks = None
        self.previous_time = None
        self.tick_pub = self.create_publisher(Int64MultiArray, "/encoders", 10)
        self.joint_pub = self.create_publisher(JointState, "/joint_states", 10)
        self.create_subscription(EncoderRaw, "/hw/encoder_raw", self.on_raw, 10)

    def param(self, name):
        return self.get_parameter(name).value

    def on_raw(self, message: EncoderRaw):
        resolution = int(self.param("output_ticks_per_rev"))
        ticks = convert_ticks(tuple(message.ticks), int(self.param("source_ticks_per_rev")),
                              resolution, (int(self.param("left_direction")),
                                           int(self.param("right_direction"))))
        seconds = message.header.stamp.sec + message.header.stamp.nanosec / 1e9
        if self.previous_time is None or seconds <= self.previous_time:
            velocities = [0.0, 0.0]
        else:
            dt = seconds - self.previous_time
            velocities = [(ticks[i] - self.previous_ticks[i]) * 2 * math.pi / (resolution * dt)
                          for i in (0, 1)]
            if max(abs(value) for value in velocities) > 30.0:
                velocities = [0.0, 0.0]
                self.get_logger().warning("Discontinuidad de encoder; nueva referencia")
        self.previous_ticks, self.previous_time = ticks, seconds
        self.tick_pub.publish(Int64MultiArray(data=list(ticks)))
        joint = JointState()
        joint.header = message.header
        joint.name = [self.param("left_joint_name"), self.param("right_joint_name")]
        joint.position = [value * 2 * math.pi / resolution for value in ticks]
        joint.velocity = velocities
        self.joint_pub.publish(joint)


def main():
    rclpy.init()
    node = Encoders()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
