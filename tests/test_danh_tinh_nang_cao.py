"""Ca thử cho quy tắc danh tính nâng cao (tuychon_danh_tinh_nang_cao): 5 dòng SAI phải ra đủ 5 cờ, 5 dòng ĐÚNG ra 0 cờ.

Chạy: python tests/test_danh_tinh_nang_cao.py
Dữ liệu là tên và toạ độ bịa, đã giả danh hoá; không lấy từ người thật.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

SAI = [  # (file, ghi_chu, mã quy tắc phải ra)
    ("pham.van.minh_dms01.mp4", "", "danh_tinh_ten_nang_cao"),
    ("cab_x002.mp4", "bãi thử 10.7712, 106.6981", "danh_tinh_gps_nang_cao"),
    ("cab_x003.mp4", "toạ độ -33.8688,151.2093", "danh_tinh_gps_nang_cao"),
    ("cab_x004.mp4", "xe 51G-123.45 đỗ sân sau", "danh_tinh_bien_so"),
    ("cab_x005.mp4", "biển 29A1-23456", "danh_tinh_bien_so"),
]
DUNG = [  # không được ra cờ nào ở cả checker cơ bản lẫn nâng cao
    ("cab_y001.mp4", "GPS tắt khi thu"),
    ("cab_y002.mp4", "tốc độ 12.5 km/h, nhiệt độ 31.2"),
    ("cab_y003.mp4", "đã đồng ý miệng"),
    ("hoang_hon_dms04.mp4", "quay lúc hoàng hôn"),
    ("cab_y005.mp4", "phiên bản v2.10.3, ca 2026-12-01"),
]


def chay(file, ghi_chu):
    qc.FLAGS.clear()
    L = {"manifest": [{"file": file, "ghi_chu": ghi_chu}]}
    qc.hoso_danh_tinh_co_ban(L)
    qc.tuychon_danh_tinh_nang_cao(L)
    return [f["quy_tac"] for f in qc.FLAGS]


class DanhTinhNangCao(unittest.TestCase):
    def test_5_dong_sai_ra_du_5_co(self):
        for file, gc, ma in SAI:
            with self.subTest(file=file):
                self.assertIn(ma, chay(file, gc))

    def test_5_dong_dung_ra_0_co(self):
        for file, gc in DUNG:
            with self.subTest(file=file):
                self.assertEqual(chay(file, gc), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
