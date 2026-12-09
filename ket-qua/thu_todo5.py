import sys
sys.path.insert(0, "src")
from collections import defaultdict
import kiem_cabin as K
from cabin_chuan import SKELETON

def frame_chuan(dx=0):
    """Khuôn mặt hợp lệ: mỗi skeleton x tăng dần; trái ảnh < phải ảnh."""
    base = {"longmaytrai": 500, "longmayphai": 600, "songmui": 560, "mattrai": 520, "matphai": 590,
            "moingoai": 540, "moitrong": 545}
    rows = []
    for sk, pts in SKELETON.items():
        for i, p in enumerate(pts):
            rows.append(dict(clip="c", frame="0", group="G", skeleton=sk, point_id=str(p),
                             x=str(base[sk] + i * 3 + dx), y="300", occluded="0", outside="0"))
    return rows

def chay(rows):
    K.FLAGS.clear()
    L = {"diem": defaultdict(list)}
    for r in rows:
        L["diem"][(r["clip"], int(r["frame"]))].append(r)
    K.todo5_bai3_cau_truc(L)
    return sorted({f["quy_tac"] for f in K.FLAGS}), len(K.FLAGS)

def sua(rows, fn):
    rows = [dict(r) for r in rows]
    return fn(rows)

sai = {
 "S1 Point ID 20 lặp":            lambda r: r + [dict(r[20], x="999")],
 "S2 mất cả skeleton songmui":    lambda r: [x for x in r if x["skeleton"] != "songmui"],
 "S3 điểm 33 occluded+outside":   lambda r: [dict(x, occluded="1", outside="1") if x["point_id"] == "33" else x for x in r],
 "S4 đảo mattrai/matphai":        lambda r: [dict(x, x=str(1200 - float(x["x"]))) if x["skeleton"] in ("mattrai", "matphai") else x for x in r],
 "S5 đảo longmaytrai/phai":       lambda r: [dict(x, x=str(1200 - float(x["x"]))) if x["skeleton"] in ("longmaytrai", "longmayphai") else x for x in r],
}
dung = {
 "D1 frame chuẩn":                lambda r: r,
 "D2 chỉ occluded=1":             lambda r: [dict(x, occluded="1") if x["point_id"] == "33" else x for x in r],
 "D3 chỉ outside=1 (x rỗng)":     lambda r: [dict(x, outside="1", x="", y="") if x["point_id"] == "33" else x for x in r],
 "D4 skeleton thiếu 2/4 điểm":    lambda r: [x for x in r if x["point_id"] not in ("10", "11")],
 "D5 hai mắt sát nhau nhưng đúng thứ tự": lambda r: [dict(x, x=str(float(x["x"]) - (60 if x["skeleton"] == "matphai" else 0))) if x["skeleton"] in ("matphai",) else x for x in r],
}
b = frame_chuan()
for ten, fn in sai.items():
    print("SAI ", ten, "->", chay(fn(b)))
for ten, fn in dung.items():
    print("DUNG", ten, "->", chay(fn(b)))
