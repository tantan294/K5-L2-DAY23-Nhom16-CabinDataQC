"""mat_na.py — tiện ích mặt nạ dây an toàn (Bài 2) và OMS nâng cao cho TODO-6.

Tách khỏi kiem_cabin.py để merge không đụng code của bạn khác.
"""
import numpy as np
from PIL import Image, ImageDraw


def ve_mat_na(ann, rong, cao):
    """Polygon(s) của annotation COCO -> mảng bool (cao, rong). Hỗ trợ mặt nạ nhiều mảnh."""
    anh = Image.new("L", (rong, cao), 0)
    dr = ImageDraw.Draw(anh)
    for poly in ann.get("segmentation") or []:
        if len(poly) >= 6:
            dr.polygon([float(v) for v in poly], fill=1)
    return np.array(anh, dtype=bool)


def diem_nhin_thay(dong):
    """Dòng pose_points.csv -> (x, y) nếu Visible (có toạ độ, không occluded, không outside), ngược lại None."""
    if dong is None or dong["x"] == "" or dong["y"] == "":
        return None
    if dong["occluded"] == "1" or dong["outside"] == "1":
        return None
    return float(dong["x"]), float(dong["y"])


def trong_mat_na(mask, diem):
    x, y = int(round(diem[0])), int(round(diem[1]))
    return 0 <= y < mask.shape[0] and 0 <= x < mask.shape[1] and bool(mask[y, x])


def ghe_theo_diem(vung_ghe, diem):
    """Ghế có vùng [x1,y1,x2,y2] chứa điểm; None nếu không rơi vào ghế nào."""
    for ghe, (x1, y1, x2, y2) in vung_ghe.items():
        if x1 <= diem[0] <= x2 and y1 <= diem[1] <= y2:
            return ghe
    return None
