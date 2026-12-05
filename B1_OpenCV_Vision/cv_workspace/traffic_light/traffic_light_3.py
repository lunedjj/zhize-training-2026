import cv2
import numpy as np

# 1. 读取图片
img = cv2.imread("traffic_light_2.png")
if img is None:
    print("图片读取失败，请检查路径或文件名！")
    exit()

output_img = img.copy()
h_img, w_img = img.shape[:2]  # 获取图像的高度和宽度

# 2. 转 HSV 颜色空间
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# =========================================
# 第一步：分别生成红、黄、绿的颜色掩膜 (Mask)
# =========================================
# 红色（跨边界，需要两段合并）
mask_red1 = cv2.inRange(hsv, np.array([0, 70, 150]), np.array([10, 255, 255]))
mask_red2 = cv2.inRange(hsv, np.array([170, 70, 150]), np.array([179, 255, 255]))
mask_red = cv2.bitwise_or(mask_red1, mask_red2)

# 黄色
mask_yellow = cv2.inRange(hsv, np.array([15, 70, 150]), np.array([40, 255, 255]))

# 绿色
mask_green = cv2.inRange(hsv, np.array([40, 70, 150]), np.array([90, 255, 255]))

# 打包成一个列表，方便外层循环挨个处理
# 格式：(颜色名称, 掩膜图, 画框颜色)
color_masks = [
    ("Red", mask_red, (0, 0, 255)),
    ("Yellow", mask_yellow, (0, 255, 255)),
    ("Green", mask_green, (0, 255, 0))
]

# 初始化状态字典，记录灯是否亮起
'''light_status = {"Red": False, "Yellow": False, "Green": False}'''
# 把当前找到的面积存进去（如果有多个，存最大的那个）
light_areas = {"Red": 0, "Yellow": 0, "Green": 0}

# =========================================
# 第二步：遍历颜色，找轮廓，多重几何特征过滤
# =========================================
for color_name, mask, box_color in color_masks:
    # 1. 形态学处理：去噪点 + 补黑洞
    kernel = np.ones((5, 5), np.uint8)
    mask_open = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask_clean = cv2.morphologyEx(mask_open, cv2.MORPH_CLOSE, kernel)
    
    # 2. 找轮廓
    contours, _ = cv2.findContours(mask_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # 过滤 1：面积太小（噪点）
        if area < 100:
            continue
            
        # 获取外接矩形
        x, y, w, h = cv2.boundingRect(cnt)
        if h == 0: 
            continue # 防止除零报错
            
        # 过滤 2：位置先验（红绿灯通常在画面上半部分，如果在画面极下方，大概率是车尾灯或地面反光）
        # 这里设定：如果目标框的顶部在画面高度的 80% 以下，直接忽略
        if y > h_img * 0.8:
            continue
            
        # 过滤 3：长宽比（红绿灯通常接近正方形/圆形）
        aspect_ratio = float(w) / h
        if not (0.75 <= aspect_ratio <= 1.33):
            continue
            
        # 过滤 4：圆形度（边缘规整的才要，专治形状不规则的树叶）
        perimeter = cv2.arcLength(cnt, True)
        if perimeter == 0:
            continue
        circularity = 4 * np.pi * (area / (perimeter * perimeter))
        
        if circularity > 0.6:  # 树叶的圆形度很低，这里把门槛设在 0.6
            # 如果全部通过，说明这是一个合格的交通灯！
            '''light_status[color_name] = True'''
            # 把当前找到的面积存进去（如果有多个，存最大的那个）
            light_areas[color_name] = max(light_areas[color_name], area)
 
            
            # 在图上画框
            cv2.rectangle(output_img, (x, y), (x + w, y + h), box_color, 2)
            # 在框上方写文字
            cv2.putText(output_img, color_name, (x, y - 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 2)
            print(f"✅ 检测到 {color_name} 灯，坐标({x},{y})，面积({area:.0f})，圆形度({circularity:.2f})")

# =========================================
# 第三步：输出最终状态并保存结果
# =========================================
'''print("\n--- 🚦 最终检测结果 ---")
if light_status["Red"]:
    print("🔴 当前状态：红灯亮！")
elif light_status["Yellow"]:
    print("🟡 当前状态：黄灯亮！")
elif light_status["Green"]:
    print("🟢 当前状态：绿灯亮！")
else:
    print("⚫ 当前状态：没有检测到亮起的交通灯。")'''


# =========================================
# 新的判断逻辑：谁面积大，谁就是真灯
# =========================================
print("\n--- 🚦 最终检测结果 ---")

# 找出面积最大的颜色
max_color = max(light_areas, key=light_areas.get)
max_area = light_areas[max_color]

if max_area > 0:
    if max_color == "Red":
        print(f"🔴 当前状态：红灯亮！(面积最大: {max_area:.0f})")
    elif max_color == "Yellow":
        print(f"🟡 当前状态：黄灯亮！(面积最大: {max_area:.0f})")
    elif max_color == "Green":
        print(f"🟢 当前状态：绿灯亮！(面积最大: {max_area:.0f})")
else:
    print("⚫ 当前状态：没有检测到交通灯。")


cv2.imwrite("traffic_light_result_3.jpg", output_img)
print("\n处理完成，请查看 traffic_light_result_3.jpg")