# Báo cáo cá nhân · Day 23

- MSSV: 2A202603316
- Họ và tên: Nguyễn Khải Hưng
- Tên nhóm: Nhóm 16 (K5-L2)

## Phần việc và bằng chứng

- Viết **TODO-6** (Bài 2, mặt nạ dây an toàn) trong `src/kiem_cabin.py`, phần tiện ích đặt ở `src/mat_na.py`:
  `thieu_mat_na` (belt=fastened mà ghế không có mặt nạ diagonal), `mat_na_phu_tay` (cổ tay pose 10/11 Visible nằm trong
  mặt nạ diagonal cùng ghế, vẽ polygon bằng PIL rồi kiểm pixel), `mat_na_trung` (hai mặt nạ trùng >30% diện tích mặt nạ nhỏ hơn).
- Lô luyện CAB-L01: bắt đúng ảnh 8 ann=43 (`thieu_mat_na`) và ảnh 9 ann=49;48 (`mat_na_phu_tay`), không có cờ nhầm ở phần bắt buộc này.
- Viết phần (+) `tuychon_oms_nang_cao`: `seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`.
- Xác nhận cờ OMS mức cao trên CAB-B01 (ảnh 3, 9, 12, 17, 19, 21) và một số cờ mức thấp/trung bình: các dòng KH-01…KH-14
  (`ket-qua/issue_khai_hung.csv`, ảnh trong `ket-qua/issue/`), gồm 10 lỗi thật và 4 ca hợp lệ (ghế trẻ em trống).

## Điều rút ra

- Mặt nạ lap và diagonal cùng ghế luôn chồng nhau khoảng 13–16% ở góc nối, nên ngưỡng 30% không cờ nhầm; chỉ ảnh 19
  (ann 131 và 132, trùng 92%) là mặt nạ lap bị vẽ hai lần.
- Người bị che (`occluded=true`) bị loại khỏi `thieu_mat_na` vì không đủ căn cứ để đòi dây chéo; các trường hợp này do
  `belt_khong_can_cu` và `seat_theo_hong` xử lý. Rủi ro còn lọt: một người bị che thật sự thiếu mặt nạ sẽ không bị cờ ở quy tắc này.
- `ghe_tre_khong_tre` không phân biệt được ghế trẻ em trống hợp lệ (ảnh 10, 18, 37, 39) với ghế có trẻ mà thiếu nhãn
  (ảnh 36), nên để mức thấp và phải mở ảnh trước khi quyết.
