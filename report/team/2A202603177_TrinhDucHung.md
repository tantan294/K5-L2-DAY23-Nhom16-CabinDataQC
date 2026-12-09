# Báo cáo cá nhân · Day 23

- **MSSV**: 2A202603177
- **Họ và tên**: Trịnh Đức Hưng
- **Tên nhóm**: Nhom16 · L2

## Phần việc và bằng chứng

### 1. Triển khai script QC phần DMS (`src/kiem_cabin.py`, nhánh `todo3-4`)
Chỉ viết bên trong 3 hàm được phân công (không sửa `main()`, `nap_lo()` hay dữ liệu đầu vào):

- **TODO-3 (`todo3_dms_su_kien_vs_frame`)**:
  - `gia_tri_khong_hop_le`: kiểm tra nhãn từng frame ngoài `GIA_TRI` và tên sự kiện ngoài `SU_KIEN`.
  - `chong_lan`: phát hiện hai sự kiện cùng loại chồng nhau trong cùng clip.
  - `su_kien_vs_frame`: sự kiện `eyes_closed` không được chứa frame `eye=open`; sự kiện `yawn`/`phone` phải có ít nhất 50% số frame đúng nhãn (`mouth=yawn` / `gaze=phone`). Bỏ qua các sự kiện đã lỗi `end < start`, `su_kien_qua_ngan` hoặc `chong_lan` để tránh cờ nhầm dây chuyền.
  - `frame_thieu_su_kien`: dùng `runs()` bắt đoạn liên tiếp `eye=closed` ≥ 16 frame, `mouth=yawn` ≥ 30 frame, `gaze=phone` ≥ 30 frame không có sự kiện cùng loại phủ ≥ 50%.
- **TODO-4 (`todo4_dms_ear`)**:
  - `ear_vs_nhan`: tính EAR từng mắt (`mattrai`, `matphai`) bằng `ear_mat()`, lấy **trung vị EAR ở các frame `eye=open` của chính clip đó** làm mức mở, cờ đoạn ≥ 5 frame `eye=open` mà EAR < 45% mức mở (xét riêng từng mắt rồi gộp đoạn chồng nhau để tránh cờ trùng).
- **Điểm cộng (`tuychon_dms_mar_kich_ban`)**:
  - `mar_vs_nhan`: dùng `mar()` (môi trong 42/46, 44/48), cờ đoạn ≥ 10 frame có `MAR >= 0.55` khi `mouth` khác `yawn`/`occluded`.
  - `lech_kich_ban`: đối chiếu số sự kiện hợp lệ đã gán trong `events.csv` với cột `su_kien_ky_vong` trong `kich_ban.csv` (cờ cấp clip, `vi_tri=""`).

**Bằng chứng kiểm thử trên lô luyện (`luyen/CAB-L01`)**:
- `python -m unittest discover -s tests`: **8/8 OK**.
- `cham_report.py` trên `luyen/CAB-L01`: bắt **3/3 (100%)** lỗi thuộc TODO-3/4 (`cab_9001` `56-213` `ngap_lech`, `cab_9002` `80-123` `nham_khong_su_kien`, `cab_9004` `142-159` `nhan_mat_sai`), **0 cờ nhầm bắt buộc** (tránh được bẫy đeo kính `CAB-L01-005` ở `cab_9002`). Precision bắt buộc tăng từ `26.7%` lên `33.3%`, recall tăng từ `30.8%` (`8/26`) lên `42.3%` (`11/26`) trước khi gộp nhánh các thành viên khác.

### 2. Kiểm chéo phần việc của Thanh Tân (nhánh `todo1-2`)
- Đã kiểm tra diff và chạy chấm branch `origin/todo1-2` (commit `c8b425b`) trên cả `CAB-L01` (precision `94.1%`, recall `61.5%`, `16/26`, đạt 100% lỗi hồ sơ bắt buộc) và `CAB-B01`.
- Đã phản hồi 3 góp ý: xử lý cờ nhầm `"GPS tắt"` (`cab_2019.mp4`) + bổ sung `tuychon_danh_tinh_nang_cao`, `.strip()` cho `nguoi_tick`/`trang_thai`, và điền đủ URL fork + MSSV trong `TEAM.md`.

### 3. Kết quả soi ảnh và xác nhận cờ DMS trên lô chấm (`lo/CAB-B01`)
Đã chạy script trên `lo/CAB-B01` (13 cờ DMS), xuất ảnh/biểu đồ bằng `src/xem.py`, lưu 8 ảnh bằng chứng vào `ket-qua/issue/` và ghi 9 dòng DMS chuẩn mẫu vào `ket-qua/issue_list.csv` (`I-DMS-01` → `I-DMS-09`):

| Mã tạm | Clip | Vị trí | Quy tắc | Bằng chứng | Nhận xét khi mở ảnh | Quyết định & Việc cần làm |
| --- | --- | --- | --- | --- | --- | --- |
| `I-DMS-01` | `cab_1001` | `286-348` *(và `226-288`)* | `su_kien_vs_frame` / `frame_thieu_su_kien` | `ket-qua/issue/cab_1001_ear.png` | Miệng há to ngáp thật ở `226-288` (MAR ~1,0), nhưng sự kiện `yawn` dòng 3 đặt lệch sang `286-348` lúc miệng đã ngậm. | `loi_that` — dời sự kiện `yawn` dòng 3 từ `286-348` về `226-288`. |
| `I-DMS-02` | `cab_1002` | `120-269` | `end_nho_hon_start` | `dms/events.csv · dòng 4 · start=269, end=120` | Sự kiện `phone` gõ đảo `start > end`. | `loi_that` — đổi lại `start=120, end=269`. |
| `I-DMS-03` | `cab_1003` | `154-171` | `ear_vs_nhan` | `ket-qua/issue/cab_1003_f160.png` | Có đốm lóa trắng trên tròng kính trái; **cả hai mắt vẫn mở rõ** (`eye=open` đúng), chỉ landmark `mattrai` (14–21) bị bẹp ngang (EAR trái tụt ~0,04, mắt phải ~0,22). | `loi_that` — đặt lại landmark `mattrai` 14–21 (Bài 3); **giữ nguyên `eye=open`**. |
| `I-DMS-04` | `cab_1003` | `230-277` | `frame_thieu_su_kien` | `ket-qua/issue/cab_1003_f250.png` | Hai mắt nhắm hẳn 48 frame (>0,5 s) nhưng thiếu sự kiện `eyes_closed` (đồng thời gây `lech_kich_ban` DMS-03). | `loi_that` — thêm sự kiện `eyes_closed` đoạn `230-277`. |
| `I-DMS-05` | `cab_1004` | `92-109` | `ear_vs_nhan` / `su_kien_vs_frame` | `ket-qua/issue/cab_1004_f100.png` | Hai mắt nhắm thật hoàn toàn, landmark bám đúng mí nhắm (EAR ~0,02), nhưng nhãn ghi `eye=open`. | `loi_that` — sửa nhãn frame thành `eye=closed` đoạn `92-109`. |
| `I-DMS-06` | `cab_1004` | `300-304` | `gia_tri_khong_hop_le` | `ket-qua/issue/cab_1004_f302.png` | Cột `gaze` bị để trống 5 frame, trên ảnh người nhìn thẳng phía trước (khớp `gaze=road` ở f299 và f305). | `loi_that` — điền lại `gaze=road` đoạn `300-304`. |
| `I-DMS-07` | `cab_1005` | `141-146` | `su_kien_qua_ngan` | `ket-qua/issue/cab_1005_f143.png` | Chỉ là một lần chớp mắt 6 frame (0,2 s < ngưỡng 0,5 s = 16 frame). | `loi_that` — xóa sự kiện `eyes_closed` dòng 8 (`141-146`). |
| `I-DMS-08` | `cab_1007` | `156-185` | `chong_lan` | `ket-qua/issue/cab_1007_ear.png` | Chỉ có 1 đợt nhắm mắt thật `150-185`, nhưng có 2 sự kiện `eyes_closed` chồng nhau (dòng 9 `150-185` đúng; dòng 10 `156-194` dư và tràn sang lúc mở mắt). | `loi_that` — xóa sự kiện `eyes_closed` dòng 10 (`156-194`). |
| `I-DMS-09` | `cab_1008` | `125-175` | `mar_vs_nhan` *(+)* | `ket-qua/issue/cab_1008_f150.png` | Miệng há rất rộng (MAR ~1,0 liên tục 51 frame, `eye=half`), nhãn ghi xen kẽ `closed`/`talk` và thiếu sự kiện `yawn`. | `loi_that` — sửa `mouth=yawn` đoạn `125-175` và thêm sự kiện `yawn`. |

## Điều rút ra

- **Cờ máy chỉ là câu hỏi — cùng một mã quy tắc nhưng cách sửa hoàn toàn khác nhau**:
  Trên `lo/CAB-B01`, cả `I-DMS-03` (`cab_1003` `154-171`) và `I-DMS-05` (`cab_1004` `92-109`) đều bị gắn cùng cờ `ear_vs_nhan`. Nếu sửa hàng loạt theo script mà không mở ảnh, ta sẽ sửa sai `eye=closed` cho `cab_1003`. Khi mở `ket-qua/issue/cab_1003_f160.png`, ta thấy rõ **mắt người lái vẫn mở**, nguyên nhân chỉ là đốm lóa kính làm landmark `mattrai` (14–21) bị bẹp xuống một đường thẳng, nên phải **sửa landmark Bài 3 và giữ nguyên nhãn `eye=open`**; trái lại, trên `ket-qua/issue/cab_1004_f100.png`, hai mắt thực sự nhắm hẳn nên phải **sửa nhãn frame thành `eye=closed`**.
- **Hiệu chỉnh ngưỡng theo từng clip và kiểm soát giới hạn bỏ lọt**:
  Dùng ngưỡng EAR cố định (ví dụ `0,20`) sẽ cờ nhầm toàn bộ clip người đeo kính (`cab_9002`, `cab_1003` có EAR khi mở chỉ ~`0,21`); dùng trung vị EAR ở các frame `eye=open` của chính clip đó và xét riêng từng mắt giúp vừa tránh cờ nhầm người đeo kính, vừa bắt được lỗi lóa kính một bên mắt. Tương tự, với `mar_vs_nhan`, ngưỡng `MAR >= 0,55` liên tục ≥ 10 frame phân tách tốt giữa nói chuyện (`cab_1005`, MAR ≤ `0,30`) và ngáp bị bỏ sót (`cab_1008`, MAR ~`1,0`), nhưng vẫn có thể bỏ lọt trường hợp ngáp bị che miệng (`mouth=occluded`, không có landmark môi) — những ca này chỉ phát hiện được khi kiểm tay trên video.
