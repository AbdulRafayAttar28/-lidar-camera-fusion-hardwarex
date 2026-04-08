#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import yaml
import os
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

class LidarCameraFusion(Node):
    def __init__(self):
        super().__init__('lidar_camera_fusion')

        self.bridge = CvBridge()
        self.image = None
        self.camera_info = self.load_camera_calibration()

        # QoS for lidar subscription
        sensor_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=5
        )

        # Subscriptions
        self.subscription_image = self.create_subscription(
            Image, '/image_raw', self.image_callback, 10)
        self.subscription_lidar = self.create_subscription(
            LaserScan, '/scan', self.lidar_callback, qos_profile=sensor_qos)

        # Publisher for fused image
        self.image_pub = self.create_publisher(Image, '/fused_image', 10)

    def load_camera_calibration(self):
        path = os.path.expanduser('~/.ros/camera_info/uvc_camera_(046d:0825).yaml')
        with open(path, 'r') as f:
            calib = yaml.safe_load(f)

        K = np.array(calib['camera_matrix']['data']).reshape((3, 3))
        D = np.array(calib['distortion_coefficients']['data'])
        return {'K': K, 'D': D}

    def image_callback(self, msg):
        self.image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def lidar_callback(self, scan):
        if self.image is None:
            return

        img = self.image.copy()
        height, width = img.shape[:2]
        K = self.camera_info['K']

        angles = np.linspace(scan.angle_min, scan.angle_max, len(scan.ranges))
        ranges = np.array(scan.ranges)

        valid_points = 0
        for i, r in enumerate(ranges):
            if np.isinf(r) or np.isnan(r):
                continue

            x_l = r * np.cos(angles[i])
            y_l = r * np.sin(angles[i])
            z_l = 0.0  # 2D LiDAR

            point_l = np.array([x_l, y_l, z_l, 1.0]).reshape((4, 1))

            # Adjust translation if needed based on camera-LiDAR setup
            T = np.array([
                [1, 0, 0, 0.12],  # 12 cm forward
                [0, 1, 0, 0.0],   # no lateral offset
                [0, 0, 1, 0.05],  # 5 cm up
                [0, 0, 0, 1]
            ])

            point_c = T @ point_l
            x, y, z, _ = point_c.flatten()

            if z <= 0 or z > 5.0:
                continue

            u = int((K[0, 0] * x / z) + K[0, 2])
            v = int((K[1, 1] * y / z) + K[1, 2])

            if 0 <= u < width and 0 <= v < height:
                print(f"[OK] Projected LiDAR point to image: u={u}, v={v}")
                cv2.circle(img, (u, v), 2, (0, 0, 255), -1)
                valid_points += 1

        # Green dot for sanity check
        cv2.circle(img, (100, 100), 5, (0, 255, 0), -1)

        self.get_logger().info(f"Published fused image with {valid_points} points.")
        cv2.imshow("LiDAR Projection", img)
        cv2.waitKey(1)

        # Publish the image
        fused_msg = self.bridge.cv2_to_imgmsg(img, encoding='bgr8')
        self.image_pub.publish(fused_msg)

def main(args=None):
    rclpy.init(args=args)
    node = LidarCameraFusion()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
