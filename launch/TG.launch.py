from launch import LaunchDescription
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    share_dir = get_package_share_directory('ydlidar_ros2_driver')
    rviz_config_file = os.path.join(share_dir, 'config', 'ydlidar.rviz')

    return LaunchDescription([
        Node(
            package='ydlidar_ros2_driver',
            executable='ydlidar_ros2_driver_node',
            name='ydlidar_ros2_driver_node',
            output='screen',
            parameters=[
                {'port': '/dev/ttyUSB0'},
                {'baudrate': 512000},
                {'frame_id': 'laser_frame'},
                {'lidar_type': 0},
                {'resolution_fixed': True},
                {'auto_reconnect': True},
                {'reversion': False},
                {'inverted': False},
                {'is_single_channel': False},
                {'intensity': False},
                {'support_motor_dtr': False},
                {'angle_min': -180.0},
                {'angle_max': 180.0},
                {'range_min': 0.05},
                {'range_max': 12.0},
                {'sample_rate': 10},
                {'frequency': 10.0},
                {'invalid_range_is_inf': True},
            ],
            arguments=['--ros-args', '--log-level', 'debug']
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_laser',
            arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'laser_frame'],
            output='screen'
        ),
        
Node(
    package='tf2_ros',
    executable='static_transform_publisher',
    name='static_tf_pub_camera',
    arguments=[
        '0.12', '0.0', '0.05',   # try 10cm ahead, 2cm right, 3cm up
        '0', '0.0', '0',         # small tilt upward
        'laser_frame', 'camera'
    ],
    output='screen'
),



        Node(
    package='v4l2_camera',
    executable='v4l2_camera_node',
    name='usb_camera',
    output='screen',
    parameters=[
        {'video_device': '/dev/video2'},
        
    ]
),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_file],
            output='screen'
        )
    ])

