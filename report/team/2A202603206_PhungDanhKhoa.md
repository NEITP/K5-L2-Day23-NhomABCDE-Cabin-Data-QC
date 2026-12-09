# Báo cáo cá nhân · Day 23

- MSSV: 2A202603206
- Họ và tên: Phùng Danh Khoa (QA Lead)
- Tên nhóm: NhomABCDE (K5 · L2)

## Phần việc và bằng chứng

- **Tổng hợp và chuẩn hóa `ket-qua/issue_list.csv` (48 dòng `I-001`–`I-048`, đã xóa 2 dòng ví dụ, khớp 48/48 với bản report tích hợp 73 cờ của nhóm):**
  - Xác nhận **100% cờ OMS mức `cao` (11/11 cờ: `I-001`–`I-011`)** bằng `src/xem.py oms` (đối chiếu chéo `issue_list_OMS_Vinh.csv`) kèm ảnh cắt phóng đại trong `ket-qua/issue/`.
  - Xác nhận thêm **8 cờ OMS mức `tb`/`thap`** (`I-012`–`I-019`), gồm lỗi an toàn bỏ sót trẻ trong ghế trẻ em (`I-014`, `oms_0036`), 4 ghế trẻ em trống hợp lệ (`I-016`–`I-019`) và 1 cờ nhầm thứ phát `belt_khong_can_cu` ở `oms_0031` (`I-015`, do thiếu pose trong khi dây vẫn rõ).
  - Chuẩn hóa và đối chiếu **15 cờ DMS & Bài 3** (`I-020`–`I-034`, tổng hợp kết quả từ Trần Phạm Hoàng Phong và Nguyễn Công Quý kèm biểu đồ EAR/MAR & ảnh cắt frame trong `ket-qua/issue/`) và **14 cờ Hồ sơ** (`I-035`–`I-048`, tổng hợp từ Đinh Quốc Tiến với đầy đủ bằng chứng `bảng · khóa dòng · cột`).
  - Phân biệt rõ **43 lỗi thật (`loi_that`)** và **5 ca hợp lệ (`hop_le`: `I-015`–`I-019`)** -> precision ước lượng trên mẫu kiểm tay đạt **89,6% (43/48)**.
- **Kiểm tay mẫu ngoài cờ (ước lượng lỗi lọt):**
  - Tự mở bằng `src/xem.py oms` toàn bộ **22 ảnh OMS không bị cờ** (16 ảnh sạch `oms_0001`, `0002`, `0004`, `0005`, `0006`, `0008`, `0011`, `0013`, `0016`, `0020`, `0025`, `0027`, `0030`, `0032`, `0035`, `0040` + 6 ảnh chứa ca ngoại lệ hợp lệ `0007`, `0014`, `0022`, `0024`, `0029`, `0034`) -> **0 lỗi lọt**.
  - Tổng hợp kết quả kiểm tay 2 clip DMS không bị cờ Bài 3 từ Nguyễn Công Quý (`cab_1003` frame 30, 160, 300; `cab_1008` frame 50, 150, 250) cùng đoạn nói chuyện `cab_1005` frame 80 -> 0 lỗi lọt mới sau khi ghép đủ 4 mô-đun.
- **Hoàn thiện Hồ sơ Ô 4 & Quyết định lô (`report/team/group_report.md`):**
  - Tổng hợp bảng thống kê khớp tuyệt đối bản script tích hợp của cả 4 nhánh trên `lo/CAB-B01`: **73 cờ / 49 cờ mức `cao`** (Hồ sơ `29/26`, DMS `20/12`, OMS `24/11`), đã kiểm chứng trên `luyen/CAB-L01` đạt **recall bắt buộc 100,0% (26/26), precision bắt buộc 92,9% (40/40 điểm)** và **recall điểm cộng 100,0% (5/5)**.
  - Chốt quyết định **Rework** kèm danh sách việc theo thứ tự ưu tiên P0–P2 dẫn đủ mã `I-001`–`I-048`.
- **Bổ sung unit test & mẫu hợp lệ đối chứng (`tests/test_qc.py`):**
  - Thêm 12 test mới (`MandatoryControlCasesTest` + 4 lớp `BonusGroup1..4*ControlTest` cho 4 nhóm điểm cộng kèm giải thích giới hạn). Chạy kiểm chứng toàn bộ **23/23 tests PASS (0 lỗi, 0 skip)** trên mã tích hợp của cả 4 nhánh (`qc_hoso`, `qc_dms_ev_ear`, `qc_dms_bai3`, `qc_oms`).
- **Kiểm chéo nhánh `feat/oms-vinh` (`bfc7ac6`) của Trần Đình Quang Vinh:**
  - *Kết quả:* **Đạt** — `TODO-6`, `TODO-7` và `tuychon_oms_nang_cao` trong `src/qc_oms.py` đọc `so_do_ghe.json` chuẩn camera trần (`S1`, `S3` bên phải ảnh), bắt 100% lỗi OMS trên `CAB-L01` (`7/7` bắt buộc, `3/3` nâng cao), 0 cờ nhầm trên toàn bộ ngoại lệ (`be_tre_hop_le` `oms_0007`, `ghe_tre_co_tre_hop_le` `oms_0014`/`0025`, `tay_tren_day_hop_le` `oms_0022`, `co_tay_bat_cheo_hop_le` `oms_0024`, `scope_dung` `oms_0029`, `che_nhung_thay_day_hop_le` `oms_0034`), và vượt qua toàn bộ test OMS trong `tests/test_qc.py`.
  - *Góp ý kỹ thuật khi tích hợp:* (1) Tại `src/qc_oms.py` dòng 177 (`belt_khong_can_cu`), chưa kiểm tra `if pose:` trước khi xét vai Visible nên `oms_0031` (#206 thiếu pose) phát sinh thêm 1 cờ nhầm thứ phát (`I-015`, Vinh cũng đã xác nhận `hop_le` ở `OMS-19`); (2) nhánh `feat/oms-vinh` có commit kèm bản `ket-qua/report_CAB-B01.csv` tạm (chỉ có OMS + starter), cần Lead chạy lại bản cuối sau khi merge đủ 5 nhánh.

## Điều rút ra

1. **Bài học "cờ đúng nhưng sửa khác chỗ" — không bao giờ sửa hàng loạt theo tên quy tắc:**
   - Ở **OMS `oms_0033` (`I-010`)**, script báo `thieu_mat_na` ở `S5`, nhưng mở ảnh thấy vùng ngực `#219` bị che kín (vai `6, 7` và hông `12, 13` đều `Occluded`) -> phải đổi `belt=unknown`, không vẽ mặt nạ bịa.
   - Ở **OMS `oms_0038` (`I-011`)**, script báo `thieu_mat_na` ở `S4`, nhưng ảnh thấy `#246` chỉ nghiêng đầu sang `S4`, còn hông (`12–13`) và cả hai mặt nạ `#247/#248` đều thuộc `S3` -> phải sửa `seat=S3` theo hông.
   - Ở **DMS `cab_1003` frame `154–171` (`I-023`)**, `ear_vs_nhan` báo EAR mắt trái tụt còn `0,035`, nhưng mở frame `162` thấy đốm lóa trắng trên tròng kính trái làm xẹp cụm điểm `mattrai` (14–21) còn mắt thật vẫn mở -> giữ `eye=open`, chỉ sửa điểm Bài 3.
2. **Giá trị của kiểm tay mẫu mức `thap` và phân tích cờ thứ phát khi kiểm chéo:**
   - Với `ghe_tre_khong_tre` trên CAB-B01, **4/5 ca ghế trẻ em trống** (`I-016`–`I-019`) là hợp lệ, nhưng duy nhất **1 ca `oms_0036` (`I-014`)** lại bỏ sót hoàn toàn box `person` + pose cho trẻ nhỏ đang ngồi trong ghế `S3` — lỗi an toàn cực kỳ nghiêm trọng sẽ bị lọt nếu bỏ qua quy tắc nâng cao hoặc không mở hết các cờ mức thấp.
   - Đồng thời, khi kiểm chéo `src/qc_oms.py` của Vinh, việc đối chiếu giữa `thieu_pose` (`I-009`) và `belt_khong_can_cu` (`I-015`) trên cùng `oms_0031` (#206) cho thấy rõ một quy tắc nâng cao thiếu guard `if pose:` có thể sinh cờ thứ phát từ một lỗi cấu trúc khác.
