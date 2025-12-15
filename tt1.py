import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import random
plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False # 解决负号显示问题
# ==========================================
# 1. 机械臂参数定义
# ==========================================
d1 = 0.400
a1 = 0.050
a2 = 0.400
a3 = 0.350
a4 = 0.100  # 手腕偏置
d5 = 0.100

# 关节限位 (单位: 度) - 你可以根据实际情况修改
limits = [
    (-160, 160), # 关节1范围
    (-90, 90),   # 关节2范围
    (-150, 150), # 关节3范围
    (-90, 90),   # 关节4范围
    (-180, 180)  # 关节5范围
]

# ==========================================
# 2. 核心数学工具
# ==========================================
def get_dh_matrix(theta, d, a, alpha_rad):
    """计算单个关节的 D-H 变换矩阵"""
    ct = np.cos(theta)
    st = np.sin(theta)
    ca = np.cos(alpha_rad)
    sa = np.sin(alpha_rad)
    
    return np.array([
        [ct, -st*ca,  st*sa, a*ct],
        [st,  ct*ca, -ct*sa, a*st],
        [0,   sa,     ca,    d   ],
        [0,   0,      0,     1   ]
    ])

def calculate_all_joints_pos(angles):
    """
    输入: 5个关节角
    输出: 所有关节点(包括基座和末端)的坐标列表 [(x,y,z), ...]
    """
    th1, th2, th3, th4, th5 = angles
    
    # D-H 参数表 (theta, d, a, alpha)
    # 注意: 这里 alpha 已经转为弧度输入
    dh_params = [
        (th1, d1, a1, np.radians(90)),
        (th2, 0,  a2, 0),
        (th3, 0,  a3, 0),
        (th4, 0,  a4, np.radians(90)),
        (th5, d5, 0,  0)
    ]
    
    # 初始矩阵 (基座原点)
    T = np.eye(4)
    
    # 存储所有点的坐标，先放入基座原点 (0,0,0)
    points = [T[:3, 3]]
    
    # 逐步乘以变换矩阵，获取每个关节的位置
    for param in dh_params:
        theta, d, a, alpha = param
        Ti = get_dh_matrix(theta, d, a, alpha)
        T = T @ Ti # 矩阵乘法
        points.append(T[:3, 3])
        
    return np.array(points)

# ==========================================
# 3. 功能一：绘制单次运动姿态
# ==========================================
def plot_arm_pose(ax, angles_deg):
    angles_rad = np.radians(angles_deg)
    points = calculate_all_joints_pos(angles_rad)
    
    # 提取 x, y, z 序列
    xs = points[:, 0]
    ys = points[:, 1]
    zs = points[:, 2]
    
    # 绘制骨架连线 (蓝色粗线)
    ax.plot(xs, ys, zs, linewidth=3, color='blue', label='机械臂骨架', marker='o', markersize=6)
    
    # 标记末端点 (红色大点)
    ax.scatter(xs[-1], ys[-1], zs[-1], c='red', s=100, label='末端法兰')

# ==========================================
# 4. 功能二：生成并绘制工作空间 (点云)
# ==========================================
def plot_workspace_cloud(ax, num_samples=2000):
    print(f"正在生成 {num_samples} 个采样点以模拟工作空间，请稍候...")
    
    x_list, y_list, z_list = [], [], []
    
    for _ in range(num_samples):
        # 在限位范围内随机生成角度
        rand_deg = [random.uniform(L[0], L[1]) for L in limits]
        rand_rad = np.radians(rand_deg)
        
        # 只计算末端位置即可
        points = calculate_all_joints_pos(rand_rad)
        end_pos = points[-1]
        
        x_list.append(end_pos[0])
        y_list.append(end_pos[1])
        z_list.append(end_pos[2])
        
    # 绘制散点图 (绿色半透明小点)
    ax.scatter(x_list, y_list, z_list, s=1, c='green', alpha=0.1, label='工作空间')

# ==========================================
# 5. 主程序
# ==========================================
if __name__ == "__main__":
    # 创建 3D 画布
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # --- A. 画工作空间 (这步比较慢，不需要可以注释掉) ---
    plot_workspace_cloud(ax, num_samples=10000)
    
    # --- B. 画当前姿态 ---
    # 设定一组测试角度 (度)
    test_angles = [0, 120, 30, 40, 0] 
    plot_arm_pose(ax, test_angles)
    
    # --- C. 设置图表属性 ---
    ax.set_xlabel('X 轴 (m)')
    ax.set_ylabel('Y 轴 (m)')
    ax.set_zlabel('Z 轴 (m)')
    ax.set_title(f'五自由度机械臂姿态与工作空间当前角度: {test_angles}')
    
    # 设置坐标轴比例一致 (非常重要，否则机械臂看起来会变形)
    # 获取当前显示范围
    all_limits = np.array([ax.get_xlim3d(), ax.get_ylim3d(), ax.get_zlim3d()])
    # 找出最大跨度
    span = np.abs(all_limits[:, 1] - all_limits[:, 0]).max()
    # 计算中心点
    centers = np.mean(all_limits, axis=1)
    # 重新设置范围
    ax.set_xlim3d([centers[0] - span/2, centers[0] + span/2])
    ax.set_ylim3d([centers[1] - span/2, centers[1] + span/2])
    ax.set_zlim3d([centers[2] - span/2, centers[2] + span/2])
    
    plt.legend()
    plt.show()
