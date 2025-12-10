"""
用 StaticTransformBroadcaster 一次性发布两条静态 TF 变换：
 map 到 base_link
 base_link 到 camera_link

 map -> base_link：机器人基座在地图原点，不旋转
 base_link -> camera_link：相机在基座前方 0.2m、高 0.5m，并稍微“低头”一角度
"""

import rclpy
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster #专门用来发布静态 TF的工具类,静态即不随时间变化，比如相机刚性固定在底盘上的关系
from geometry_msgs.msg import TransformStamped # 用于表示 TF 变换的消息类型
import math


class StaticCameraBroadcaster(Node):
    """定义一个类，继承 ROS2 的 Node 类，用于发布静态相机变换、机器人结构相关的静态变换"""

    def __init__(self):
        super().__init__('static_camera_broadcaster')
        
        # 创建一个静态 TF 广播器对象
        self.br = StaticTransformBroadcaster(self)# 参数 self 表示这个广播器挂在当前节点上
        # 静态广播器的特点：发出的变换会“latched”，新订阅者一连上就能收到（不需要一直重复发很多次）
        # Define static transforms
        self.publish_static_transforms()
        
        self.get_logger().info('Static camera broadcaster started')
        # 静态 TF 启动后发一次就够了，StaticTransformBroadcaster 内部会处理 latched，所以你在 __init__ 里调用一次就 OK，不需要 timer 一直发。
    def publish_static_transforms(self):
        """构造两个 TransformStamped 消息，然后一次性发出去"""
        # Transform 1: map -> base_link
        # Base is at origin of map
        t1 = TransformStamped()#新建一条“变换消息”
        t1.header.stamp = self.get_clock().now().to_msg()#时间戳，使用当前时间即可
        t1.header.frame_id = 'map'#parent frame是 map
        t1.child_frame_id = 'base_link'#child frame是 base_link
        #base_link 相对于 map 的姿态
        # 在 map 坐标系中，机器人基座 base_link 在 (0,0,0)，姿态与 map 对齐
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
        #相机坐标系 camera_link 相对于机器人基座 base_link 的位置/姿态
        # Position: forward 0.2m, height 0.5m
        t2.transform.translation.x = 0.2#前方
        t2.transform.translation.y = 0.0#左侧
        t2.transform.translation.z = 0.5#向上
        
        # Rotation: 15 degrees upward (around y-axis)
        angle = math.radians(15)
        t2.transform.rotation.x = 0.0
        t2.transform.rotation.y = math.sin(angle / 2)
        t2.transform.rotation.z = 0.0
        t2.transform.rotation.w = math.cos(angle / 2)
        #绕 x 轴旋转 θ：qx = sin(θ/2), qy=0, qz=0, qw=cos(θ/2)
        #绕 y 轴旋转 θ：qx = 0, qy=sin(θ/2), qz=0, qw=cos(θ/2)
        #绕 z 轴旋转 θ：qx = 0, qy=0, qz=sin(θ/2), qw=cos(θ/2)
        # 把两个 TransformStamped 一次性通过 TF 系统广播出去
        self.br.sendTransform([t1, t2])
        
        self.get_logger().info('Published transforms:')
        self.get_logger().info(f'  map -> base_link (at origin)')
        self.get_logger().info(f'  base_link -> camera_link (x=0.2m, z=0.5m, pitch=15°)')


def main(args=None):
    rclpy.init(args=args)#初始化 ROS2 通信
    node = StaticCameraBroadcaster()#创建节点实例，构造时会立即发送 static transform
    
    try:
        rclpy.spin(node)#让节点保持运行，处理回调
        #对 static broadcaster 来说，主要是“让进程别退出”，其他节点/工具随时可以连上来订阅 TF
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
