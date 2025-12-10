"""
Static Transform Broadcaster for camera relative to base_link.
This node publishes static transforms:
  - map -> base_link (base at origin)
  - base_link -> camera_link (camera mounted on robot)
"""

import rclpy
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math


class StaticCameraBroadcaster(Node):
    """Publishes static transforms for robot structure."""

    def __init__(self):
        super().__init__('static_camera_broadcaster')
        
        # Create static broadcaster
        self.br = StaticTransformBroadcaster(self)
        
        # Define static transforms
        self.publish_static_transforms()
        
        self.get_logger().info('Static camera broadcaster started')

    def publish_static_transforms(self):
        """Publish all static transforms."""
        # Transform 1: map -> base_link
        # Base is at origin of map
        t1 = TransformStamped()
        t1.header.stamp = self.get_clock().now().to_msg()
        t1.header.frame_id = 'map'
        t1.child_frame_id = 'base_link'
        
        # Base at origin with no rotation
        t1.transform.translation.x = 0.0
        t1.transform.translation.y = 0.0
        t1.transform.translation.z = 0.0
        t1.transform.rotation.x = 0.0
        t1.transform.rotation.y = 0.0
        t1.transform.rotation.z = 0.0
        t1.transform.rotation.w = 1.0
        
        # Transform 2: base_link -> camera_link
        # Camera is 0.2m forward, 0.5m high, tilted down slightly
        t2 = TransformStamped()
        t2.header.stamp = self.get_clock().now().to_msg()
        t2.header.frame_id = 'base_link'
        t2.child_frame_id = 'camera_link'
        
        # Position: forward 0.2m, height 0.5m
        t2.transform.translation.x = 0.2
        t2.transform.translation.y = 0.0
        t2.transform.translation.z = 0.5
        
        # Rotation: 15 degrees downward (around y-axis)
        angle = math.radians(15)
        t2.transform.rotation.x = math.sin(angle / 2)
        t2.transform.rotation.y = 0.0
        t2.transform.rotation.z = 0.0
        t2.transform.rotation.w = math.cos(angle / 2)
        
        # Broadcast both transforms
        self.br.sendTransform([t1, t2])
        
        self.get_logger().info('Published transforms:')
        self.get_logger().info(f'  map -> base_link (at origin)')
        self.get_logger().info(f'  base_link -> camera_link (x=0.2m, z=0.5m, pitch=-15°)')


def main(args=None):
    rclpy.init(args=args)
    node = StaticCameraBroadcaster()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
