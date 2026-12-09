# Quy tắc nhờ AI viết: TODO-5 (Bài 3, cấu trúc 50 điểm) · Nhom16

Người phụ trách: Dương Trí Dũng. Trợ lý AI: Claude Code. Hàm: `todo5_bai3_cau_truc` trong `src/kiem_cabin.py`.
Không dán ảnh mặt hay video vào AI; chỉ dùng tên cột và tọa độ giả.

## 1. Prompt (4 phần)

**Dữ liệu vào.** `dms/face_points.csv`, cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
Nạp sẵn trong `L["diem"][(clip, frame)]` là list các dòng của frame đó. 50 điểm mỗi frame, 30 fps.
`SKELETON` trong `src/cabin_chuan.py` cho dải `point_id` của từng skeleton.

**Quy tắc (chép từ guideline, không để AI đoán).** Với mỗi (clip, frame):
- `trung_point_id`: một `point_id` xuất hiện nhiều hơn 1 dòng;
- `thieu_skeleton`: mọi điểm của một skeleton không có dòng nào;
- `occ_va_out`: một điểm có `occluded=1` và `outside=1`;
- `dao_trai_phai`: trái/phải TÍNH THEO ẢNH. x trung bình của mattrai (14–21) phải nhỏ hơn matphai (22–29);
  longmaytrai (0–4) nhỏ hơn longmayphai (5–9). Ngược lại là lỗi.
Gộp frame liền nhau bằng `gop_frame()` để báo theo đoạn.

**Kết quả ra.** Gọi `flag("dms", clip, "a-b", quy_tac, "cao", "Bài 3", chi_tiet)`, ghi vào
`ket-qua/report_CAB-B01.csv` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`. Mã quy tắc đúng bảng `docs/ma-quy-tac.md`.

**Ràng buộc.** Chỉ thư viện chuẩn (`math`, `collections`, `csv`); không đọc ảnh/video; chỉ sửa trong hàm này;
không đổi `main()` và `nap_lo()`.

## 2. Thử trước khi tin

Chạy: `python ket-qua/thu_todo5.py` (dựng một frame 50 điểm hợp lệ rồi sửa từng chỗ, gọi thẳng `todo5_bai3_cau_truc`).

### 5 ca SAI cố ý, kỳ vọng đủ 5 cờ

| Ca | Cách làm sai | Cờ script ra |
|---|---|---|
| S1 | thêm dòng thứ hai cho Point ID 20 | `trung_point_id` (1) |
| S2 | xóa mọi điểm của skeleton `songmui` | `thieu_skeleton` (1) |
| S3 | điểm 33 có `occluded=1` và `outside=1` | `occ_va_out` (1) |
| S4 | lật x của mattrai/matphai (mắt trái nằm bên phải ảnh) | `dao_trai_phai` (1) |
| S5 | lật x của longmaytrai/longmayphai | `dao_trai_phai` (1) |

Kết quả: **5/5 ca ra đúng 1 cờ, đúng mã.**

### 5 ca ĐÚNG, kỳ vọng 0 cờ

| Ca | Tình huống hợp lệ | Cờ script ra |
|---|---|---|
| D1 | frame chuẩn, 50 điểm | 0 |
| D2 | điểm 33 chỉ `occluded=1` | 0 |
| D3 | điểm 33 chỉ `outside=1`, x/y rỗng | 0 |
| D4 | `songmui` thiếu 2/4 điểm (chưa mất cả skeleton) | 0 |
| D5 | mắt phải sát mắt trái nhưng đúng thứ tự trái < phải | 0 |

Kết quả: **5/5 ca ra 0 cờ.**

### Trên lô luyện CAB-L01 (`cham_report.py`)
3 lỗi bắt buộc của TODO-5 đều trúng, không có cờ nhầm bắt buộc:
`cab_9002` 160-190 (`dao_trai_phai`), `cab_9003` 40-49 (`trung_point_id`), `cab_9003` 300-310 (`occ_va_out`).

## 3. Chỗ phải sửa code AI viết

**Đã sửa thật sau khi chạy thử (phần (+) vị trí Bài 3):**
- `nhay_diem` bản đầu ra 12 cờ trên lô luyện: nhảy đi rồi nhảy về bị báo 2 lần, và đoạn đảo trái/phải bị báo thêm.
  Đã gộp "đi và về" thành một đoạn và bỏ qua frame đã bị `dao_trai_phai`; còn 2 cờ, vẫn trúng đáp án `cab_9001` frame 150.
- `thu_tu_doc` bản đầu ra 67 cờ lẻ (mỗi frame một cờ) trên lô B01; gộp theo đoạn bằng `gop_frame()` còn 1 cờ.

**Bẫy đã đưa vào prompt/code từ đầu (không phải lỗi sửa lại):**
- Không dùng `diem_dung_duoc()` cho `occ_va_out` và `thieu_skeleton`: hàm đó đã lọc bỏ điểm outside nên mất đúng điểm cần cờ.
- Điểm outside không có x phải bỏ khỏi x trung bình của `dao_trai_phai`.
- `thieu_skeleton` gộp đoạn theo (clip, skeleton), các mã khác theo clip.
