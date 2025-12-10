from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'ros2_tf2_vla_demo'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*.py'))),
        (os.path.join('share', package_name, 'rviz'), glob(os.path.join('rviz', '*.rviz'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dubhe',
    maintainer_email='a18967707065@icloud.com',
    description='ROS2 TF2 VLA Spatial Reasoning Demo',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'static_camera_broadcaster=ros2_tf2_vla_demo.static_camera_broadcaster:main',
            'moving_object_broadcaster=ros2_tf2_vla_demo.moving_object_broadcaster:main',
            'fake_detector=ros2_tf2_vla_demo.fake_detector_in_camera:main',
            'tf_listener=ros2_tf2_vla_demo.tf_listener_base_map:main',
        ],
    },
)
