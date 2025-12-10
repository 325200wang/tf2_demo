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
        # 初始化节点
        super().__init__('moving_object_broadcaster')
        
        # 创建动态 TF 广播器，用来持续发送 TransformStamped
        #  tf2 的 Python 封装，内部负责把消息发到 /tf
        self.br = TransformBroadcaster(self)
        
        # 物体运动参数
        # 频率：1Hz，1 秒完成一个完整的正弦周期
        self.frequency = 1.0  # Hz (complete cycle every 1 second)
        # 幅值：最大摆动距离 0.2m（y 和 z 方向都是 ±0.2m）
        self.amplitude = 0.2  
        # 物体在相机前方的中心位置：x = 0.8m
        self.center_x = 0.8   
        # 物体在相机坐标系下的中心高度：z = 1.0m
        self.center_z = 1.0  
        
        # 创建一个定时器，每 0.05 秒（20Hz）调用一次 publish_transform
        # 以 20Hz 发布动态 TF
        self.timer = self.create_timer(0.05, self.publish_transform)
        
        self.get_logger().info('Moving object broadcaster started')
        self.get_logger().info('Object moves in sinusoidal pattern in front of camera')

    def publish_transform(self):
        """Publish the dynamic transform for moving object."""
        # 获取当前的系统时间，单位秒
        # 用它来算正弦相位，从而得到随时间变化的位置
        current_time = time.time()
        
        # 计算正弦相位：phase = 2π f t
        # f 是频率（Hz），t 是当前时间（秒）
        phase = 2.0 * math.pi * self.frequency * current_time
        
        # ===== 计算物体在相机坐标系下的 y 和 z 偏移 =====
        # y 随时间按正弦在 [-amplitude, +amplitude] 中来回摆动
        y_offset = self.amplitude * math.sin(phase)
        # z 也随时间摆动，只是相位延后 90°（π/2），这样 y/z 的运动不同步
        # 这样轨迹更像椭圆，而不是简单的上下或左右晃
        z_offset = self.amplitude * math.sin(phase + math.pi / 2)  # 90° phase shift
        
        # ===== 构造 TransformStamped 消息：camera_link -> object_frame =====
        t = TransformStamped()
        
        # header.stamp 使用 ROS2 的节点时钟时间（不是 time.time）
        # 这样 TF 时间戳和 tf2 缓存里的其他变换在同一个时基上
        t.header.stamp = self.get_clock().now().to_msg()
        # 父坐标系：camera_link（相机坐标系）
        t.header.frame_id = 'camera_link'
        # 子坐标系：object_frame（随时间移动的“物体”坐标系）
        t.child_frame_id = 'object_frame'
        
        # ===== 设置平移部分：物体相对于相机的位置 =====
        # x 固定在相机前方 center_x 米
        t.transform.translation.x = self.center_x
        # y 在中心左右摆动
        t.transform.translation.y = y_offset
        # z 在中心上下摆动
        t.transform.translation.z = self.center_z + z_offset
        
        # ===== 设置旋转部分：这里简化为“没有旋转” =====
        # 四元数 (0, 0, 0, 1) 表示单位旋转（即不旋转）
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        
        # ===== 通过 TF 广播器发送这个 TransformStamped =====
        # 发布到 /tf 话题，tf2 的其它节点（listener）就都能看到这个坐标变换
        self.br.sendTransform(t)


def main(args=None):
    # 初始化 rclpy
    rclpy.init(args=args)
    # 创建节点实例
    node = MovingObjectBroadcaster()
    
    try:
        # 进入 ROS 事件循环，等待定时器和其它回调
        rclpy.spin(node)
    except KeyboardInterrupt:
        # Ctrl+C 时退出
        pass
    finally:
        # 清理节点，关闭 rclpy
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
