"""ROS 2 node: read GS1 DataMatrix codes in camera images and publish each box's bin.

Subscribes
    image (sensor_msgs/Image)          camera frames
Publishes
    bin (std_msgs/String)              "A", "B" or "C" for each code read
    image_annotated (sensor_msgs/Image) the frame with each code outlined and labelled
Parameters
    recall_list (string)  path to recall_list.yaml
    today (string)        YYYY-MM-DD to sort as of; empty = the system date
"""

from datetime import date
from pathlib import Path

import cv2
import rclpy
from ament_index_python.packages import get_package_share_directory
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

from medisort.reader import read_gs1_codes
from medisort.sort_rule import Bin, classify, load_recall_list

COLOURS = {Bin.EXPIRED: (0, 0, 255), Bin.RECALLED: (0, 165, 255), Bin.VALID: (0, 200, 0)}


class CodeReader(Node):
    def __init__(self):
        super().__init__("code_reader")
        default_recalls = Path(get_package_share_directory("medisort")) / "config" / "recall_list.yaml"
        recall_path = self.declare_parameter("recall_list", str(default_recalls)).value
        today = self.declare_parameter("today", "").value
        self.recalled = load_recall_list(Path(recall_path))
        self.today = date.fromisoformat(today) if today else date.today()
        self.get_logger().info(f"sorting as of {self.today}, {len(self.recalled)} recalled batches")

        self.bridge = CvBridge()
        self.bin_pub = self.create_publisher(String, "bin", 10)
        self.image_pub = self.create_publisher(Image, "image_annotated", 1)
        self.create_subscription(Image, "image", self.on_image, 1)

    def on_image(self, msg: Image) -> None:
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        for code in read_gs1_codes(frame):
            sort_bin = classify(code.fields, self.today, self.recalled)
            self.bin_pub.publish(String(data=sort_bin.value))
            self.get_logger().info(
                f"bin {sort_bin.value} {sort_bin.name}: GTIN {code.fields['01']} "
                f"lot {code.fields['10']} exp {code.fields['17']}"
            )
            self.draw(frame, code.corners, f"bin {sort_bin.value} {sort_bin.name} lot {code.fields['10']}", COLOURS[sort_bin])
        out = self.bridge.cv2_to_imgmsg(frame, "bgr8")
        out.header = msg.header
        self.image_pub.publish(out)

    @staticmethod
    def draw(frame, corners, text, colour) -> None:
        pts = corners.reshape(-1, 1, 2).astype(int)
        cv2.polylines(frame, [pts], True, colour, 3)
        x, y = pts[0, 0]
        cv2.putText(frame, text, (int(x), int(y) - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)


def main() -> None:
    rclpy.init()
    rclpy.spin(CodeReader())


if __name__ == "__main__":
    main()
