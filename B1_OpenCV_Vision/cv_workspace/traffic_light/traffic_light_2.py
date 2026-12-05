import cv2
import numpy as np

# 1. 读取图片
img = cv2.imread("traffic_light.png")
if img is None:
    print("图片读取失败，请检查路径或文件名！")
    exit()

output_img = img.copy()

# 2. 转 HSV 颜色空间
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# =========================================
# 第一步：分别生成红、黄、绿的颜色掩膜 (Mask)
# =========================================

# 红色（跨边界，需要两个范围合并），提取掩膜
mask_red1 = cv2.inRange(hsv, np.array([0, 70, 150]), np.array([10, 255, 255]))
mask_red2 = cv2.inRange(hsv, np.array([170, 70, 150]), np.array([179, 255, 255]))
mask_red = cv2.bitwise_or(mask_red1, mask_red2)
#mask_red = mask_red1 + mask_red2

# 黄色，提取掩膜
mask_yellow = cv2.inRange(hsv, np.array([15, 70, 150]), np.array([40, 255, 255]))

# 绿色，提取掩膜
mask_green = cv2.inRange(hsv, np.array([40, 70, 150]), np.array([90, 255, 255]))

# 打包成一个列表，方便外层循环挨个处理
# 格式：(颜色名称, 掩膜图, 画框颜色)
color_masks = [
    ("Red", mask_red, (0, 0, 255)),
    ("Yellow", mask_yellow, (0, 255, 255)),
    ("Green", mask_green, (0, 255, 0))
]

# =========================================
# 第二步：遍历颜色，找轮廓，过滤并画框
# =========================================

for color_name, mask, box_color in color_masks:
    # 形态学处理：去噪点 + 补黑洞
    kernel = np.ones((5, 5), np.uint8)
    mask_open = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask_clean = cv2.morphologyEx(mask_open, cv2.MORPH_CLOSE, kernel)
    
    # 找轮廓
    contours, _ = cv2.findContours(mask_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # 过滤太小的噪点
        if area < 100:
            continue
            
        # 获取外接矩形并计算长宽比
        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = float(w) / h
        
        # 过滤长宽比太扁的（近似正方形/圆形才要）
        if 0.75 <= aspect_ratio <= 1.33:
            # 在图上画框（颜色取决于当前循环的颜色）
            cv2.rectangle(output_img, (x, y), (x + w, y + h), box_color, 2)
            
            # 在框上方写文字
            cv2.putText(output_img, color_name, (x, y - 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 2)
            
            print(f"检测到 {color_name} 灯，坐标({x},{y})，面积({area})")
    
    
# =========================================
# 第三步：保存结果
# =========================================
cv2.imwrite("traffic_light_result_2.png", output_img)
print("处理完成，请查看 traffic_light_result_2.png")