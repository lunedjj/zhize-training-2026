from ultralytics import YOLO

# 1. 加载你训练出来的模型
model = YOLO("runs/detect/train/weights/best.pt")

# 2. 挑一张验证集里的图片
img_path = "valid/images/set00_set06-occ_65_jpg.rf.3e3a9f1f4010d1143979260703195772.jpg"

# 3. 开始推理并保存
results = model.predict(
    source=img_path,
     save=True,
     project="/home/lune/zhize-training-2026/B2_YOLO/pedestrian detection.v2i.yolov8",
     name="predict_result"
     )