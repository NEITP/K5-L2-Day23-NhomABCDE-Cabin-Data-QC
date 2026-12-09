# Báo cáo cá nhân · Day 23

- MSSV: 2A202603198
- Họ và tên: Trần Phạm Hoàng Phong
- Tên nhóm: NhomABCDE

## Phần việc và bằng chứng

### 1. Triển khai code QC DMS (`src/qc_dms_ev_ear.py`)
- **`TODO-3` — `todo3_dms_su_kien_vs_frame(L, flag, gop_frame)`**:
  - `su_kien_vs_frame` (`cao`, `DMS`): kiểm tra đối chiếu sự kiện → frame (`eyes_closed` không có frame `eye=open`; `yawn` có `>= 50%` frame `mouth=yawn`; `phone` có `>= 50%` frame `gaze=phone`), bỏ qua sự kiện đã bị bắt bởi `end_nho_hon_start`, `su_kien_qua_ngan` hoặc bản lặp bị che bởi `chong_lan`.
  - `frame_thieu_su_kien` (`cao`, `DMS`): dùng `runs()` kiểm tra đoạn liên tục `eye=closed` >= 16 frame, `mouth=yawn` >= 30 frame, `gaze=phone` >= 30 frame thiếu sự kiện phủ ít nhất 50% (chuẩn hoá `sorted(start, end)` để tránh cờ nhầm sự kiện gõ đảo).
  - `gia_tri_khong_hop_le` (`cao`, `DMS`): kiểm tra `eye`, `mouth`, `head`, `gaze` nằm ngoài `GIA_TRI` (kể cả giá trị rỗng) và gộp bằng `gop_frame()`.
  - `chong_lan` (`cao`, `DMS`): phát hiện hai sự kiện cùng loại trong cùng clip có khoảng `[start, end]` giao nhau.
- **`TODO-4` — `todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame)`**:
  - `ear_vs_nhan` (`tb`, `DMS × Bài 3`): tính EAR riêng từng mắt (`mattrai`, `matphai`), lấy trung vị khi `eye=open` của **chính clip đó** làm mức mở, gắn cờ đoạn liên tục >= 5 frame có `eye=open` mà `EAR < 45%` mức mở (gộp/khử trùng khi cả hai mắt cùng giảm).
- **Phần nâng cao (+2,5đ) — `tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame)`**:
  - `mar_vs_nhan` (`tb`, `DMS × Bài 3`): hiệu chỉnh ngưỡng từ baseline `mouth=closed` của clip (`max(0.50, base + 0.40)`) để bắt đoạn >= 10 frame MAR cao mà `mouth != yawn`, đồng thời tránh bẫy nói chuyện `talk`.
  - `lech_kich_ban` (`tb`, `DMS`, `vi_tri=""`): đối chiếu số sự kiện theo từng loại trong `events.csv` với `su_kien_ky_vong` của `kich_ban.csv` qua `manifest.csv`.

### 2. Kết quả kiểm thử trên `luyen/CAB-L01` và `tests/test_qc.py`
- `python -m unittest discover -s tests` (trên bản tích hợp `main`): **23/23** test đạt (`OK`).
- Chạy `src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` và `src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`:
  - Phần DMS phụ trách: bắt đúng **100%** (`CAB-L01-001` `ngap_lech`, `CAB-L01-003` `nham_khong_su_kien`, `CAB-L01-006` `end_nho_hon_start`, `CAB-L01-009` `nhan_mat_sai`, `CAB-L01-010` `su_kien_qua_ngan`), **0 cờ nhầm** trên ca đeo kính `CAB-L01-005` (`cab_9002`, EAR khi mở med = 0,216).
  - Bản tích hợp toàn nhóm trên `main`: đạt **40/40 điểm script bắt buộc** (Precision **92,9%**, Recall **100,0%** — 26/26 lỗi bắt buộc; Điểm cộng Recall **100,0%** — 5/5).

### 3. Xác nhận cờ DMS trên `lo/CAB-B01` và đối chiếu `ket-qua/issue_list.csv`
Đã chạy kiểm tra trên `lo/CAB-B01`, mở ảnh xác nhận bằng `src/xem.py ear` và `src/xem.py dms` (lưu tại `ket-qua/issue/dms_*.png`), và gửi **Phùng Danh Khoa** chuẩn hoá thành các mã **`I-020`–`I-028`** trong `ket-qua/issue_list.csv`:

| Mã issue | Clip | Vị trí (frame) | Quy tắc script | Bằng chứng ảnh / bảng | Quyết định & Việc cần làm |
| --- | --- | --- | --- | --- | --- |
| `I-020` | `cab_1001` | `286-348` *(cùng `226-288`)* | `su_kien_vs_frame` *(và `frame_thieu_su_kien`)* | `ket-qua/issue/dms_cab_1001_ear.png`, `ket-qua/issue/dms_cab_1001_f255.png` | `loi_that` — sự kiện `yawn` (dòng 3) đặt lệch +60 frame so với đoạn ngáp thật (`226-288`); dời sự kiện về `226-288`. |
| `I-021` | `cab_1002` | `120-269` | `end_nho_hon_start` | `dms/events.csv · row=4` (`ket-qua/issue/dms_cab_1002_ear.png`) | `loi_that` — sự kiện `phone` (dòng 4) gõ đảo `start=269, end=120`; đổi lại thành `start=120, end=269`. |
| `I-022` | `cab_1003` | `230-277` | `frame_thieu_su_kien` | `ket-qua/issue/dms_cab_1003_ear.png`, `ket-qua/issue/dms_cab_1003_f250.png` | `loi_that` — `eye=closed` liên tục 48 frame nhưng thiếu sự kiện `eyes_closed`; bổ sung sự kiện `230-277` (khớp kịch bản `DMS-03` cần 2 `eyes_closed`). |
| `I-023` | `cab_1003` | `154-171` | `ear_vs_nhan` | `ket-qua/issue/dms_cab_1003_ear.png`, `ket-qua/issue/dms_cab_1003_f160.png` | `loi_that` *(cờ đúng nhưng sửa khác chỗ)* — hai mắt đều mở (`eye=open` đúng), chỉ `mattrai` (14–21) bị xẹp do lóa trắng trên kính trái; giữ `eye=open` và sửa điểm Bài 3 `mattrai`. |
| `I-024` | `cab_1004` | `92-109` *(trong `70-109`)* | `ear_vs_nhan` *(và `su_kien_vs_frame`)* | `ket-qua/issue/dms_cab_1004_ear.png`, `ket-qua/issue/dms_cab_1004_f100.png` | `loi_that` — ảnh `f100` cho thấy cả hai mắt đều nhắm thật nhưng nhãn frame ghi `eye=open` từ `92-109`; sửa nhãn frame thành `eye=closed`. |
| `I-025` | `cab_1004` | `300-304` | `gia_tri_khong_hop_le` | `dms/frames.csv` (`cab_1004`, frame `300-304`, cột `gaze`; `dms_cab1004_f302_gaze_rong.png`) | `loi_that` — cột `gaze` bị bỏ trống 5 frame liên tiếp (`300-304`); điền `gaze=road`. |
| `I-026` | `cab_1005` | `141-146` | `su_kien_qua_ngan` *(và `lech_kich_ban`)* | `ket-qua/issue/dms_cab_1005_ear.png` | `loi_that` — chớp mắt 6 frame bị gán nhầm sự kiện `eyes_closed` (dòng 8, dư so với kịch bản `DMS-05`); xoá sự kiện dòng 8. |
| `I-027` | `cab_1007` | `150-194` | `chong_lan` *(và `lech_kich_ban`)* | `ket-qua/issue/dms_cab_1007_ear.png` | `loi_that` — hai sự kiện `eyes_closed` chồng nhau (dòng 9 `150-185` và dòng 10 `156-194`), dư 1 sự kiện so với `DMS-07`; giữ dòng 9 và xoá dòng 10. |
| `I-028` | `cab_1008` | `124-175` | `mar_vs_nhan` | `ket-qua/issue/dms_cab_1008_ear.png`, `ket-qua/issue/dms_cab_1008_f150.png` | `loi_that` — MAR tăng cao (~0,96, miệng há lớn ở `f150`) liên tục 52 frame nhưng `mouth` gán `talk`/`closed`; sửa `mouth=yawn` và bổ sung sự kiện `yawn`. |

### 4. Kiểm chéo `TODO-5` & Vị trí Bài 3 của Nguyễn Công Quý (`2A202603149`)
Đã kéo `main` mới nhất (`dbb2f4e`, gộp từ nhánh `feat/dms-bai3-quy` commit `b6da8c4`) và kiểm tra trực tiếp 3 tệp `src/qc_dms_bai3.py`, `ket-qua/prompt_ai.md`, `ket-qua/test_prompt_ai_bai3.py`:

- **Kiểm tra code `src/qc_dms_bai3.py`:**
  - `todo5_bai3_cau_truc`: cài đặt đủ 4 mã `trung_point_id` (xét theo từng `group`), `thieu_skeleton` (đếm theo dòng để tránh cờ nhầm bẫy khẩu trang `CAB-L01-012`), `occ_va_out` (so chuỗi `"1"`), và `dao_trai_phai` (tính trái/phải **theo ảnh** trên các điểm `outside == "0"` có toạ độ hợp lệ).
  - `tuychon_bai3_vi_tri`: cài đặt đủ `diem_ngoai_hop` (nới biên hộp mặt 5%), `nhay_diem` (ngưỡng > 10% bề rộng mặt, lọc bước quay về ở `f+1` và bỏ qua frame đã lỗi cấu trúc / điểm đã ngoài hộp để tránh cờ trùng), và `thu_tu_doc` (`muc="thap"`, bỏ qua `head == "up"` và giải thích rõ giới hạn camera táp-lô).
- **Kiểm tra `ket-qua/prompt_ai.md` & chạy `python ket-qua/test_prompt_ai_bai3.py`:**
  - Prompt đủ 4 phần theo mẫu, chỉ dùng schema và toạ độ giả danh hoá (`syn_*`), không rò rỉ ảnh/video thật.
  - Chạy trực tiếp `python ket-qua/test_prompt_ai_bai3.py`: **TẤT CẢ ĐẠT** — Bộ SAI **5/5** (`S1`–`S5`), Bộ ĐÚNG **0/5** cờ nhầm (`D1`–`D5`), Điểm cộng SAI **4/4** (`C1`–`C3`, `C7`) và ĐÚNG **0** cờ nhầm (`C4`–`C6`).
- **Đối chiếu thực tế trên `CAB-L01` và `CAB-B01`:**
  - `CAB-L01`: bắt đúng 3/3 lỗi Bài 3 bắt buộc (`CAB-L01-004` `dao_trai_phai`, `CAB-L01-007` `trung_point_id`, `CAB-L01-008` `occ_va_out`), 2/2 lỗi điểm cộng (`CAB-L01-002` `nhay_diem`, `CAB-L01-011` `diem_ngoai_hop`), **0 cờ nhầm** ở ca khẩu trang `CAB-L01-012`.
  - `CAB-B01` (`ket-qua/report_CAB-B01.csv`): phát hiện đủ 6 lỗi Bài 3 khớp `I-029`–`I-034` (`cab_1002` `30-60`, `cab_1005` `200-209`, `cab_1006` `20-80` & `220-230`, `cab_1007` `90-90`, `cab_1001` `180-180`), không sinh cờ nhầm `thu_tu_doc`.
- **Kết luận kiểm chéo:** **Đạt** (code bám sát guideline Day 21–22, bộ thử AI đầy đủ và có độ tin cậy cao, khớp đồng bộ với phần DMS `TODO-3`/`TODO-4`).

## Điều rút ra

1. **Không dùng ngưỡng EAR cố định — và phân biệt nhãn DMS sai với điểm Bài 3 sai bằng ảnh:**
   - Ở `cab_9002` (lô luyện) và `cab_1003` (lô chấm), người lái đeo kính nên mức EAR lúc mắt mở chỉ quanh `0,21` (thấp hơn người không đeo kính ~`0,30`). Nếu dùng ngưỡng cứng `0,20`, script sẽ gắn cờ nhầm hàng loạt frame mở mắt. Dùng trung vị `eye=open` của chính từng clip kết hợp ngưỡng `< 45%` đã loại bỏ hoàn toàn cờ nhầm này.
   - Khi `ear_vs_nhan` gắn cờ ở `cab_1003` (`154-171`) và `cab_1004` (`92-109`), nhìn biểu đồ EAR và ảnh frame mới thấy hai nguyên nhân đối lập:
     - Trên `cab_1003` (`dms_cab_1003_ear.png`, `dms_cab_1003_f160.png`), chỉ **một bên** `mattrai` tụt xuống ~`0,04` trong khi `matphai` vẫn ~`0,22`; ảnh `f160` cho thấy đốm lóa trắng trên gọng/tròng kính trái khiến bộ điểm Bài 3 (14–21) bị xẹp dù mắt đang mở. Đây là ca **"cờ đúng nhưng sửa khác chỗ"**: giữ nguyên nhãn `eye=open`, chỉ sửa tọa độ landmark Bài 3.
     - Ngược lại, trên `cab_1004` (`dms_cab_1004_f100.png`), **cả hai mắt** đều nhắm thật và tụt EAR đồng thời, nên lỗi thật nằm ở nhãn frame (`eye=open` phải sửa thành `eye=closed`).
2. **Hiệu chỉnh ngưỡng MAR theo từng clip để bắt ngáp bỏ sót mà không cờ nhầm khi nói chuyện:**
   - Trên `cab_1005` (`dms_cab_1005_ear.png`), các đoạn `mouth=talk` có MAR dao động `0,03–0,30`, dễ bị cờ nhầm nếu đặt ngưỡng MAR quá thấp. Khi đặt ngưỡng hiệu chỉnh từ baseline miệng đóng (`max(0.50, base + 0.40)`), script bỏ qua hoàn toàn các đoạn nói chuyện ở `cab_1005` nhưng vẫn bắt chính xác đoạn ngáp bỏ sót `124-175` trên `cab_1008` (`dms_cab_1008_ear.png`, `dms_cab_1008_f150.png`, MAR ~`0,96`).
