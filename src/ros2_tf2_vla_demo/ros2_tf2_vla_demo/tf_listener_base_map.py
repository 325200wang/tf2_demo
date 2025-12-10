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
import traceback
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
import tf2_geometry_msgs
import math


class TFListener(Node):
    """监听相机坐标系下的检测结果，并转换到其他坐标系。"""

    def __init__(self):
        # 初始化节点，节点名为 tf_listener_base_map
        super().__init__('tf_listener_base_map')
        
        # 1) 创建 TF2 缓冲区和监听器
        # Buffer：在内存中缓存 TF 树（/tf 与 /tf_static 中的所有变换）
        # TransformListener：订阅 /tf、/tf_static，并不断往 Buffer 里塞数据
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # 2) 订阅相机坐标系下的检测结果
        #   topic: /detected_object_in_camera
        #   消息类型: PoseStamped（带有坐标系 frame_id 的姿态）
        self.subscription = self.create_subscription(
            PoseStamped,
            '/detected_object_in_camera',
            self.detection_callback,
            10
        )
        
        # 3) 发布转换到 map 坐标系下的结果
        #   用 PoseArray 是为了方便在 RViz 里一次显示多个点（即使现在只有一个）
        self.pub_map = self.create_publisher(
            PoseArray,
            '/detected_object_in_map',
            10
        )
        
        # 4) 发布转换到 base_link 坐标系下的结果
        self.pub_base = self.create_publisher(
            PoseArray,
            '/detected_object_in_base',
            10
        )
        
        self.get_logger().info('TF Listener started')
        self.get_logger().info('Listening for detections on /detected_object_in_camera')
        self.get_logger().info('Publishing transformed poses on /detected_object_in_map and /detected_object_in_base')

    def _safe_do_transform_pose(self, input_pose_stamped: PoseStamped, transform):
        """
        对 tf2_geometry_msgs.do_transform_pose 做一层“兼容性封装”。

        一些 ROS/包版本中，do_transform_pose 期望的参数是 PoseStamped，
        另一些版本可能期望的是 Pose。这里：
        1) 先直接尝试传 PoseStamped
        2) 如果报 AttributeError（表示类型不对），再尝试传 Pose
        3) 如果返回的是 Pose，就手动封装回 PoseStamped
        """
        try:
            # 首先尝试标准用法：传入 PoseStamped
            return tf2_geometry_msgs.do_transform_pose(input_pose_stamped, transform)
        except AttributeError:
            # 如果报 AttributeError，说明内部访问不到“期望字段”，
            # 那就尝试只传入 Pose（即 msg.pose）
            try:
                res = tf2_geometry_msgs.do_transform_pose(input_pose_stamped.pose, transform)
                # 如果返回的是 Pose，就自己包装成 PoseStamped
                if isinstance(res, Pose):
                    out = PoseStamped()
                    out.header = input_pose_stamped.header
                    out.pose = res
                    return out
                return res
            except Exception:
                # 二次 try 也失败的话，把原始 AttributeError 抛上去
                raise

    def detection_callback(self, msg: PoseStamped):
        """
        订阅回调：每收到一条相机坐标系下的检测结果，就进行以下操作：
        1. 做一些防御性检查，确保消息结构正确
        2. 用消息的时间戳进行 TF 查询（时间对齐）
        3. 先把姿态从 camera_link -> base_link
        4. 再从 base_link -> map
        5. 发布转换后的结果（PoseArray）并打印日志
        """
        try:
            # ===== 1) 防御性检查：确保 msg 有预期的字段 =====
            if not hasattr(msg, 'pose'):
                self.get_logger().warn(
                    f"tf_listener: unexpected message type {type(msg)}; "
                    f"no 'pose' attribute. msg fields: {dir(msg)}"
                )
                return
            if not hasattr(msg.pose, 'position'):
                self.get_logger().warn(
                    "tf_listener: incoming msg.pose has no 'position' attribute"
                )
                return

            # ===== 2) 使用消息头的时间戳进行 TF 查询 =====
            # 这样可以做到“在检测发生的那一刻”的坐标变换，
            # 而不是用当前最新的 TF（防止时间不对齐导致误差）。
            timestamp = msg.header.stamp

            # ===== 3) camera_link -> base_link 的变换 =====
            try:
                # lookup_transform(target_frame, source_frame, time, timeout)
                # 这里要的是：camera 中的点 -> base 中的点
                # 所以 target = 'base_link', source = 'camera_link'
                transform_cb = self.tf_buffer.lookup_transform(
                    'base_link',
                    'camera_link',
                    timestamp,
                    timeout=rclpy.duration.Duration(seconds=1.0)
                )
            except Exception as ex_lookup:
                # 如果查不到这个变换（刚启动还没数据，或 TF 树不连通），打印警告
                self.get_logger().warn(
                    f"tf_listener: lookup_transform base<-camera failed: {ex_lookup}"
                )
                return

            # 使用封装好的 _safe_do_transform_pose 进行坐标转换
            # 输入：原始 msg（camera frame）
            # 变换：camera_link -> base_link
            # 输出：base_link frame 下的 PoseStamped
            pose_in_base = self._safe_do_transform_pose(msg, transform_cb)
            pose_in_base.header.frame_id = 'base_link'

            # 为 RViz 构造 PoseArray 消息，只放一个 pose
            pose_array_base = PoseArray()
            pose_array_base.header.frame_id = 'base_link'
            pose_array_base.header.stamp = pose_in_base.header.stamp
            pose_array_base.poses = [pose_in_base.pose]
            # 发布到 /detected_object_in_base
            self.pub_base.publish(pose_array_base)

            # ===== 4) 再做 base_link -> map 的变换 =====
            try:
                transform_bm = self.tf_buffer.lookup_transform(
                    'map',
                    'base_link',
                    timestamp,
                    timeout=rclpy.duration.Duration(seconds=1.0)
                )
            except Exception as ex_lookup2:
                self.get_logger().warn(
                    f"tf_listener: lookup_transform map<-base failed: {ex_lookup2}"
                )
                return

            # 把“base_link 下的位姿”再变换到 map 下
            pose_in_map = self._safe_do_transform_pose(pose_in_base, transform_bm)
            pose_in_map.header.frame_id = 'map'

            # 同样构造 PoseArray 方便 RViz 可视化
            pose_array_map = PoseArray()
            pose_array_map.header.frame_id = 'map'
            pose_array_map.header.stamp = pose_in_map.header.stamp
            pose_array_map.poses = [pose_in_map.pose]
            self.pub_map.publish(pose_array_map)

            # ===== 5) 打印一些关键信息：三种坐标系下的位置 + map 下的 yaw =====
            try:
                # camera_link 下的坐标
                x_cam = msg.pose.position.x
                y_cam = msg.pose.position.y
                z_cam = msg.pose.position.z

                # base_link 下的坐标
                x_base = pose_in_base.pose.position.x
                y_base = pose_in_base.pose.position.y
                z_base = pose_in_base.pose.position.z

                # map 下的坐标
                x_map = pose_in_map.pose.position.x
                y_map = pose_in_map.pose.position.y
                z_map = pose_in_map.pose.position.z

                # 从四元数中手写推导 yaw（绕 z 轴的旋转）
                quat = pose_in_map.pose.orientation
                yaw = math.atan2(
                    2.0 * (quat.w * quat.z + quat.x * quat.y),
                    1.0 - 2.0 * (quat.y * quat.y + quat.z * quat.z)
                )

                # 打印三种坐标系下的位置信息 + map 下的 yaw 角度
                self.get_logger().info(
                    f'Object detected:\n'
                    f'  camera_link: x={x_cam:.3f}, y={y_cam:.3f}, z={z_cam:.3f}\n'
                    f'  base_link:   x={x_base:.3f}, y={y_base:.3f}, z={z_base:.3f}\n'
                    f'  map:         x={x_map:.3f}, y={y_map:.3f}, z={z_map:.3f}, yaw={math.degrees(yaw):.1f}°'
                )
            except Exception as ex_log:
                # 打印日志过程中出异常（比如 pose 没有 orientation），也捕获一下
                self.get_logger().warn(
                    f"tf_listener: logging transformed pose failed: {ex_log}; "
                    f"detail: {traceback.format_exc()}"
                )

        except Exception as e:
            # 整个回调里如果发生了任何未捕获异常，会走到这里
            self.get_logger().error(
                f'tf_listener: unexpected error in detection callback: {e}\n'
                f'{traceback.format_exc()}'
            )


def main(args=None):
    # 初始化 rclpy
    rclpy.init(args=args)
    # 创建节点实例
    node = TFListener()
    
    try:
        # 进入事件循环，处理订阅回调等
        rclpy.spin(node)
    except KeyboardInterrupt:
        # Ctrl+C 时优雅退出
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
