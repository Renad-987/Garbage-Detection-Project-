"""
تجهيز مجموعة بيانات فئة GARBAGE فقط من مجموعة بيانات التلوث البصري
- تصفية التسميات لفئة GARBAGE (class_id=3) فقط
- تغيير class_id من 3 إلى 0 (فئة واحدة)
- نسخ الصور المقابلة فقط
"""

import os
import shutil

# المسارات
BASE_DIR = r"c:\work\Visual_Pollution_Detection"
SRC_LABELS_TRAIN = os.path.join(BASE_DIR, "Training_and_Testing_last", "labels", "train")
SRC_LABELS_TEST = os.path.join(BASE_DIR, "Training_and_Testing_last", "labels", "test")
SRC_IMAGES_TRAIN = os.path.join(BASE_DIR, "Training_and_Testing_last", "images", "train")
SRC_IMAGES_TEST = os.path.join(BASE_DIR, "Training_and_Testing_last", "images", "test")

DST_DIR = os.path.join(BASE_DIR, "garbage_dataset")
DST_LABELS_TRAIN = os.path.join(DST_DIR, "labels", "train")
DST_LABELS_TEST = os.path.join(DST_DIR, "labels", "test")
DST_IMAGES_TRAIN = os.path.join(DST_DIR, "images", "train")
DST_IMAGES_TEST = os.path.join(DST_DIR, "images", "test")

GARBAGE_CLASS_ID = 3  # class_id الأصلي لفئة GARBAGE


def process_split(src_labels, src_images, dst_labels, dst_images):
    """تصفية التسميات ونسخ الصور لقسم واحد (train أو test)"""
    os.makedirs(dst_labels, exist_ok=True)
    os.makedirs(dst_images, exist_ok=True)

    total_files = 0
    files_with_garbage = 0
    total_garbage_boxes = 0

    for label_file in os.listdir(src_labels):
        if not label_file.endswith(".txt"):
            continue
        total_files += 1

        src_path = os.path.join(src_labels, label_file)
        with open(src_path, "r") as f:
            lines = f.readlines()

        # استخراج أسطر GARBAGE فقط وتغيير class_id إلى 0
        garbage_lines = []
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 5 and int(parts[0]) == GARBAGE_CLASS_ID:
                parts[0] = "0"  # تغيير class_id إلى 0
                garbage_lines.append(" ".join(parts) + "\n")

        if garbage_lines:
            files_with_garbage += 1
            total_garbage_boxes += len(garbage_lines)

            # حفظ ملف التسميات الجديد
            dst_label_path = os.path.join(dst_labels, label_file)
            with open(dst_label_path, "w") as f:
                f.writelines(garbage_lines)

            # نسخ الصورة المقابلة
            img_name = label_file.replace(".txt", ".jpg")
            src_img = os.path.join(src_images, img_name)
            dst_img = os.path.join(dst_images, img_name)
            if os.path.exists(src_img):
                shutil.copy2(src_img, dst_img)
            else:
                print(f"  تحذير: الصورة غير موجودة: {img_name}")

    return total_files, files_with_garbage, total_garbage_boxes


if __name__ == "__main__":
    # حذف المجلد القديم إن وجد
    if os.path.exists(DST_DIR):
        shutil.rmtree(DST_DIR)

    print("=" * 50)
    print("تجهيز مجموعة بيانات GARBAGE")
    print("=" * 50)

    print("\n--- معالجة بيانات التدريب ---")
    total, with_garbage, boxes = process_split(
        SRC_LABELS_TRAIN, SRC_IMAGES_TRAIN, DST_LABELS_TRAIN, DST_IMAGES_TRAIN
    )
    print(f"  إجمالي الملفات: {total}")
    print(f"  ملفات تحتوي GARBAGE: {with_garbage}")
    print(f"  إجمالي مربعات GARBAGE: {boxes}")

    print("\n--- معالجة بيانات الاختبار ---")
    total, with_garbage, boxes = process_split(
        SRC_LABELS_TEST, SRC_IMAGES_TEST, DST_LABELS_TEST, DST_IMAGES_TEST
    )
    print(f"  إجمالي الملفات: {total}")
    print(f"  ملفات تحتوي GARBAGE: {with_garbage}")
    print(f"  إجمالي مربعات GARBAGE: {boxes}")

    print("\n" + "=" * 50)
    print("تم بنجاح! البيانات في:", DST_DIR)
