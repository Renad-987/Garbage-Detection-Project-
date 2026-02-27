"""
سكربت كشف النفايات في الصور
الاستخدام:
    python detect_garbage.py --image garbage_dataset\images\test\4c11e54862ef0c82dbeeee632fd66d70.jpg
    python detect_garbage.py --image path/to/image.jpg --conf 0.5
"""

import argparse
import sys
import os

import torch
from PIL import Image

# مسار النموذج المدرّب (يُحدَّث بعد التدريب)
DEFAULT_WEIGHTS = os.path.join(
    os.path.dirname(__file__), "yolov5", "runs", "train", "garbage_model", "weights", "best.pt"
)


def detect(image_path, weights=DEFAULT_WEIGHTS, conf_threshold=0.25):
    """كشف النفايات في صورة واحدة"""
    if not os.path.exists(image_path):
        print(f"خطأ: الصورة غير موجودة: {image_path}")
        sys.exit(1)

    if not os.path.exists(weights):
        print(f"خطأ: النموذج غير موجود: {weights}")
        print("يرجى تدريب النموذج أولاً باستخدام أمر التدريب")
        sys.exit(1)

    # تحميل النموذج
    model = torch.hub.load(
        os.path.join(os.path.dirname(__file__), "yolov5"),
        "custom",
        path=weights,
        source="local",
    )
    model.conf = conf_threshold

    # تشغيل الكشف
    results = model(image_path)

    # تحليل النتائج
    detections = results.pandas().xyxy[0]
    garbage_count = len(detections)

    print("=" * 50)
    if garbage_count > 0:
        print(f"  تم اكتشاف نفايات! العدد: {garbage_count}")
        print("-" * 50)
        for i, det in detections.iterrows():
            confidence = det["confidence"] * 100
            print(f"  [{i+1}] نفايات - الثقة: {confidence:.1f}%")
    else:
        print("  لا توجد نفايات في هذه الصورة")
    print("=" * 50)

    # حفظ الصورة مع رسم المربعات
    save_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(save_dir, exist_ok=True)
    save_name = os.path.basename(image_path)
    save_path = os.path.join(save_dir, save_name)
    results.save(save_dir=save_dir)
    print(f"  الصورة محفوظة في: {save_path}")

    return garbage_count > 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="كشف النفايات في الصور")
    parser.add_argument("--image", required=True, help="مسار الصورة")
    parser.add_argument("--weights", default=DEFAULT_WEIGHTS, help="مسار أوزان النموذج")
    parser.add_argument("--conf", type=float, default=0.25, help="حد الثقة (0-1)")

    args = parser.parse_args()
    detect(args.image, args.weights, args.conf)
