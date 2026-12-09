# Báo cáo cá nhân · Day 23

- **MSSV**: 2A202603341
- **Họ và tên**: Dương Trí Dũng
- **Tên nhóm**: Nhom16 · L2

## Phần việc và bằng chứng

### 1. TODO-5 `todo5_bai3_cau_truc` (nhánh `todo5`, `src/kiem_cabin.py`)
Chỉ viết bên trong hàm được phân công, không sửa `main()` hay `nap_lo()`. Duyệt `L["diem"]` theo từng `(clip, frame)`, gộp đoạn bằng `gop_frame()`:
- `trung_point_id`: một `point_id` xuất hiện nhiều hơn 1 dòng trong frame.
- `thieu_skeleton`: mọi điểm của một skeleton không có dòng nào (gộp theo clip + skeleton).
- `occ_va_out`: điểm có `occluded=1` và `outside=1`.
- `dao_trai_phai`: x trung bình mattrai (14–21) >= matphai (22–29), hoặc longmaytrai (0–4) >= longmayphai (5–9); trái/phải tính theo ảnh.

### 2. (+) `tuychon_bai3_vi_tri`
- `diem_ngoai_hop`: điểm không Outside nhưng nằm ngoài hộp mặt `face_x1..face_y2` của `frames.csv`.
- `nhay_diem`: tâm từng skeleton (chỉ điểm có ở cả hai frame) dịch > 10% bề rộng mặt giữa hai frame liền nhau; nhảy đi rồi nhảy về gộp một đoạn, bỏ qua frame đã bị `dao_trai_phai`.
- `thu_tu_doc`: mắt < mũi < miệng theo y, mức `thap`, gộp theo đoạn.

### 3. `ket-qua/prompt_ai.md`
Prompt 4 phần, 5 ca sai ra đủ 5 cờ, 5 ca đúng ra 0 cờ (chạy bằng `python ket-qua/thu_todo5.py`), kèm các chỗ đã sửa code AI viết.

### Bằng chứng kiểm thử trên lô luyện `CAB-L01`
- 3/3 lỗi bắt buộc của TODO-5 trúng: `cab_9002` 160-190 (`dao_trai_phai`), `cab_9003` 40-49 (`trung_point_id`), `cab_9003` 300-310 (`occ_va_out`).
- Điểm cộng Bài 3: recall 100% (5/5), precision 50%.
- Cả nhóm sau khi gộp nhánh: precision bắt buộc 96,0%, recall 92,3% (24/26), điểm script 40/40.
- `python -m unittest discover -s tests`: 8/8 OK.
- Lô chấm `CAB-B01`: `cab_1002` 30-60 (`dao_trai_phai`), `cab_1005` 200-209 (`trung_point_id`), `cab_1006` 20-80 (`thieu_skeleton`), `cab_1006` 220-230 (`occ_va_out`).

## Điều rút ra

Cờ `thu_tu_doc` ở `cab_1006` frame 122-188 là mức `thap` và chỉ là câu hỏi: mặt ngửa hoặc cúi với camera táp-lô vẫn hợp lệ, nên thứ tự y mắt < mũi < miệng có thể sai mà nhãn vẫn đúng. Cần mở video (`python src/xem.py dms lo/CAB-B01 cab_1006 150`) rồi mới quyết là sửa điểm hay giữ nguyên. Chưa xác nhận bằng mắt tại thời điểm viết báo cáo.

Phần có thể lọt: script chỉ xét từng frame độc lập nên không bắt được trường hợp skeleton thiếu vài điểm rải rác (dưới mức mất cả skeleton) hoặc điểm lệch nhẹ nhưng vẫn đúng thứ tự trái/phải.
