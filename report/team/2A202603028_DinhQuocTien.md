# Báo cáo cá nhân · Day 23

- MSSV: 2A202603028
- Họ và tên: Đinh Quốc Tiến (Lead)
- Tên nhóm: NhomABCDE

## Phần việc và bằng chứng

1. **Thiết lập fork & điều phối nhánh:**
   - Khởi tạo fork public, phân chia 5 nhánh (`feat/hoso-tien`, `feat/dms-ev-ear-phong`, `feat/dms-bai3-quy`, `feat/oms-vinh`, `feat/qa-khoa`), chuẩn hóa phân công trong `TEAM.md` và hướng dẫn nhiệm vụ từng thành viên (`docs/tasks/TASK_*.md`).
2. **Code phần Hồ sơ bắt buộc (`TODO-1`, `TODO-2`) và Điểm cộng (`Danh tính nâng cao`):**
   - Triển khai `src/qc_hoso.py` và nối vào `src/kiem_cabin.py`:
     - `todo1_hoso_phieu`: kiểm phiếu đồng ý chỉ trên các dòng `source == "real"` (`thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` cho cả 3 trường hợp: `trang_thai == "da_rut"`, `nguoi_tick != "nguoi_tham_gia"`, thiếu 1 trong 6 ô tick `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`).
     - `todo2_hoso_chia_tap_ma_tran`: kiểm `synth_trong_test` (bắt cả `source="synth"` lẫn `"synthetic"` nằm ở `test`), `ro_ri_nguoi` (`person_id` xuất hiện đồng thời ở `train` và `test`), và `o_thieu` (đếm clip thật theo lưới `muc_tieu.json`).
     - `tuychon_danh_tinh_nang_cao`: bắt tên thật chữ thường có họ VN (`danh_tinh_ten_nang_cao`), tọa độ kinh/vĩ độ số thực không có nhãn GPS (`danh_tinh_gps_nang_cao`), và biển số xe VN (`danh_tinh_bien_so`), tách riêng `vi_tri="file"` / `"ghi_chu"`, không phát cờ trùng với `hoso_danh_tinh_co_ban`.
   - Cập nhật `src/kiem_cabin.py`: bỏ lời gọi `hoso_thieu_phieu_co_ban` khỏi `main()` sau khi hoàn thành `TODO-1`, đồng thời tinh chỉnh `hoso_danh_tinh_co_ban` yêu cầu chữ `GPS` phải đi kèm tọa độ số thực để tránh cờ nhầm bẫy `"GPS tắt"`.
   - Bổ sung bộ test & ca đối chứng hợp lệ trong `tests/test_qc_hoso.py` (`python -m unittest discover tests`: 11/11 tests PASS).
3. **Kết quả kiểm thử trên lô luyện `luyen/CAB-L01`:**
   - Khớp **100% lỗi Hồ sơ bắt buộc (`CAB-L01-030` đến `CAB-L01-042`)**: `ten_that` 1/1, `gps` 1/1, `thieu_phieu` 1/1, `phieu_da_rut` 1/1, `phieu_thieu_muc` 1/1, `synth_trong_test` 2/2, `ro_ri_nguoi` 1/1, `o_thieu` 3/3.
   - **0 cờ nhầm** trên toàn bộ ca bẫy (`CAB-L01-032` `gps_bay`: `"GPS tắt"` và `CAB-L01-039` `synth_khong_phieu`: 21 ảnh synthetic không có `consent_id`). Precision bắt buộc đạt **100.0%**.
4. **Xác nhận tay các cờ Hồ sơ trên lô chấm `lo/CAB-B01` (tổng 29 cờ Hồ sơ, 0 cờ nhầm) — đã đồng bộ mã `I-035`–`I-048` trong `ket-qua/issue_list.csv`:**
   - Đối chiếu trực tiếp các bảng `lo/CAB-B01/hoso/{manifest,phieu_dong_y,chia_tap,nguoi_tham_gia}.csv` và `muc_tieu.json`; chọn 14 đại diện tiêu biểu phủ đủ mọi loại lỗi ghép vào `ket-qua/issue_list.csv`:
     - **Danh tính (5 cờ, 5 lỗi thật — `I-035`–`I-039`):**
       - `I-035` `Nguyen_Van_An_ngap.mp4` (`manifest.csv · cột file` · `danh_tinh_ten`): lộ tên thật trong tên file → đổi sang mã giả danh `P001_...`.
       - `I-036` `tran.thi.binh_dms03.mp4` (`manifest.csv · cột file` · `danh_tinh_ten_nang_cao`): lộ tên thật dạng chữ thường → đổi sang `P031_...`.
       - `I-037` `cab_2252.mp4` (`manifest.csv · cột ghi_chu` · `danh_tinh_gps`): chứa `"GPS 21.0285,105.8542 bãi thử"` → xóa tọa độ.
       - `I-038` `cab_2078.mp4` (`manifest.csv · cột ghi_chu` · `danh_tinh_gps_nang_cao`): chứa `"bãi thử 21.0131, 105.7768"` không kèm chữ GPS → xóa tọa độ.
       - `I-039` `cab_2276.mp4` (`manifest.csv · cột ghi_chu` · `danh_tinh_bien_so`): chứa `"xe 30A-512.34, cửa trái"` → xóa biển số xe.
       - *Đối chứng hợp lệ:* `cab_2019.mp4` (`ghi_chu="GPS tắt khi thu"`) không chứa tọa độ → script giữ nguyên (0 cờ nhầm).
     - **Phiếu đồng ý (17 cờ, 17 lỗi thật — `I-040`–`I-045`):**
       - `I-040` `cab_2033.mp4` (`P035`, `ghi_chu="phiếu gửi sau"`) và `I-041` `cab_2275.mp4` (`P039`, `ghi_chu="đã đồng ý miệng"`) (`thieu_phieu`): tạm giữ clip, không đưa vào train/test khi chưa có phiếu ký hợp lệ.
       - `I-042` `cab_2094.mp4` (`manifest.csv · P002` nhưng `consent_id=C001` thuộc `P001` trong `phieu_dong_y.csv` · `phieu_sai_nguoi`): đối chiếu lại chủ thể clip và sửa/tạm giữ.
       - `I-043` `C021` (`P021`, `trang_thai=da_rut`, `ngay_rut=2026-12-01` — 5 clip: `cab_2042`, `cab_2051`, `cab_2184`, `cab_2220`, `cab_2279` · `phieu_khong_hop_le`): xóa clip + nhãn liên quan, ghi log hủy dữ liệu và báo team model.
       - `I-044` `C026` (`P026`, thiếu ô tick `rut_lai=0` — 5 clip: `cab_2214`, `cab_2230`, `cab_2251`, `cab_2260`, `cab_2290` · `phieu_khong_hop_le`): tạm giữ clip và yêu cầu ký bổ sung đủ 6 ô.
       - `I-045` `C045` (`P045`, `nguoi_tick=nhan_vien` — 4 clip: `cab_2082`, `cab_2115`, `cab_2242`, `cab_2255` · `phieu_khong_hop_le`): phiếu tick sẵn không tự nguyện, tạm giữ clip và xin phiếu mới do chính người tham gia tick.
       - *Đối chứng hợp lệ:* 54 ảnh `source=synth` có `consent_id` trống → script giữ nguyên (0 cờ nhầm).
     - **Chia tập & Ma trận phủ (7 cờ, 7 lỗi thật — `I-046`–`I-048`):**
       - `I-046` `syn_0001.png`, `syn_0002.png`, `syn_0003.png` (`chia_tap.csv · split=test` · `synth_trong_test`): chuyển toàn bộ ảnh synthetic sang `train`; tập `test` chỉ chứa dữ liệu thật.
       - `I-047` `P002` (`chia_tap.csv` · `ro_ri_nguoi`): `cab_2074.mp4` ở `train` trong khi 5 clip còn lại (`cab_2094`, `cab_2177`, `cab_2239`, `cab_2259`, `cab_2280`) ở `test` → gộp toàn bộ clip của `P002` về cùng một tập.
       - `I-048` `ma_tran` (`muc_tieu_moi_o=10` · `o_thieu`): 3 ô thiếu clip thật đều thuộc hàng `khau_trang` gồm `khau_trang|dem_ir` (7/10, thiếu 3), `khau_trang|nang_gat` (0/10, thiếu 10), `khau_trang|ham` (8/10, thiếu 2) → bổ sung kế hoạch thu thêm 15 clip thật.
5. **Tích hợp `main`, tái tạo report cuối và kiểm chéo Ô 4 & hồ sơ nộp của Phùng Danh Khoa:**
   - **Merge & tích hợp:** Đã merge đủ 5 nhánh (`feat/hoso-tien`, `feat/dms-ev-ear-phong`, `feat/dms-bai3-quy`, `feat/oms-vinh`, `feat/qa-khoa`) vào `main` sạch sẽ (0 xung đột), đảm bảo `hoso_thieu_phieu_co_ban` đã bỏ khỏi `main()` của `src/kiem_cabin.py`.
   - **Kiểm chứng trên `main`:**
     - `python -m unittest discover -s tests`: **23/23 tests PASS**.
     - `python ket-qua/test_prompt_ai_bai3.py`: **TẤT CẢ ĐẠT** (5/5 ca sai, 0/5 ca đúng, 4/4 điểm cộng).
     - `python src/cham_report.py` trên `luyen/CAB-L01`: **Recall bắt buộc 100,0% (26/26), Precision bắt buộc 92,9% (40/40 điểm)**; điểm cộng **Recall 100,0% (5/5)**.
     - Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` thay thế bản tạm trên nhánh OMS: sinh đúng **73 cờ** (49 `cao`, 18 `tb`, 6 `thap` — Hồ sơ `29/26`, DMS `20/12`, OMS `24/11`).
   - **Kiểm chéo Ô 4 (`report/team/group_report.md`) và `ket-qua/issue_list.csv` của Phùng Danh Khoa — Kết quả: Đạt:**
     - Số liệu bảng Mục 1 Ô 4 khớp tuyệt đối 100% với `ket-qua/report_CAB-B01.csv` bản tái tạo (73 cờ / 49 cao / 18 tb / 6 thap).
     - Đối chiếu tự động 48/48 dòng `ket-qua/issue_list.csv` (`I-001`–`I-048`): 100% khớp `(phan, doi_tuong, vi_tri, quy_tac)` với `report_CAB-B01.csv`, phủ đủ **11/11 cờ OMS mức `cao`**, toàn bộ 33 ảnh bằng chứng đều tồn tại, phân biệt rõ 43 `loi_that` và 5 `hop_le`, quyết định lô **Rework** dẫn đầy đủ mã issue P0–P2.
     - Đã soát `git status --short` và `TEAM.md`: nguyên vẹn dữ liệu `lo/`, `luyen/`; đủ 5 báo cáo cá nhân trong `report/team/`; không theo dõi `local/` hay `tu_cham_*.csv`.

## Điều rút ra

1. **Kiểm tra giá trị thực tế trong schema trước khi viết quy tắc:** Trong `manifest.csv` của cả `CAB-L01` và `CAB-B01`, cột `source` ghi `"synth"` chứ không phải `"synthetic"`. Nếu chỉ bám theo từ khóa mô tả mà không soi dữ liệu mẫu, quy tắc `synth_trong_test` sẽ bỏ lọt 100% ảnh synthetic bị trộn vào tập test. Tương tự, cần kiểm tra đồng thời bẫy `"GPS tắt khi thu"` (`cab_2019.mp4`) bằng cách yêu cầu tọa độ số thực hợp lệ thay vì khớp chuỗi `"GPS"` trần.
2. **Nhận diện giới hạn của kiểm tra tự động phần Hồ sơ:**
   - Regex danh tính nâng cao bắt tốt họ tên VN dạng phân tách dấu (`.`, `_`, `-`), tọa độ thập phân và biển số chuẩn VN (`30A-512.34`, `51G-12345`), nhưng **vẫn có thể bỏ lọt** tên người nước ngoài, tên viết liền không dấu phân cách (vd `tranthibinh.mp4`), hoặc PII nằm ngay trong nội dung hình ảnh/âm thanh (thẻ nhân viên trên áo, màn hình điện thoại, lời nói) mà không xuất hiện trong bảng CSV.
   - Với `phieu_khong_hop_le`, cùng một phiếu sai (như `C021` đã rút đồng ý) ảnh hưởng tới nhiều clip (5 clip), nên cần kiểm tay theo cả cấp `person_id`/`consent_id` để bảo đảm xóa sạch toàn bộ video, frame và nhãn liên quan trước khi phát hành lô.
