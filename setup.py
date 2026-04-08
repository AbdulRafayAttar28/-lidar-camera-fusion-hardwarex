from setuptools import find_packages, setup

package_name = 'lidar_camera_fusion_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sumanth',
    maintainer_email='sumanth@todo.todo',
    description='LiDAR + Camera sensor fusion project',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'fusion_node = lidar_camera_fusion.fusion_node:main'
        ],
    },
)

