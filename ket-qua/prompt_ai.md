# Quy tắc nhờ AI viết: danh tính nâng cao (Ô 2 · hồ sơ)

Nhóm 16 · lô CAB-B01 · Người làm: Thanh Tân · Trợ lý AI: Claude (Claude Code)

Quy tắc nằm ở `tuychon_danh_tinh_nang_cao` trong `src/kiem_cabin.py`, kèm sửa nhỏ ở `hoso_danh_tinh_co_ban`.
Ca thử nằm ở `tests/test_danh_tinh_nang_cao.py`, chạy bằng `python tests/test_danh_tinh_nang_cao.py`.

Lý do chọn quy tắc này: khi đọc tay cột `ghi_chu` và tên file của lô CAB-B01, nhóm thấy checker cơ bản bỏ lọt 3 lỗi
(`cab_2078.mp4`, `cab_2276.mp4`, `tran.thi.binh_dms03.mp4`) và cờ nhầm 1 ca (`cab_2019.mp4`, "GPS tắt khi thu").

## 1. Prompt đã gửi

Chỉ gửi tên cột và dòng mẫu đã giả danh hoá. Không gửi ảnh, video hay dữ liệu người thật.

> **Dữ liệu vào.** Tệp `hoso/manifest.csv`, đọc sẵn thành `L["manifest"]` (list dict). Cột dùng: `file` (tên file clip/ảnh),
> `ghi_chu` (chuỗi tự do, có thể trống). Ví dụ đã giả danh hoá:
> `cab_x001.mp4,P001,DMS-01,guong,ngay,real,C001,"bãi thử 10.7712, 106.6981"` và `pham.van.minh_dms01.mp4,...,` .
> Báo cờ bằng hàm có sẵn `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)`.
>
> **Quy tắc (theo guideline Ô 2 · Day23, không tự đoán thêm).**
> 1. Tên người trong tên file dạng chữ thường hoặc nối bằng dấu chấm, bắt đầu bằng một họ phổ biến
>    (nguyen, tran, le, pham, hoang, huynh, phan, vu, vo, dang, bui, do, ho, ngo, duong, ly, …), ví dụ `tran.thi.binh_dms03.mp4`
>    -> `danh_tinh_ten_nang_cao`, `vi_tri="file"`. Dạng `Ho_Ten` viết hoa checker cơ bản đã bắt, không báo lại.
> 2. Cặp toạ độ thập phân (vĩ độ, kinh độ; ít nhất 3 chữ số sau dấu chấm) trong `ghi_chu` mà không có chữ GPS
>    -> `danh_tinh_gps_nang_cao`, `vi_tri="ghi_chu"`.
> 3. Biển số xe Việt Nam kiểu `30A-512.34` hoặc `29A1-23456` -> `danh_tinh_bien_so`, `vi_tri="ghi_chu"`.
> 4. Không cờ "GPS tắt" hay chữ GPS đứng một mình: không có toạ độ thì không lộ vị trí. Sửa checker cơ bản để chữ GPS chỉ bị cờ khi đi kèm toạ độ.
>
> **Kết quả ra.** Thêm dòng vào `ket-qua/report_CAB-B01.csv` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`;
> `phan="hoso"`, `doi_tuong` = tên file, `muc="cao"`, `bai="Ô 2"`.
>
> **Ràng buộc.** Chỉ thư viện chuẩn (`re`); dưới 15 dòng cho thân quy tắc; không đọc ảnh/video;
> viết kèm 5 dòng sai cố ý và 5 dòng đúng để thử.

## 2. Bộ thử

### 5 dòng SAI cố ý (phải ra đủ 5 cờ)

| # | file | ghi_chu | Cờ mong đợi |
|---|---|---|---|
| S1 | `pham.van.minh_dms01.mp4` | | `danh_tinh_ten_nang_cao` |
| S2 | `cab_x002.mp4` | `bãi thử 10.7712, 106.6981` | `danh_tinh_gps_nang_cao` |
| S3 | `cab_x003.mp4` | `toạ độ -33.8688,151.2093` | `danh_tinh_gps_nang_cao` |
| S4 | `cab_x004.mp4` | `xe 51G-123.45 đỗ sân sau` | `danh_tinh_bien_so` |
| S5 | `cab_x005.mp4` | `biển 29A1-23456` | `danh_tinh_bien_so` |

### 5 dòng ĐÚNG (phải ra 0 cờ, ở cả checker cơ bản và nâng cao)

| # | file | ghi_chu | Vì sao dễ cờ nhầm |
|---|---|---|---|
| D1 | `cab_y001.mp4` | `GPS tắt khi thu` | có chữ GPS nhưng không có toạ độ |
| D2 | `cab_y002.mp4` | `tốc độ 12.5 km/h, nhiệt độ 31.2` | số thập phân có dấu phẩy, nhưng chỉ 1 chữ số lẻ |
| D3 | `cab_y003.mp4` | `đã đồng ý miệng` | ghi chú chữ thường |
| D4 | `hoang_hon_dms04.mp4` | `quay lúc hoàng hôn` | "hoang" trùng họ Hoàng |
| D5 | `cab_y005.mp4` | `phiên bản v2.10.3, ca 2026-12-01` | số có dấu chấm và gạch ngang |

## 3. Kết quả thử

| Lần | Bộ SAI (cần 5/5) | Bộ ĐÚNG (cần 0 cờ) | Ghi chú |
|---|---|---|---|
| 1 (code AI viết lần đầu) | 5/5 | **1 cờ nhầm** ở D4 | regex tên `họ[._]chữ[._]chữ` khớp `hoang_hon_dms04` (hoang + hon + dms) |
| 2 (sau khi sửa) | 5/5 | 0 cờ | thêm `(?=[._-])`: chữ thứ ba phải toàn chữ cái và theo sau là dấu ngăn cách |

### Chỗ phải sửa code AI viết
1. **Regex tên khớp nhầm từ thường** (D4): bản đầu chấp nhận `dms04` là chữ thứ ba của tên. Sửa bằng lookahead `(?=[._-])`, nên `tran.thi.binh_dms03` vẫn bắt được còn `hoang_hon_dms04` thì không.
2. **Checker cơ bản cờ "GPS tắt"**: regex cũ `...|GPS|gps` bắt mọi ghi chú có chữ GPS. Đổi thành: chữ GPS chỉ bị cờ khi `ghi_chu` có cặp toạ độ (dùng chung `RE_TOA_DO`).
3. **Tránh báo trùng với checker cơ bản** (yêu cầu có sẵn trong prompt, đã kiểm lại): `Nguyen_Van_An_ngap.mp4` và `cab_2252.mp4` (có chữ GPS kèm toạ độ) chỉ nhận cờ `danh_tinh` của checker cơ bản, không nhận thêm cờ nâng cao.

### Kết quả trên dữ liệu thật của bài
- **Lô luyện CAB-L01** (`cham_report.py`): cờ nhầm `CAB-L01-032` ("GPS tắt") biến mất. Precision bắt buộc tăng từ 96,3% lên **100%**, recall bắt buộc giữ **100%** (26/26).
- **Lô chấm CAB-B01**: report tăng từ 70 lên 72 cờ (+3 cờ đúng, −1 cờ nhầm):
  - `tran.thi.binh_dms03.mp4` · `file` · `danh_tinh_ten_nang_cao` (I-040)
  - `cab_2078.mp4` · `ghi_chu` · `danh_tinh_gps_nang_cao` (I-039)
  - `cab_2276.mp4` · `ghi_chu` · `danh_tinh_bien_so` (I-041)
  - không còn cờ `danh_tinh` cho `cab_2019.mp4` ("GPS tắt khi thu").
  Cả 3 cờ mới đã mở `manifest.csv` để xác nhận là lỗi thật.

### Giới hạn còn lại
- Danh sách họ cố định 26 họ; tên có dấu tiếng Việt hoặc họ hiếm sẽ lọt.
- Toạ độ dạng độ-phút-giây (`21°01'42"N`) và địa chỉ chữ chưa được bắt.
- Biển số chỉ hai dạng nêu trên; biển xe máy hoặc biển nước ngoài sẽ lọt.
