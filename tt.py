import numpy as np

# ==========================================
# 1. 定义机械臂尺寸参数 (单位: 米)
# ==========================================
d1 = 0.400
a1 = 0.050
a2 = 0.400
a3 = 0.350
a4 = 0.050
d5 = 0.100

# ==========================================
# 2. 正运动学 (保持不变)
# ==========================================
def forward_kinematics(angles):
    th1, th2, th3, th4, th5 = angles
    th234 = th2 + th3 + th4
    
    px = np.cos(th1) * (a2*np.cos(th2) + a3*np.cos(th2+th3) + a4*np.cos(th234) + d5*np.sin(th234)) + a1*np.cos(th1)
    py = np.sin(th1) * (a2*np.cos(th2) + a3*np.cos(th2+th3) + a4*np.cos(th234) + d5*np.sin(th234)) + a1*np.sin(th1)
    pz = a2*np.sin(th2) + a3*np.sin(th2+th3) + a4*np.sin(th234) - d5*np.cos(th234) + d1
    
    return np.array([px, py, pz]), th234, th5

# ==========================================
# 3. 逆运动学 (修改版：返回两组解)
# ==========================================
def inverse_kinematics_all_solutions(target_pos, target_phi, target_roll):
    px, py, pz = target_pos
    phi = target_phi
    solutions = [] # 用于存储所有可能的解

    # --- 步骤 1: 关节 1 ---
    theta1 = np.arctan2(py, px) # 这里其实也有两个解(背向)，暂时只取正向
    
    # --- 步骤 2: 关节 4 中心 ---
    r_total = np.sqrt(px**2 + py**2) - a1
    z_total = pz - d1
    
    r4 = r_total - (a4 * np.cos(phi) + d5 * np.sin(phi))
    z4 = z_total - (a4 * np.sin(phi) - d5 * np.cos(phi))
    
    # --- 步骤 3: 关节 3 (求 cos) ---
    k_sq = r4**2 + z4**2
    cos_3 = (k_sq - a2**2 - a3**2) / (2 * a2 * a3)
    
    if abs(cos_3) > 1.000001: # 稍微给点容差
        return []

    # 修正浮点误差，防止超出 [-1, 1]
    cos_3 = np.clip(cos_3, -1.0, 1.0)

    # === 关键修改：同时计算正解和负解 ===
    # 姿态 1: Theta 3 为正 (下肘)
    sin_3_pos = np.sqrt(1 - cos_3**2)
    th3_A = np.arctan2(sin_3_pos, cos_3)
    
    # 姿态 2: Theta 3 为负 (上肘)
    sin_3_neg = -np.sqrt(1 - cos_3**2)
    th3_B = np.arctan2(sin_3_neg, cos_3)
    
    # 分别计算对应的 th2 和 th4
    for th3_candidate in [th3_A, th3_B]:
        s3 = np.sin(th3_candidate)
        c3 = np.cos(th3_candidate)
        
        # 计算 th2
        th2_candidate = np.arctan2(z4, r4) - np.arctan2(a3*s3, a2 + a3*c3)
        
        # 计算 th4
        th4_candidate = phi - th2_candidate - th3_candidate
        
        # 组合结果
        sol = np.array([theta1, th2_candidate, th3_candidate, th4_candidate, target_roll])
        solutions.append(sol)
        
    return solutions

# ==========================================
# 4. 验证脚本
# ==========================================
if __name__ == "__main__":
    # 使用你刚才报错的数据
    truth_deg = np.array([10, 20, -30, 15, 5]) 
    truth_rad = np.radians(truth_deg)
    
    print(f"设定真值 (度): {truth_deg}")

    # FK
    pos, phi, roll = forward_kinematics(truth_rad)
    print(f"FK 计算位置: {np.round(pos, 4)}")

    # IK (获取所有解)
    all_solutions = inverse_kinematics_all_solutions(pos, phi, roll)
    
    print(f"找到 {len(all_solutions)} 组逆解，正在匹配...")
    
    match_found = False
    for i, sol_rad in enumerate(all_solutions):
        sol_deg = np.degrees(sol_rad)
        
        # 计算与真值的误差
        diff = np.abs(truth_deg - sol_deg)
        # 处理 +/- 360 度的周期问题 (虽然这里一般不需要)
        diff = np.minimum(diff, 360 - diff)
        
        max_err = np.max(diff)
        
        print(f"  > 解 {i+1} (度): {np.round(sol_deg, 4)}  --> 最大误差: {max_err:.6f}")
        
        if max_err < 1e-4:
            match_found = True
            print(f"    [成功匹配！]")

    if match_found:
        print(">> 验证成功！其中一组解与输入完全一致。 <<")
    else:
        print(">> 验证失败。 <<")
