import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
from matplotlib import font_manager
import platform

# ==========================================
# 0. 解决中文显示问题 (跨平台)
# ==========================================
def set_chinese_font():
    system = platform.system()
    try:
        if system == 'Windows':
            plt.rcParams['font.sans-serif'] = ['SimHei'] # Windows 黑体
        elif system == 'Darwin': # Mac
            plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC']
        else: # Linux
            plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
    except:
        pass
    plt.rcParams['axes.unicode_minus'] = False # 解决负号显示问题

set_chinese_font()

# ==========================================
# 1. 机械臂 D-H 参数
# ==========================================
d1, a1 = 0.400, 0.050
a2     = 0.400
a3     = 0.350
a4     = 0.050
d5     = 0.100

# ==========================================
# 2. 运动学核心函数
# ==========================================
def get_dh_matrix(theta, d, a, alpha_rad):
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha_rad), np.sin(alpha_rad)
    return np.array([
        [ct, -st*ca,  st*sa, a*ct],
        [st,  ct*ca, -ct*sa, a*st],
        [0,   sa,     ca,    d   ],
        [0,   0,      0,     1   ]
    ])

def calculate_chain(angles_rad):
    """返回所有关节坐标点的列表"""
    th1, th2, th3, th4, th5 = angles_rad
    dh_params = [
        (th1, d1, a1, np.radians(90)),
        (th2, 0,  a2, 0),
        (th3, 0,  a3, 0),
        (th4, 0,  a4, np.radians(90)),
        (th5, d5, 0,  0)
    ]
    
    T = np.eye(4)
    points = [T[:3, 3]] # 起点 (0,0,0)
    
    for param in dh_params:
        Ti = get_dh_matrix(*param)
        T = T @ Ti
        points.append(T[:3, 3])
        
    return np.array(points)

# ==========================================
# 3. 动画与绘图逻辑
# ==========================================
class RobotArmAnimator:
    def __init__(self):
        self.fig = plt.figure(figsize=(10, 8))
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        # 定义两个关键姿态 (起始 -> 结束)
        self.start_deg = np.array([0, -30, 0, 0, 0])
        self.end_deg   = np.array([90, 90, -60, 90, 0])
        
        # 颜色配置
        self.colors = ['black', 'orange', 'green', 'purple', 'cyan', 'red']
        self.labels = ['基座', 'J1 (肩)', 'J2 (肘)', 'J3 (腕臂)', 'J4 (腕转)', 'TCP (末端)']

        # 初始化绘图元素
        self.line, = self.ax.plot([], [], [], 'o-', lw=4, color='gray') # 连杆
        self.scatters = None
        self.text_labels = [] # 存储文字对象

        # 设置场景范围
        self.ax.set_xlim(-0.8, 0.8)
        self.ax.set_ylim(-0.8, 0.8)
        self.ax.set_zlim(0, 1.0)
        self.ax.set_xlabel('X (m)')
        self.ax.set_ylabel('Y (m)')
        self.ax.set_zlabel('Z (m)')
        self.ax.set_title('五自由度机械臂运动仿真', fontsize=15)

    def update(self, frame):
        # 1. 计算当前帧的角度 (线性插值)
        # 这里的 100 是总帧数，实现来回摆动效果
        progress = (np.sin(frame * 0.05) + 1) / 2  
        current_deg = self.start_deg + (self.end_deg - self.start_deg) * progress
        
        # 2. 计算坐标
        points = calculate_chain(np.radians(current_deg))
        xs, ys, zs = points[:, 0], points[:, 1], points[:, 2]
        
        # 3. 更新连杆 (线)
        self.line.set_data(xs, ys)
        self.line.set_3d_properties(zs)
        
        # 4. 更新关节 (多彩散点)
        if self.scatters:
            self.scatters.remove()
        
        # 绘制不同颜色的点
        self.scatters = self.ax.scatter(xs, ys, zs, s=150, c=self.colors, depthshade=True)
        
        # 5. 更新文字标签 (稍微偏移一点，避免遮挡)
        # 先清除旧标签
        for txt in self.text_labels:
            txt.remove()
        self.text_labels = []
        
        for i, (x, y, z) in enumerate(points):
            label_text = f"{self.labels[i]}({x:.2f}, {y:.2f}, {z:.2f})"
            txt = self.ax.text(x, y, z + 0.05, label_text, fontsize=8, color=self.colors[i])
            self.text_labels.append(txt)
            
        return self.line, self.scatters

    def start(self):
        # 创建动画
        self.ani = animation.FuncAnimation(
            self.fig, 
            self.update, 
            frames=np.arange(0, 200), 
            interval=50, # 每帧间隔 50ms
            blit=False
        )
        plt.show()

# ==========================================
# 4. 运行
# ==========================================
if __name__ == "__main__":
    print("正在启动动画窗口...")
    robot = RobotArmAnimator()
    robot.start()
