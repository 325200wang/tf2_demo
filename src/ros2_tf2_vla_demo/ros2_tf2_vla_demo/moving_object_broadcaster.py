"""
Dynamic Object Transform Broadcaster.
This node publishes a dynamic transform for an object detected in camera frame.
The object moves in a sinusoidal pattern in front of the camera.
"""

import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math
import time


class MovingObjectBroadcaster(Node):
    """Publishes dynamic transforms for a moving object."""

    def __init__(self):
        super().__init__('moving_object_broadcaster')
        
        # Create dynamic transform broadcaster
        self.br = TransformBroadcaster(self)
        
        # Parameters for sinusoidal motion
        self.frequency = 1.0  # Hz (complete cycle every 1 second)
        self.amplitude = 0.2  # meters (±0.2m in y and z)
        self.center_x = 0.8   # 0.8m in front of camera
        self.center_z = 1.0   # 1.0m height in camera frame
        
        # Timer for publishing transforms
        self.timer = self.create_timer(0.05, self.publish_transform)  # 20 Hz
        
        self.get_logger().info('Moving object broadcaster started')
        self.get_logger().info('Object moves in sinusoidal pattern in front of camera')

    def publish_transform(self):
        """Publish the dynamic transform for moving object."""
        # Get current time
        current_time = time.time()
        
        # Calculate sinusoidal position
        phase = 2.0 * math.pi * self.frequency * current_time
        
        # Object oscillates in y and z directions
        y_offset = self.amplitude * math.sin(phase)
        z_offset = self.amplitude * math.sin(phase + math.pi / 2)  # 90° phase shift
        
        # Create transform: camera_link -> object_frame
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'camera_link'
        t.child_frame_id = 'object_frame'
        
        # Position relative to camera
        t.transform.translation.x = self.center_x
        t.transform.translation.y = y_offset
        t.transform.translation.z = self.center_z + z_offset
        
        # No rotation
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        
        # Publish transform
        self.br.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = MovingObjectBroadcaster()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
