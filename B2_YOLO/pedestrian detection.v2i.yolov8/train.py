from ultralytics import YOLO

if __name__ == '__main__':
    # 加载 YOLOv8n 预训练模型（首次运行会自动下载）
    model = YOLO("yolov8n.pt")
    
    # 开始训练
    model.train(
        data="/home/lune/zhize-training-2026/B2_YOLO/pedestrian detection.v2i.yolov8/data.yaml", # 绝对路径
        epochs=10,
        imgsz=640,
        batch=8,
        device="cpu", # 先用 CPU 跑通，如果你有 NVIDIA 显卡，可以改成 device=0
        project="/home/lune/zhize-training-2026/B2_YOLO/pedestrian detection.v2i.yolov8",
        name="train_result"
    )