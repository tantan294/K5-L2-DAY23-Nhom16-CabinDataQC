# Báo cáo cá nhân · Day 23
- **MSSV**: 2A202603304
- **Họ và tên**: Bùi Thanh Tân
- **Tên nhóm**: Nhom16 · L2 (Lead)

## Phần việc và bằng chứng

### 1. Hồ sơ: TODO-1 và TODO-2 (`src/kiem_cabin.py`, nhánh `todo1-2`, PR #1)
- **TODO-1 (`todo1_hoso_phieu`)**: kiểm phiếu theo từng file của manifest, chỉ xét `source=real` (synthetic không có người thật nên không cần phiếu).
  - `thieu_phieu`: clip thật có `consent_id` trống.
  - `phieu_khong_ton_tai`: mã phiếu không có trong `phieu_dong_y.csv`.
  - `phieu_sai_nguoi`: `person_id` của phiếu khác `person_id` của clip.
  - `phieu_khong_hop_le`: thiếu một trong 6 ô tick, `nguoi_tick` khác `nguoi_tham_gia`, hoặc `trang_thai=da_rut`.
  - Bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()` như đề yêu cầu.
- **TODO-2 (`todo2_hoso_chia_tap_ma_tran`)**:
  - `synth_trong_test`: file không phải `real` nằm ở `split=test`.
  - `ro_ri_nguoi`: một `person_id` có clip thật ở cả train và test (báo theo `person_id`).
  - `o_thieu`: đếm clip thật theo (`phu_kien` lấy từ `nguoi_tham_gia.csv`, `light`), ô nào dưới `muc_tieu_moi_o` thì cờ `ma_tran` · `<phu_kien>|<light>`.
- **Bằng chứng trên lô luyện**: bắt đủ mọi lỗi hồ sơ bắt buộc thuộc TODO-1/2 (thiếu phiếu, phiếu đã rút, phiếu thiếu mục, 2 synthetic trong test, rò rỉ P003, 3 ô ma trận thiếu), **0 cờ nhầm**; không cờ 21 dòng synthetic không phiếu (`CAB-L01-039`, ca hợp lệ).

### 2. Danh tính nâng cao, viết cùng trợ lý AI (`tuychon_danh_tinh_nang_cao`, `tests/test_danh_tinh_nang_cao.py`)
- Đọc tay toàn bộ cột `ghi_chu` và tên file của `lo/CAB-B01/hoso/manifest.csv`, thấy checker cơ bản bỏ lọt 3 lỗi và cờ nhầm 1 ca, nên chọn quy tắc này để nhờ AI viết.
- Quy tắc mới: `danh_tinh_ten_nang_cao` (tên chữ thường, nối bằng dấu chấm), `danh_tinh_gps_nang_cao` (toạ độ không có chữ GPS), `danh_tinh_bien_so`; sửa checker cơ bản để chữ "GPS" chỉ bị cờ khi đi kèm toạ độ.
- Thử 5 ca sai, 5 ca đúng trong `tests/test_danh_tinh_nang_cao.py`. Lần đầu có 1 cờ nhầm (`hoang_hon_dms04.mp4`, "hoang" trùng họ Hoàng); sửa regex rồi đạt 5/5 và 0 cờ.
- Kết quả: lô luyện precision bắt buộc 96,3% → **100%**; lô chấm thêm 3 cờ đúng (I-039 `cab_2078.mp4`, I-040 `tran.thi.binh_dms03.mp4`, I-041 `cab_2276.mp4`) và hết cờ nhầm `cab_2019.mp4` ("GPS tắt khi thu").

### 3. Xác nhận cờ hồ sơ trên lô chấm (`ket-qua/issue_list.csv`, I-028 đến I-041)
Đối chiếu từng cờ với `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`; ghi tên bảng, khoá dòng và cột làm bằng chứng. Cờ cùng gốc ghi một dòng đại diện, liệt kê đủ file:

| Issue | Đối tượng | Bằng chứng | Quyết định |
|---|---|---|---|
| I-031 | C021 (5 clip của P021) | `trang_thai=da_rut`, `ngay_rut=2026-12-01` | lỗi thật: xoá clip + nhãn, báo team model |
| I-032 | C026 (5 clip của P026) | `rut_lai=0` | lỗi thật: xin lại phiếu |
| I-033 | C045 (4 clip của P045) | `nguoi_tick=nhan_vien` | lỗi thật: P045 tự ký lại |
| I-030 | `cab_2094.mp4` | clip của P002 gắn phiếu C001 của P001 | lỗi thật |
| I-034, I-035 | `syn_0001–0003.png`, P002 | synthetic ở test; P002 có 1 clip train, 5 clip test | lỗi thật |
| I-036 | `khau_trang|nang_gat` | 0 clip thật < mục tiêu 10 | lỗi thật |
| I-037 đến I-041 | tên thật, toạ độ, biển số | cột `file` / `ghi_chu` | lỗi thật |

### 4. Lead: tích hợp, Ô 4, hướng dẫn nhóm
- Viết phân công trong `TEAM.md` và trang hướng dẫn từng bước cho 4 thành viên.
- Merge PR #1, #3, #5 (PR #2, #4 do thành viên khác merge); kéo `main` về và chấm lô luyện sau mỗi lần merge:

| Sau khi merge | Precision bắt buộc | Recall bắt buộc | Điểm script |
|---|---|---|---|
| TODO-1/2 (PR #1) | 94,1% | 61,5% (16/26) | 25/40 |
| + TODO-6 (PR #2) | 94,7% | 69,2% (18/26) | 25/40 |
| + TODO-3/4 (PR #3) | 95,5% | 80,8% (21/26) | 33/40 |
| + TODO-7 (PR #4) | 95,8% | 88,5% (23/26) | 40/40 |
| + TODO-5 (PR #5) | 96,3% | 100% (26/26) | 40/40 |
| + danh tính nâng cao | 100% | 100% (26/26) | 40/40 |

- Chạy lại `ket-qua/report_CAB-B01.csv` (72 cờ) trên bản script cuối và viết Ô 4 `report/team/group_report.md`: quyết định **Hold**, dẫn I-028 đến I-041 và các issue nhãn.
- Có dùng Claude Code hỗ trợ viết code và tài liệu; mọi cờ đã tự đối chiếu với bảng dữ liệu trước khi ghi vào issue list.

## Điều rút ra

**Cùng một cờ `thieu_phieu`, hai cách xử lý khác nhau.** Script báo `cab_2033.mp4` và `cab_2275.mp4` vì cả hai clip thật đều có `consent_id` trống. Mở bảng thì thấy khác nhau:
- `cab_2033.mp4` (P035, `ghi_chu` "phiếu gửi sau"): `phieu_dong_y.csv` **đã có** phiếu C035 của P035, `hieu_luc`, đủ 6 tick. Lỗi nằm ở manifest chưa gắn mã, nên việc cần làm là xác minh rồi điền `consent_id=C035` (I-028).
- `cab_2275.mp4` (P039, `ghi_chu` "đã đồng ý miệng"): đồng ý miệng không thay được phiếu đủ 6 mục, nên phải giữ clip lại cho tới khi P039 ký (I-029).

Nếu sửa hàng loạt theo cờ (xoá mọi clip thiếu phiếu), nhóm sẽ xoá nhầm một clip hợp lệ về mặt đồng ý.

**Lỗi có thể bỏ lọt.** Quy tắc danh tính vẫn dựa vào mẫu cố định: 26 họ phổ biến, toạ độ dạng thập phân, hai dạng biển số. Tên có dấu, toạ độ độ-phút-giây hay số điện thoại trong `ghi_chu` sẽ lọt. Trước Day 24 em sẽ bổ sung ca thử cho các dạng này và tiếp tục đọc tay cột `ghi_chu` ở mỗi lô mới, vì cột tự do là nơi máy dễ bỏ sót nhất.
