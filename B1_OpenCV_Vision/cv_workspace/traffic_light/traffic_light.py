import cv2
import numpy as np

# 1. 读取图片（请准备一张有红绿灯的测试图，改名放在同目录下）
img = cv2.imread("traffic_light.png")
if img is None:
    print("图片读取失败，请检查路径！")
    exit()

# 2. 转 HSV 颜色空间
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# 3. 定义红色的两个 HSV 范围
lower_red1 = np.array([0, 43, 46])
upper_red1 = np.array([10, 255, 255])
lower_red2 = np.array([170, 43, 46])
upper_red2 = np.array([179, 255, 255])

# 4. 提取两个红色掩膜并合并
mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
red_mask = cv2.bitwise_or(mask1, mask2)

# 5. 形态学处理：去噪 + 补洞
kernel = np.ones((5, 5), np.uint8)
mask_open = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)    # 开运算去小白点
mask_clean = cv2.morphologyEx(mask_open, cv2.MORPH_CLOSE, kernel) # 闭运算填黑窟窿

# =========================================
# 下面是目前写到的进度，后续还要加轮廓提取和筛选
# =========================================

# 先把中间结果存下来看看效果
cv2.imwrite("red_mask_debug.jpg", mask_clean)
print("预处理完成，请查看 red_mask_debug.jpg")

# =========================================
# 第 4 & 5 步：轮廓提取与几何特征筛选
# =========================================
# 在干净的掩膜上寻找所有轮廓
contours, hierarchy = cv2.findContours(mask_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print(f"初步找到 {len(contours)} 个候选轮廓")

for cnt in contours:
    # 1. 计算轮廓面积
    area = cv2.contourArea(cnt)
    
    # 2. 根据面积进行第一轮筛选：过滤掉太小或太大的区域
    if area < 100 or area > 10000:
        continue
    
    # 3. 计算外接矩形的长宽比，进行第二轮筛选
    x, y, w, h = cv2.boundingRect(cnt)
    aspect_ratio = w / float(h)
    
    # 4. 筛选出长宽比接近1（正方形/圆形）的轮廓
    if 0.75 < aspect_ratio < 1.33:
        # 如果通过所有筛选，画框并标记
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        print(f"找到目标: 坐标({x},{y}), 宽高({w},{h}), 面积({area})")

# 保存最终结果
cv2.imwrite("traffic_light_result.jpg", img)
print("处理完成，请查看 traffic_light_result.jpg")