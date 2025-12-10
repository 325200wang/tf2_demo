"""
TF2 Listener Node.
This node demonstrates key TF2 capabilities:
1. Subscribes to detected object pose in camera frame
2. Uses TF2 to transform it to base_link and map frames
3. Publishes results and prints information
4. Shows proper timestamp alignment when querying transforms
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, PoseArray, Pose
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
import tf2_geometry_msgs
import math


class TFListener(Node):
    """Listens to camera detections and transforms them to other frames."""

    def __init__(self):
        super().__init__('tf_listener_base_map')
        
        # Create TF2 buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # Subscriber for camera frame detections
        self.subscription = self.create_subscription(
            PoseStamped,
            '/detected_object_in_camera',
            self.detection_callback,
            10
        )
        
        # Publisher for map frame results (PoseArray for RViz visualization)
        self.pub_map = self.create_publisher(
            PoseArray,
            '/detected_object_in_map',
            10
        )
        
        # Publisher for base_link frame results (PoseArray for RViz visualization)
        self.pub_base = self.create_publisher(
            PoseArray,
            '/detected_object_in_base',
            10
        )
        
        self.get_logger().info('TF Listener started')
        self.get_logger().info('Listening for detections on /detected_object_in_camera')
        self.get_logger().info('Publishing transformed poses on /detected_object_in_map and /detected_object_in_base')

    def detection_callback(self, msg: PoseStamped):
        """
        Process detection message and transform it to other frames.
        
        This demonstrates:
        - Using timestamp from message header for time-aligned transforms
        - Transforming between multiple frames
        - Proper error handling
        """
        try:
            # Get the timestamp from the detection message
            # This ensures we use the correct transform at this point in time
            timestamp = msg.header.stamp
            
            # Transform camera frame detection to base_link
            # This shows: camera_link -> base_link transformation
            try:
                transform_cb = self.tf_buffer.lookup_transform(
                    'base_link',           # target frame
                    'camera_link',         # source frame
                    timestamp,             # timestamp for this transform
                    timeout=rclpy.duration.Duration(seconds=1.0)
                )
                # Apply transform to pose
                pose_in_base = tf2_geometry_msgs.do_transform_pose(
                    msg, transform_cb
                )
                pose_in_base.header.frame_id = 'base_link'
                
                # Create PoseArray for visualization
                pose_array_base = PoseArray()
                pose_array_base.header.frame_id = 'base_link'
                pose_array_base.header.stamp = pose_in_base.header.stamp
                pose_array_base.poses = [pose_in_base.pose]
                self.pub_base.publish(pose_array_base)
                
                # Extract position for logging
                x_base = pose_in_base.pose.position.x
                y_base = pose_in_base.pose.position.y
                z_base = pose_in_base.pose.position.z
                
            except Exception as e:
                self.get_logger().warn(f'Failed to transform to base_link: {e}')
                return
            
            # Transform base_link to map
            # This shows: base_link -> map transformation
            try:
                transform_bm = self.tf_buffer.lookup_transform(
                    'map',           # target frame
                    'base_link',     # source frame
                    timestamp,       # timestamp for this transform
                    timeout=rclpy.duration.Duration(seconds=1.0)
                )
                # Apply transform to base_link pose
                pose_in_map = tf2_geometry_msgs.do_transform_pose(
                    pose_in_base, transform_bm
                )
                pose_in_map.header.frame_id = 'map'
                
                # Create PoseArray for visualization
                pose_array_map = PoseArray()
                pose_array_map.header.frame_id = 'map'
                pose_array_map.header.stamp = pose_in_map.header.stamp
                pose_array_map.poses = [pose_in_map.pose]
                self.pub_map.publish(pose_array_map)
                
                # Extract position for logging
                x_map = pose_in_map.pose.position.x
                y_map = pose_in_map.pose.position.y
                z_map = pose_in_map.pose.position.z
                
                # Extract yaw for logging
                quat = pose_in_map.pose.orientation
                yaw = math.atan2(
                    2.0 * (quat.w * quat.z + quat.x * quat.y),
                    1.0 - 2.0 * (quat.y * quat.y + quat.z * quat.z)
                )
                
                # Log the result
                self.get_logger().info(
                    f'Object detected:\n'
                    f'  camera_link: x={msg.pose.position.x:.3f}, '
                    f'y={msg.pose.position.y:.3f}, z={msg.pose.position.z:.3f}\n'
                    f'  base_link:   x={x_base:.3f}, y={y_base:.3f}, z={z_base:.3f}\n'
                    f'  map:         x={x_map:.3f}, y={y_map:.3f}, z={z_map:.3f}, yaw={math.degrees(yaw):.1f}°'
                )
                
            except Exception as e:
                self.get_logger().warn(f'Failed to transform to map: {e}')
                
        except Exception as e:
            self.get_logger().error(f'Error in detection callback: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = TFListener()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
