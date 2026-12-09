# Nhiệm vụ nhánh `feat/hoso-tien` — Đinh Quốc Tiến (`2A202603028` · Lead)

## 1. Phạm vi phụ trách
- **Quản lý & Tích hợp:** Quản lý fork public, merge 5 nhánh vào `main`, bỏ `hoso_thieu_phieu_co_ban` khỏi `main()` sau khi hoàn thành `TODO-1`, chạy tổng hợp `cham_report.py` & `tests/test_qc.py`, chốt bản cuối `ket-qua/report_CAB-B01.csv`.
- **Code bắt buộc** (viết trong `src/qc_hoso.py`, đã nối sẵn vào `src/kiem_cabin.py`):
  1. `TODO-1` — `todo1_hoso_phieu(L, flag)` (Ô 2 · Đồng ý)
  2. `TODO-2` — `todo2_hoso_chia_tap_ma_tran(L, flag)` (Ô 1 & Ô 3 · Chia tập & Ma trận phủ)
- **Code điểm cộng (+2,5đ):**
  3. `tuychon_danh_tinh_nang_cao(L, flag)` (Danh tính nâng cao)
- **Kiểm tay & Hồ sơ:**
  - Xác nhận cờ phần **Hồ sơ** trên `lo/CAB-B01` (~5–6 dòng cho `ket-qua/issue_list.csv`, ghi rõ tên bảng, khóa dòng và cột).
  - Cập nhật hoàn chỉnh `TEAM.md` (cột Bằng chứng sau khi merge).
  - Kiểm chéo **Ô 4 (`report/team/group_report.md`) & hồ sơ nộp** của **Phùng Danh Khoa**.

## 2. Yêu cầu kỹ thuật & Mã quy tắc chuẩn (`docs/ma-quy-tac.md`)

> Tất cả cờ phần này dùng `phan="hoso"`.

### `TODO-1` · Kiểm tra phiếu đồng ý
- Chỉ kiểm các dòng `r["source"] == "real"` trong `L["manifest"]`. **KHÔNG cờ `source == "synthetic"`!**
- `doi_tuong = r["file"]`, `vi_tri = "consent_id"`, `muc = "cao"`, `bai = "Ô 2"`.
- Các mã quy tắc bắt buộc:
  - `thieu_phieu`: `r["consent_id"]` rỗng (dù ghi chú có viết đã đồng ý).
  - `phieu_khong_ton_tai`: `consent_id` không có trong `L["phieu"]`.
  - `phieu_sai_nguoi`: `L["phieu"][cid]["person_id"] != r["person_id"]`.
  - `phieu_khong_hop_le`: thiếu bất kỳ ô nào trong 6 ô (`muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi` phải đều `"1"`), HOẶC `nguoi_tick != "nguoi_tham_gia"`, HOẶC `trang_thai == "da_rut"`.
- **Quan trọng:** Sau khi hoàn thành `TODO-1`, **bỏ `hoso_thieu_phieu_co_ban`** khỏi vòng lặp `for fn in (...)` trong `src/kiem_cabin.py` (`main()`), nếu không sẽ cờ nhầm toàn bộ ảnh synthetic!

### `TODO-2` · Chia tập & Ma trận phủ
- `synth_trong_test`: `r["source"] == "synthetic"` mà `L["chia_tap"].get(r["file"]) == "test"` → `doi_tuong = r["file"]`, `vi_tri = "split"`, `muc = "cao"`, `bai = "Ô 3"`.
- `ro_ri_nguoi`: một `person_id` (lọc người có clip thật / `person_id` không rỗng) xuất hiện ở cả `train` và `test` trong `L["chia_tap"]` → `doi_tuong = person_id`, `vi_tri = "split"`, `muc = "cao"`, `bai = "Ô 3"`.
- `o_thieu`: đếm số clip **THẬT** (`source == "real"`) theo cặp `(phu_kien, light)` với `phu_kien = L["nguoi"][person_id]["phu_kien"]`, duyệt đủ lưới `L["muc_tieu"]["hang"] × L["muc_tieu"]["cot"]`. Ô nào `< L["muc_tieu"]["muc_tieu_moi_o"]` → `flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1", ...)`.

### Điểm cộng · Danh tính nâng cao
- Cột `file` và `ghi_chu` trong `L["manifest"]`, tách rõ `vi_tri="file"` hoặc `vi_tri="ghi_chu"` (xem `cham_report.py`):
  - `danh_tinh_ten_nang_cao`: bắt cả tên thường dạng `tran.thi.binh_...` (họ phổ biến VN, chữ thường, dấu chấm/gạch dưới).
  - `danh_tinh_gps_nang_cao`: bắt tọa độ kinh/vĩ độ số thực (vd `21.0285, 105.8542`) kể cả không có chữ `GPS`. **KHÔNG cờ** `"GPS tắt"` (chú ý nếu thay/tinh chỉnh `hoso_danh_tinh_co_ban` để tránh cờ nhầm bẫy `gps_bay`).
  - `danh_tinh_bien_so`: bắt biển số xe VN kiểu `30A-512.34` / `51G-12345`.

## 3. Lệnh chạy thử & Kiểm tra
```sh
python -m unittest discover tests
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
```
Kiểm tra trên `CAB-L01` rằng toàn bộ các lỗi `CAB-L01-030` đến `CAB-L01-042` đều khớp (và **0 cờ nhầm** ở `CAB-L01-032` `gps_bay`, `CAB-L01-039` `synth_khong_phieu`).

## 4. Checklist Lead trước khi nộp bài
- [x] Merge đủ 5 nhánh (`feat/hoso-tien`, `feat/dms-ev-ear-phong`, `feat/dms-bai3-quy`, `feat/oms-vinh`, `feat/qa-khoa`) vào `main`
- [x] Bỏ `hoso_thieu_phieu_co_ban` trong `main()` của `src/kiem_cabin.py`
- [x] Chấm trên `luyen/CAB-L01`: Recall bắt buộc ≥ 85%, Precision bắt buộc ≥ 75% (đạt 100,0% / 92,9%, 40/40đ)
- [x] Chạy lại bản cuối: `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (73 cờ)
- [x] Kiểm tra `git status --short`: không sửa `lo/` hay `luyen/`, không push `local/` hay `tu_cham_*.csv`
- [x] Đủ 5 báo cáo cá nhân trong `report/team/<MSSV>_<HoTen>.md`
- [ ] Điền & nộp riêng `local/tu_cham_2A202603028.csv` + URL fork public trên LMS
