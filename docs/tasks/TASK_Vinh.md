# Nhiệm vụ nhánh `feat/oms-vinh` — Trần Đình Quang Vinh (`2A202603041`)

## 1. Phạm vi phụ trách
- **Code bắt buộc** (viết trong `src/qc_oms.py`, đã nối sẵn vào `src/kiem_cabin.py`):
  1. `TODO-6` — `todo6_bai2_mat_na(L, flag)` (Bài 2 · Mặt nạ dây an toàn `seatbelt`)
  2. `TODO-7` — `todo7_bai4_pose(L, flag)` (Bài 4 · Pose 17 điểm)
- **Code điểm cộng (+2,5đ):**
  3. `tuychon_oms_nang_cao(L, flag)` (OMS nâng cao)
- **Kiểm tay & Kiểm chéo:**
  - Phối hợp với **Phùng Danh Khoa** mở `src/xem.py oms` kiểm tra **100% cờ OMS mức `cao`** trên `lo/CAB-B01` (yêu cầu cứng của Rubric 25đ!) và lưu ảnh cắt vào `ket-qua/issue/`.
  - Kiểm chéo `TODO-1`, `TODO-2` & bẫy synthetic của **Đinh Quốc Tiến**.

## 2. Yêu cầu kỹ thuật & Mã quy tắc chuẩn (`docs/ma-quy-tac.md`)

> Tất cả cờ phần này dùng `phan="oms"`, `doi_tuong=str(image_id)`, `vi_tri="ann=<id>"` hoặc `"ann=<id1>;<id2>"`.

### Lưu ý quan trọng đặc thù lô Day 23
- **Camera trần (`so_do_ghe.json`):** `S1` (ghế lái) và `S3` nằm bên **phải ảnh** — luôn đọc tọa độ vùng ghế từ `L["vung_ghe"]`, không hard-code theo Day 22.
- **`can_review=true` của trẻ (`age=child`):** đúng guideline Day 22, **KHÔNG cờ**.
- **`adult + child` hoặc `child_seat + child` cùng ghế:** hợp lệ, **KHÔNG cờ**.

### `TODO-6` · Bài 2 · Mặt nạ dây an toàn (`category == "seatbelt"`, `attributes`: `part`, `seat`)
1. **`thieu_mat_na`** (`muc="cao"`, `bai="Bài 2"`):
   - Với mỗi `person` có `attributes.get("belt") == "fastened"` và có `seat`, nếu trong cùng `image_id` không có annotation `seatbelt` nào cùng `seat` và `part == "diagonal"` → cờ `ann=<person_id>`.
2. **`mat_na_phu_tay`** (`muc="cao"`, `bai="Bài 2"`):
   - Với mỗi `seatbelt` có `part == "diagonal"` và cùng `seat` với một `person`, vẽ polygon `segmentation` ra ảnh nhị phân (`PIL.ImageDraw.polygon` + `numpy`, kích thước lấy từ `L["coco"]["images"]`).
   - Kiểm tra cổ tay `pose` điểm `10` (`co_tay_R`) và `11` (`co_tay_L`) ở trạng thái **Visible** (`x != ""`, `occluded == "0"`, `outside == "0"`). Nếu tọa độ pixel nằm trong mặt nạ dây chéo → cờ `ann=<seatbelt_id>;<person_id>`.
3. **`mat_na_trung`** (`muc="cao"`, `bai="Bài 2"`):
   - Với mọi cặp mặt nạ `seatbelt` trong cùng một ảnh, nếu số pixel giao nhau `> 30%` diện tích mặt nạ nhỏ hơn (`inter / min(area1, area2) > 0.30`) → cờ `ann=<id1>;<id2>`.

### `TODO-7` · Bài 4 · Pose 17 điểm (`L["pose"][person_ann_id]`)
> Quy ước: **L = bên trái ảnh = số lẻ** (`7=vai_L`, `13=hang_L`), **R = bên phải ảnh = số chẵn** (`6=vai_R`, `12=hang_R`).
1. **`thieu_pose`** (`muc="cao"`, `bai="Bài 4"`):
   - `person` trong `L["anh"][img]` không có bất kỳ dòng pose nào trong `L["pose"]`.
2. **`pose_occ_out`** (`muc="cao"`, `bai="Bài 4"`):
   - Có điểm pose vừa `occluded == "1"` vừa `outside == "1"`.
3. **`pose_thieu_scope`** (`muc="tb"`, `bai="Bài 4"`):
   - Đếm số điểm **Visible** (`x != ""`, `occluded == "0"`, `outside == "0"`). Nếu `< NGUONG_POSE_VISIBLE` (6) **VÀ** vẫn còn ít nhất 1 mốc đầu (`MOC_DAU = [1, 2, 3, 4, 5]`) có tọa độ (không outside) **MÀ** `scope != "UNCERTAIN_SCOPE"` → cờ `pose_thieu_scope`.
4. **`pose_dao_lr`** (`muc="cao"`, `bai="Bài 4"`):
   - Nếu cả vai `6` và `7` đều có tọa độ (`outside == "0"`): bắt buộc `x(7) < x(6)`.
   - Nếu cả hông `12` và `13` đều có tọa độ (`outside == "0"`): bắt buộc `x(13) < x(12)`.
   - **KHÔNG kiểm cổ tay `10/11`:** khoanh tay bắt chéo là hợp lệ (tránh cờ nhầm bẫy `CAB-L01-024`)!

### Điểm cộng · OMS nâng cao
1. **`seat_theo_hong`** (`muc="tb"`, `bai="Bài 1 × Bài 4"`):
   - Lấy trung điểm hông `pose 12` và `13` (khi có tọa độ, `outside == "0"`), đối chiếu với `L["vung_ghe"]` (`[x1, y1, x2, y2]`); nếu rơi vào vùng ghế khác `person.attributes["seat"]` → cờ `ann=<person_id>` (kiểm trên `CAB-L01-014`).
2. **`belt_khong_can_cu`** (`muc="tb"`, `bai="Bài 1"`):
   - `person` có `belt == "fastened"` nhưng cả hai vai (`pose 6, 7`) đều không Visible (bị che ngực → phải `unknown`; chú ý không cờ nhầm khi bị che chân nhưng vai/dây vẫn thấy như bẫy `CAB-L01-027`).
3. **`ghe_tre_lech`** (`muc="tb"`, `bai="Bài 1"`):
   - Tâm hộp (hoặc diện tích giao lớn) của `person` nằm trong bbox `child_seat` nhưng khác thuộc tính `seat`.
4. **`ghe_tre_khong_tre`** (`muc="thap"`, `bai="Bài 1"`):
   - `child_seat` không có `person` (`age == "child"`) cùng `seat` → ứng viên "ghế trống hay thiếu nhãn trẻ" (`muc="thap"`, bắt buộc mở ảnh xác nhận như `CAB-L01-028` vs `029`).

## 3. Lệnh chạy thử & Mở ảnh xác nhận
```sh
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv

# Mở ảnh OMS kèm box, mặt nạ dây và pose
python src/xem.py oms lo/CAB-B01 21
```
Trên `CAB-L01`: bắt đúng `CAB-L01-021`, `022`, `023`, `025` (bắt buộc) + `014`, `026`, `028` (điểm cộng) và **0 cờ nhầm** ở `015/016` (bế trẻ), `019/020` (ghế trẻ em có trẻ), `024` (khoanh tay), `027` (che chân thấy dây).

## 4. Checklist hoàn thành nhánh
- [ ] Hoàn thành `TODO-6`, `TODO-7` & `tuychon_oms_nang_cao` trong `src/qc_oms.py`
- [ ] Phối hợp Phùng Danh Khoa mở `src/xem.py oms` xác nhận 100% cờ OMS mức `cao` trên `lo/CAB-B01` + lưu ảnh cắt vào `ket-qua/issue/`
- [ ] Kiểm chéo nhánh `feat/hoso-tien` của Đinh Quốc Tiến
- [ ] Hoàn thiện `report/team/2A202603041_TranDinhQuangVinh.md` và nộp riêng `local/tu_cham_2A202603041.csv` trên LMS
