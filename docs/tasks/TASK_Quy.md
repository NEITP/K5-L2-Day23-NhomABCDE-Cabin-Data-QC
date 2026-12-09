# Nhiệm vụ nhánh `feat/dms-bai3-quy` — Nguyễn Công Quý (`2A202603149`)

## 1. Phạm vi phụ trách
- **Code bắt buộc** (viết trong `src/qc_dms_bai3.py`, đã nối sẵn vào `src/kiem_cabin.py`):
  1. `TODO-5` — `todo5_bai3_cau_truc(L, flag, gop_frame)` (Bài 3 · Facial Landmark 50)
- **Code điểm cộng (+2,5đ):**
  2. `tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame)` (Vị trí Bài 3)
- **Sản phẩm AI (10 điểm Rubric):**
  3. Hoàn thiện **`ket-qua/prompt_ai.md`** (đủ 4 phần từ guideline + bộ test 5 ca sai / 5 ca đúng + ghi rõ chỗ sửa code AI).
- **Kiểm tay & Kiểm chéo:**
  - Mở `src/xem.py dms` xác nhận cờ **Bài 3** trên `lo/CAB-B01` (~3–4 dòng + ảnh cắt gửi cho **Phùng Danh Khoa** gom vào `ket-qua/issue_list.csv`).
  - Kiểm tay 1–2 clip DMS *không bị cờ* (gửi kết quả cho Khoa điền mục ước lượng lỗi lọt trong Ô 4).
  - Kiểm chéo `TODO-3`, `TODO-4` (đặc biệt clip đeo kính) của **Trần Phạm Hoàng Phong**.

## 2. Yêu cầu kỹ thuật & Mã quy tắc chuẩn (`docs/ma-quy-tac.md`)

> Tất cả cờ phần này dùng `phan="dms"`, `doi_tuong=clip`, `vi_tri=f"{start}-{end}"` (gộp các frame liền nhau bằng `gop_frame()`).

### `TODO-5` · Cấu trúc Facial Landmark 50 (`L["diem"][(clip, frame)]`)
1. **`trung_point_id`** (`muc="cao"`, `bai="Bài 3"`):
   - Trong cùng `(clip, frame, group)`, có `point_id` xuất hiện > 1 lần.
2. **`thieu_skeleton`** (`muc="cao"`, `bai="Bài 3"`):
   - Trong `SKELETON` (7 skeleton của `cabin_chuan.py`), có skeleton nào không có **bất kỳ dòng nào** trong `(clip, frame)` (lưu ý: nếu khẩu trang đánh `outside=1` nhưng vẫn có dòng thì KHÔNG phải thiếu skeleton — tránh cờ nhầm bẫy `CAB-L01-012`!).
3. **`occ_va_out`** (`muc="cao"`, `bai="Bài 3"`):
   - Bất kỳ dòng điểm nào có đồng thời `occluded == "1"` và `outside == "1"`.
4. **`dao_trai_phai`** (`muc="cao"`, `bai="Bài 3"`):
   - **Trái/phải TÍNH THEO ẢNH** (chỉ xét các điểm có tọa độ `x != ""` và `outside == "0"`):
     - Trung bình `x` của `mattrai` (14–21) phải **nhỏ hơn** `matphai` (22–29).
     - Trung bình `x` của `longmaytrai` (0–4) phải **nhỏ hơn** `longmayphai` (5–9).
   - Nếu ngược lại → cờ `dao_trai_phai` và gộp frame bằng `gop_frame()`.

### Điểm cộng · Vị trí Bài 3
1. **`diem_ngoai_hop`** (`muc="tb"`, `bai="Bài 3"`):
   - Điểm có tọa độ và `outside == "0"` nằm ngoài hộp mặt `(face_x1, face_y1, face_x2, face_y2)` của `L["frames"][clip]` tại frame đó (có thể thêm biên nhỏ hợp lý nếu cần, kiểm thử trên `CAB-L01-011` frame 260 của `cab_9004`).
2. **`nhay_diem`** (`muc="tb"`, `bai="Bài 3"`):
   - Giữa 2 frame liên tiếp `f-1` và `f`, độ dịch chuyển trung bình (hoặc tâm) của một skeleton (hoặc điểm) vượt quá `10%` bề rộng hộp mặt `w = face_x2 - face_x1` (kiểm thử trên `CAB-L01-002` frame 150 của `cab_9001`).
3. **`thu_tu_doc`** (`muc="thap"`, `bai="Bài 3"`):
   - Kiểm tra thứ tự dọc `y_mat < y_mui < y_mieng` (mức `thap` vì mặt ngửa nhìn trần với camera táp-lô như kịch bản `DMS-06` là hợp lệ — cần giải thích rõ giới hạn khi làm phần điểm cộng!).

### Quy tắc nhờ AI (`ket-qua/prompt_ai.md` — 10 điểm)
- Dùng mẫu đã tạo sẵn tại `ket-qua/prompt_ai.md`.
- **TUYỆT ĐỐI không dán ảnh mặt hay video thật vào AI** — chỉ dán schema cột và dữ liệu tọa độ giả danh hóa.
- Phải có đủ:
  1. Prompt 4 phần (Dữ liệu vào, Quy tắc từ guideline, Kết quả ra, Ràng buộc).
  2. Bộ thử gồm **5 ca sai cố ý** → script ra đủ **5 cờ**.
  3. Bộ thử gồm **5 ca đúng** → script ra **0 cờ**.
  4. Ghi rõ kết quả chạy thử và chỗ bạn đã phải sửa lại code AI viết.

## 3. Lệnh chạy thử & Kiểm tra
```sh
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv

# Mở frame DMS có vẽ 50 điểm
python src/xem.py dms lo/CAB-B01 cab_1001 50
```
Trên `CAB-L01`: bắt đúng `CAB-L01-004` (`dao_trai_phai`), `007` (`trung_point_id`), `008` (`occ_va_out`), điểm cộng `002` (`nhay_diem`), `011` (`diem_ngoai_hop`), và **0 cờ nhầm** `012` (`khau_trang_outside`).

## 4. Checklist hoàn thành nhánh
- [ ] Hoàn thành `TODO-5` & `tuychon_bai3_vi_tri` trong `src/qc_dms_bai3.py`
- [ ] Hoàn thiện `ket-qua/prompt_ai.md` (đủ 4 phần + 5 sai / 5 đúng + ghi chỗ sửa code AI)
- [ ] Xác nhận cờ Bài 3 trên `lo/CAB-B01` + kiểm mẫu 1–2 clip DMS không bị cờ, gửi cho Phùng Danh Khoa
- [ ] Kiểm chéo nhánh `feat/dms-ev-ear-phong` của Trần Phạm Hoàng Phong
- [ ] Hoàn thiện `report/team/2A202603149_NguyenCongQuy.md` và nộp riêng `local/tu_cham_2A202603149.csv` trên LMS
