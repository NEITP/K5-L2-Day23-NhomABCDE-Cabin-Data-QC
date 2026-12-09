# Nhiệm vụ nhánh `feat/dms-ev-ear-phong` — Trần Phạm Hoàng Phong (`2A202603198`)

## 1. Phạm vi phụ trách *(Chủ lực 60 phút trên lớp)*
- **Code bắt buộc** (viết trong `src/qc_dms_ev_ear.py`, đã nối sẵn vào `src/kiem_cabin.py`):
  1. `TODO-3` — `todo3_dms_su_kien_vs_frame(L, flag, gop_frame)` (DMS · Sự kiện ↔ frame)
  2. `TODO-4` — `todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame)` (DMS × Bài 3 · EAR theo từng clip)
- **Code điểm cộng (+2,5đ):**
  3. `tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame)` (MAR & đối chiếu kịch bản)
- **Kiểm tay & Kiểm chéo:**
  - Trong 60 phút trên lớp: chạy `lo/CAB-B01`, mở 5 cờ DMS bằng `src/xem.py ear` và `src/xem.py dms`, gửi 5–6 dòng kết quả + ảnh cắt (`ket-qua/issue/`) cho **Phùng Danh Khoa** gom vào `ket-qua/issue_list.csv`.
  - Kiểm chéo `TODO-5` & Bài 3 của **Nguyễn Công Quý**.

## 2. Yêu cầu kỹ thuật & Mã quy tắc chuẩn (`docs/ma-quy-tac.md`)

> Tất cả cờ phần này dùng `phan="dms"`, `doi_tuong=clip`, `vi_tri=f"{start}-{end}"` (trừ `lech_kich_ban` để `vi_tri=""`).

### `TODO-3` · Đối chiếu `events.csv` ↔ `frames.csv`
1. **`su_kien_vs_frame`** (`muc="cao"`, `bai="DMS"`):
   - Với mỗi sự kiện hợp lệ (`end >= start`) trong `L["events"][clip]`:
     - `eyes_closed`: **không được có** frame nào trong `[start, end]` mang `eye == "open"`.
     - `yawn`: phải có ít nhất `50%` số frame trong `[start, end]` mang `mouth == "yawn"`.
     - `phone`: phải có ít nhất `50%` số frame trong `[start, end]` mang `gaze == "phone"`.
2. **`frame_thieu_su_kien`** (`muc="cao"`, `bai="DMS"`):
   - Dùng `runs()` từ `cabin_chuan`:
     - Đoạn `eye == "closed"` liên tục `>= 16` frame (`SO_FRAME_TOI_THIEU["eyes_closed"]`)
     - Đoạn `mouth == "yawn"` liên tục `>= 30` frame (`SO_FRAME_TOI_THIEU["yawn"]`)
     - Đoạn `gaze == "phone"` liên tục `>= 30` frame (`SO_FRAME_TOI_THIEU["phone"]`)
   - Nếu không có sự kiện cùng loại nào trong `L["events"][clip]` phủ ít nhất một nửa số frame của đoạn → cờ đoạn `(s, e)`.
3. **`gia_tri_khong_hop_le`** (`muc="cao"`, `bai="DMS"`):
   - Kiểm tra từng frame xem `eye`, `mouth`, `head`, `gaze` có nằm ngoài `GIA_TRI[col]` (bao gồm cả rỗng) không; gộp các frame liền nhau bằng `gop_frame()`.
4. **`chong_lan`** (`muc="cao"`, `bai="DMS"`):
   - Hai sự kiện **cùng loại** trong cùng một clip có khoảng `[s1, e1]` và `[s2, e2]` giao nhau (`max(s1, s2) <= min(e1, e2)`).

### `TODO-4` · EAR đối chiếu nhãn `eye` (Ngưỡng theo từng clip)
- Mã quy tắc: **`ear_vs_nhan`** (`muc="tb"`, `bai="DMS × Bài 3"`).
- Tính EAR riêng cho `"mattrai"` và `"matphai"` bằng `ear_mat(diem_dung_duoc(L, clip, frame), mat)`.
- Với từng mắt, lấy `med = statistics.median(...)` trên tất cả các frame có `eye == "open"` của **chính clip đó** (bỏ qua `None`).
- Tìm các đoạn liên tục `>= 5` frame có `eye == "open"` mà `ear < 0.45 * med` (xét riêng từng mắt, gộp đoạn/khử trùng khi cả hai mắt cùng thấp trong cùng khoảng).
- **Bẫy phải tránh:** Không dùng ngưỡng cố định `0.2`! Kiểm tra `cab_9002` trong `CAB-L01` (người đeo kính, EAR mở ~0,21 → phải **0 cờ nhầm** ở `CAB-L01-005`), đồng thời bắt trúng `cab_9004` đoạn `142-159` (`CAB-L01-009`).

### Điểm cộng · MAR & Kịch bản
1. **`mar_vs_nhan`** (`muc="tb"`, `bai="DMS × Bài 3"`):
   - Tính `mar(diem_dung_duoc(L, clip, frame))` cho từng frame.
   - Xác định ngưỡng MAR cao (hiệu chỉnh từ baseline lúc miệng đóng `mouth == "closed"` của clip, chú ý phân biệt nói chuyện `talk` với ngáp `yawn`, tránh cờ nhầm bẫy `noi_khong_phai_ngap`).
   - Cờ đoạn liên tục `>= 10` frame có MAR cao mà `mouth != "yawn"`.
2. **`lech_kich_ban`** (`muc="tb"`, `bai="DMS"`, **`vi_tri=""`**):
   - Tra `scenario` của clip từ `L["manifest"]` (khớp `f"{clip}.mp4"`), đọc cột `su_kien_ky_vong` trong `L["kich_ban"][scenario]` (vd: `eyes_closed=1;yawn=1` hoặc `-`).
   - So số sự kiện kỳ vọng theo từng loại với số sự kiện đã gán trong `L["events"][clip]`; nếu lệch → cờ cấp clip (`vi_tri=""`).

## 3. Lệnh chạy thử & Mở ảnh xác nhận
```sh
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv

# Mở biểu đồ EAR/MAR và frame cụ thể trên lô chấm
python src/xem.py ear lo/CAB-B01 cab_1003
python src/xem.py dms lo/CAB-B01 cab_1003 160
```

## 4. Checklist hoàn thành nhánh
- [ ] Hoàn thành `TODO-3` & `TODO-4` trong `src/qc_dms_ev_ear.py`
- [ ] Trên `CAB-L01`: bắt đúng `CAB-L01-001`, `003`, `009` và **không cờ nhầm** `CAB-L01-005` (đeo kính)
- [ ] Hoàn thành `tuychon_dms_mar_kich_ban` (+2,5đ)
- [ ] Mở ảnh/biểu đồ xác nhận 5–6 cờ DMS trên `lo/CAB-B01` và gửi dòng + ảnh cắt cho Phùng Danh Khoa
- [ ] Kiểm chéo nhánh `feat/dms-bai3-quy` của Nguyễn Công Quý
- [ ] Hoàn thiện `report/team/2A202603198_TranPhamHoangPhong.md` và nộp riêng `local/tu_cham_2A202603198.csv` trên LMS
