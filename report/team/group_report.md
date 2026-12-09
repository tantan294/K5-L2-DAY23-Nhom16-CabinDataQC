# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Thanh Tân (Nhom16)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Số liệu lấy từ `ket-qua/report_CAB-B01.csv` (70 cờ), sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` trên commit đã nộp.
Trên lô luyện CAB-L01 cùng script đạt precision bắt buộc 96,3%, recall bắt buộc 100% (26/26).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 354 dòng chia tập, 110 người, 15 ô ma trận | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame (+ events và 50 điểm mặt mỗi frame) | 21 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO, 1 632 dòng pose | 22 | 11 |
| **Tổng** | | **70** | **49** |

Quy tắc chạy: TODO-1 đến TODO-7 đầy đủ, cộng các quy tắc nâng cao MAR/kịch bản, OMS nâng cao và vị trí Bài 3.

## 2. Người xem gì
- Đã mở ảnh/video hoặc bảng hồ sơ: **39 dòng issue** trong `ket-qua/issue_list.csv`.
  Cách chọn: **tất cả 11 cờ OMS mức cao** + mẫu ở mỗi loại quy tắc còn lại (mỗi loại ít nhất 1 cờ),
  ưu tiên cờ mức cao và các loại hay báo nhầm (`ghe_tre_khong_tre`, `danh_tinh`).
  Cờ hồ sơ cùng một gốc (cùng phiếu C021, C026, C045; 3 ảnh synthetic) ghi một dòng đại diện và liệt kê đủ file.
  - DMS: 9 dòng (I-001 đến I-009), Trịnh Đức Hưng mở bằng `xem.py dms/ear`.
  - OMS: 18 dòng (I-010 đến I-027), Nguyễn Khải Hưng và Bùi Sỹ Tùng mở bằng `xem.py oms`, ảnh cắt trong `ket-qua/issue/`.
  - Hồ sơ: 12 dòng (I-028 đến I-039), Thanh Tân đối chiếu `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`.
- Trong số đã mở: **34 lỗi thật, 5 hợp lệ** -> precision ước lượng = **87%**.
  Mẫu này nghiêng về cờ mức cao nên precision thật của toàn report có thể thấp hơn; cờ mức thấp `ghe_tre_khong_tre` chỉ đúng 1/5.
- Mẫu kiểm tay ngoài cờ:
  - Hồ sơ: đọc toàn bộ 354 ô `ghi_chu` của manifest, thấy **2 lỗi lọt**: `cab_2078.mp4` có toạ độ "21.0131, 105.7768" không kèm chữ GPS, `cab_2276.mp4` có biển số "30A-512.34". Checker danh tính cơ bản không bắt hai dạng này.
  - DMS/OMS: chưa kiểm mẫu ngoài cờ có hệ thống; lỗi lọt ở hai phần này chưa ước lượng được.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - Danh tính dạng khác: toạ độ không có chữ GPS, biển số, tên viết thường (đã thấy 2 ca thật ở trên).
  - OMS: box lỏng hoặc lệch, người không có nhãn person ở ghế thường (script chỉ nghi ngờ khi có child_seat), mặt nạ dây tô thiếu một đoạn, `age` gán sai ngoài ghế lái.
  - DMS: sự kiện đúng loại nhưng lệch biên dưới 3 frame, nhãn `gaze` sai mà không có sự kiện phone, điểm Bài 3 lệch nhẹ nhưng vẫn đúng thứ tự trái/phải.
  - Phiếu: script chỉ kiểm trường trong bảng, không kiểm chữ ký hay phiên bản mẫu phiếu.
- Quy tắc còn báo nhầm nhiều:
  - `ghe_tre_khong_tre` (6 cờ, mức thấp): ghế trẻ em trống là hợp lệ, 4/5 cờ đã mở là hợp lệ (I-012, I-016, I-025, I-027). Giữ mức thấp, luôn mở ảnh.
  - `danh_tinh` cơ bản bắt chữ "GPS" kể cả "GPS tắt" (I-039). Sửa: chỉ cờ khi có cặp số toạ độ.
  - `lech_kich_ban` (2 cờ) là hệ quả của lỗi sự kiện khác (I-004, I-008); sửa lỗi gốc thì cờ tự hết.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold** — không gửi lô cho khách; làm lại nhãn và hồ sơ rồi chạy QC lại toàn lô.
- Lý do (dẫn mã issue):
  - Đồng ý: I-031 (P021 đã rút phiếu, 5 clip vẫn trong lô), I-032 (C026 thiếu tick `rut_lai`), I-033 (C045 do nhân viên tick), I-030 (phiếu sai người), I-028 và I-029 (clip thật không có phiếu). Đây là lỗi pháp lý, không thể Release.
  - Danh tính: I-037 (tên thật trong tên file), I-038 (toạ độ GPS), cộng 2 ca lọt `cab_2078.mp4`, `cab_2276.mp4`.
  - Chia tập: I-034 (synthetic trong test), I-035 (P002 ở cả train và test) làm sai số đo của team model.
  - Nhãn: 23 lỗi thật DMS/OMS cần sửa (I-001 đến I-027 trừ 4 dòng hợp lệ), ví dụ I-003 (sửa điểm Bài 3 do lóa kính), I-011 (người lớn gán `child` ở ghế lái), I-018 (mặt nạ phủ tay), I-022 (thiếu pose).
  - Phủ dữ liệu: I-036 (ô `khau_trang × nang_gat` = 0 clip), 2 ô khác dưới mục tiêu 10.
- Việc phải xong trước khi gửi khách:
  1. Xoá 5 clip của P021 cùng nhãn, ghi log và báo team model (I-031).
  2. Tạm giữ clip của P026, P045, P035, P039 và `cab_2094.mp4` cho tới khi có phiếu hợp lệ (I-028 đến I-033).
  3. Đổi tên `Nguyen_Van_An_ngap.mp4`, xoá toạ độ và biển số trong `ghi_chu` (I-037, I-038, `cab_2078`, `cab_2276`).
  4. Chuyển 3 ảnh synthetic về train, đưa mọi clip của P002 về một tập (I-034, I-035).
  5. Sửa nhãn và điểm theo cột `viec_can_lam` của I-001 đến I-027.
  6. Lên kế hoạch thu thêm clip khẩu trang cho các ô `nang_gat`, `dem_ir`, `ham` (I-036).
  7. Chạy lại `kiem_cabin.py` trên lô đã sửa, mở lại mẫu, rồi mới quyết Release.
