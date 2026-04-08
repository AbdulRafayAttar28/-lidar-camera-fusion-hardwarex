# Low-Cost LiDAR–Camera Fusion Platform

This repository contains the implementation of a low-cost LiDAR and RGB camera fusion system using ROS 2.

## Hardware Used
- YDLiDAR TG30 (2D LiDAR)
- Logitech C270 Camera

## Features
- Real-time LiDAR to camera projection
- Lightweight geometric fusion (no deep learning)
- ROS 2 based modular architecture

## Structure
- src/ → fusion logic
- launch/ → ROS launch files
- docs/ → output visuals

## Usage

Run:
```bash
ros2 launch ydlidar_ros2_driver TG.launch.py
ros2 run v4l2_camera v4l2_camera_node
ros2 run fusion_pkg fusion_node.py