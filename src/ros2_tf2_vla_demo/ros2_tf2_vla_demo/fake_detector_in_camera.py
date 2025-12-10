"""
Fake Detector Node.
This node simulates a VLA model output by publishing detected object pose in camera frame.
In reality, this would be output from a Vision-Language Action model like GroundingDINO + SAM.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import math
import time


class FakeDetector(Node):
    """Simulates VLA detection output."""

    def __init__(self):
        super().__init__('fake_detector')
        
        # Create publisher for detected object pose (in camera frame)
        self.publisher = self.create_publisher(
            PoseStamped,
            '/detected_object_in_camera',
            10
        )
        
        # Parameters for sinusoidal motion (synchronized with moving_object_broadcaster)
        self.frequency = 1.0  # Hz
        self.amplitude = 0.2  # meters
        self.center_x = 0.8
        self.center_z = 1.0
        
        # Noise level (small amount to simulate detector uncertainty)
        self.noise_stddev = 0.01  # 1cm standard deviation
        
        # Timer for publishing detections
        self.timer = self.create_timer(0.1, self.publish_detection)  # 10 Hz
        
        self.get_logger().info('Fake detector started')
        self.get_logger().info('Publishing detected object pose to /detected_object_in_camera')

    def publish_detection(self):
        """Publish fake detection result."""
        # Get current time
        current_time = time.time()
        
        # Calculate sinusoidal position (synchronized with moving_object_broadcaster)
        phase = 2.0 * math.pi * self.frequency * current_time
        
        y_offset = self.amplitude * math.sin(phase)
        z_offset = self.amplitude * math.sin(phase + math.pi / 2)
        
        # Create PoseStamped message
        pose_msg = PoseStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.header.frame_id = 'camera_link'
        
        # Position (with small noise)
        pose_msg.pose.position.x = self.center_x
        pose_msg.pose.position.y = y_offset
        pose_msg.pose.position.z = self.center_z + z_offset
        
        # Orientation (identity - no rotation)
        pose_msg.pose.orientation.x = 0.0
        pose_msg.pose.orientation.y = 0.0
        pose_msg.pose.orientation.z = 0.0
        pose_msg.pose.orientation.w = 1.0
        
        # Publish
        self.publisher.publish(pose_msg)


def main(args=None):
    rclpy.init(args=args)
    node = FakeDetector()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
