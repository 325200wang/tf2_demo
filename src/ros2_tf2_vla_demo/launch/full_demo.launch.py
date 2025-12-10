"""
Full Demo Launch - All components
Shows the complete pipeline:
1. Static transforms (map/base/camera)
2. Dynamic object moving in front of camera
3. Fake detector publishing detection in camera frame
4. TF listener transforming to base_link and map frames
5. RViz visualization
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Get package directory
    pkg_dir = get_package_share_directory('ros2_tf2_vla_demo')
    rviz_config = os.path.join(pkg_dir, 'rviz', 'tf2_vla_demo.rviz')
    
    # Launch arguments
    use_rviz = LaunchConfiguration('use_rviz')
    use_rviz_arg = DeclareLaunchArgument(
        'use_rviz',
        default_value='true',
        description='Launch RViz visualization'
    )
    
    # Static camera broadcaster node
    static_broadcaster_node = Node(
        package='ros2_tf2_vla_demo',
        executable='static_camera_broadcaster',
        name='static_camera_broadcaster',
        output='screen'
    )
    
    # Moving object broadcaster node
    moving_object_node = Node(
        package='ros2_tf2_vla_demo',
        executable='moving_object_broadcaster',
        name='moving_object_broadcaster',
        output='screen'
    )
    
    # Fake detector node
    fake_detector_node = Node(
        package='ros2_tf2_vla_demo',
        executable='fake_detector',
        name='fake_detector_in_camera',
        output='screen'
    )
    
    # TF listener node
    tf_listener_node = Node(
        package='ros2_tf2_vla_demo',
        executable='tf_listener',
        name='tf_listener_base_map',
        output='screen'
    )
    
    # RViz node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
        condition=IfCondition(use_rviz)
    )
    
    return LaunchDescription([
        use_rviz_arg,
        static_broadcaster_node,
        moving_object_node,
        fake_detector_node,
        tf_listener_node,
        rviz_node,
    ])
