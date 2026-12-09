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
- `python -m unittest discover -s tests`: 8/8 test đạt (`OK`).
- Chạy `src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` và `src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`:
  - Bắt đúng **100%** các lỗi DMS thuộc phạm vi phụ trách: `CAB-L01-001` (`ngap_lech` · `cab_9001`), `CAB-L01-003` (`nham_khong_su_kien` · `cab_9002`), `CAB-L01-006` (`end_nho_hon_start` · `cab_9003`), `CAB-L01-009` (`nhan_mat_sai` · `cab_9004`), `CAB-L01-010` (`su_kien_qua_ngan` · `cab_9004`).
  - **0 cờ nhầm** trên ca hợp lệ `CAB-L01-005` (`cab_9002` đeo kính, EAR khi mở med=0,216) và 0 cờ nhầm DMS bắt buộc nào khác.

### 3. Xác nhận cờ DMS trên `lo/CAB-B01` và gửi QA Lead
Đã chạy `python src/kiem_cabin.py lo/CAB-B01 --out report.csv` và mở ảnh xác nhận bằng `src/xem.py ear` và `src/xem.py dms` (lưu ảnh tại `ket-qua/issue/dms_*.png`, gửi **Phùng Danh Khoa** tổng hợp vào `ket-qua/issue_list.csv` với mã `I-xxx`):

| Clip | Vị trí (frame) | Quy tắc script | Bằng chứng ảnh | Quyết định & Việc cần làm |
| --- | --- | --- | --- | --- |
| `cab_1001` | `226-288`, `286-348` | `frame_thieu_su_kien`, `su_kien_vs_frame` | `ket-qua/issue/dms_cab_1001_ear.png`, `ket-qua/issue/dms_cab_1001_f255.png` | `loi_that` — sự kiện `yawn` (dòng 3) đặt lệch 60 frame so với đoạn ngáp thật (`226-288`); dời sự kiện về `226-288`. |
| `cab_1002` | `120-269` | `end_nho_hon_start` | `ket-qua/issue/dms_cab_1002_ear.png` | `loi_that` — sự kiện `phone` (dòng 4) gõ đảo `start=269, end=120`; đổi lại thành `120-269`. |
| `cab_1003` | `154-171` | `ear_vs_nhan` | `ket-qua/issue/dms_cab_1003_ear.png`, `ket-qua/issue/dms_cab_1003_f160.png` | `loi_that` (cờ đúng nhưng sửa khác chỗ) — hai mắt đều mở (`eye=open` đúng), chỉ `mattrai` (14–21) bị xẹp do lóa trắng trên kính; giữ `eye=open` và sửa điểm Bài 3 `mattrai`. |
| `cab_1003` | `230-277` | `frame_thieu_su_kien` | `ket-qua/issue/dms_cab_1003_ear.png`, `ket-qua/issue/dms_cab_1003_f250.png` | `loi_that` — `eye=closed` liên tục 48 frame nhưng thiếu sự kiện `eyes_closed`; bổ sung sự kiện `230-277` (khớp kịch bản `DMS-03` cần 2 `eyes_closed`). |
| `cab_1004` | `70-109` (`92-109`) | `su_kien_vs_frame`, `ear_vs_nhan` | `ket-qua/issue/dms_cab_1004_ear.png`, `ket-qua/issue/dms_cab_1004_f100.png` | `loi_that` — ảnh `f100` cho thấy cả hai mắt đều nhắm thật nhưng nhãn frame ghi `eye=open` từ `92-109`; sửa nhãn frame thành `eye=closed`. |
| `cab_1004` | `300-304` | `gia_tri_khong_hop_le` | `dms/frames.csv` (`cab_1004`, frame `300-304`, cột `gaze`) | `loi_that` — thiếu giá trị cột `gaze` (chuỗi rỗng) trong 5 frame; kiểm tra video và điền lại nhãn `gaze`. |
| `cab_1005` | `141-146` | `su_kien_qua_ngan`, `lech_kich_ban` | `ket-qua/issue/dms_cab_1005_ear.png` | `loi_that` — chớp mắt 6 frame bị gán nhầm sự kiện `eyes_closed` (dòng 8, dư so với kịch bản `DMS-05`); xoá sự kiện dòng 8. |
| `cab_1007` | `150-194` | `chong_lan`, `lech_kich_ban` | `ket-qua/issue/dms_cab_1007_ear.png` | `loi_that` — hai sự kiện `eyes_closed` chồng nhau (dòng 9 `150-185` và dòng 10 `156-194`), dư 1 sự kiện so với `DMS-07`; giữ dòng 9 và xoá dòng 10. |
| `cab_1008` | `124-175` | `mar_vs_nhan` | `ket-qua/issue/dms_cab_1008_ear.png`, `ket-qua/issue/dms_cab_1008_f150.png` | `loi_that` — MAR tăng cao (~0,96, miệng há lớn ở `f150`) liên tục 52 frame nhưng `mouth` gán `talk`/`closed`; sửa nhãn `mouth=yawn` và xem xét bổ sung sự kiện `yawn`. |

### 4. Kiểm chéo nhánh `feat/dms-bai3-quy` (Nguyễn Công Quý)
- Đã kiểm tra commit hiện tại trên `origin/feat/dms-bai3-quy` (`ed12eac`): hiện nhánh mới có khung starter `src/qc_dms_bai3.py` (chưa triển khai logic `TODO-5` và phần nâng cao Vị trí Bài 3). Đã ghi nhận để thực hiện chạy thử và đối chiếu chéo ngay khi Quý push code hoàn chỉnh.

## Điều rút ra

1. **Không dùng ngưỡng EAR cố định — và phân biệt nhãn DMS sai với điểm Bài 3 sai bằng ảnh:**
   - Ở `cab_9002` (lô luyện) và `cab_1003` (lô chấm), người lái đeo kính nên mức EAR lúc mắt mở chỉ quanh `0,21` (thấp hơn người không đeo kính ~`0,30`). Nếu dùng ngưỡng cứng `0,20`, script sẽ gắn cờ nhầm hàng loạt frame mở mắt. Dùng trung vị `eye=open` của chính từng clip kết hợp ngưỡng `< 45%` đã loại bỏ hoàn toàn cờ nhầm này.
   - Khi `ear_vs_nhan` gắn cờ ở `cab_1003` (`154-171`) và `cab_1004` (`92-109`), nhìn biểu đồ EAR và ảnh frame mới thấy hai nguyên nhân đối lập:
     - Trên `cab_1003` (`dms_cab_1003_ear.png`, `dms_cab_1003_f160.png`), chỉ **một bên** `mattrai` tụt xuống ~`0,04` trong khi `matphai` vẫn ~`0,22`; ảnh `f160` cho thấy đốm lóa trắng trên gọng/tròng kính trái khiến bộ điểm Bài 3 (14–21) bị xẹp dù mắt đang mở. Đây là ca **"cờ đúng nhưng sửa khác chỗ"**: giữ nguyên nhãn `eye=open`, chỉ sửa tọa độ landmark Bài 3.
     - Ngược lại, trên `cab_1004` (`dms_cab_1004_f100.png`), **cả hai mắt** đều nhắm thật và tụt EAR đồng thời, nên lỗi thật nằm ở nhãn frame (`eye=open` phải sửa thành `eye=closed`).
2. **Hiệu chỉnh ngưỡng MAR theo từng clip để bắt ngáp bỏ sót mà không cờ nhầm khi nói chuyện:**
   - Trên `cab_1005` (`dms_cab_1005_ear.png`), các đoạn `mouth=talk` có MAR dao động `0,03–0,30`, dễ bị cờ nhầm nếu đặt ngưỡng MAR quá thấp. Khi đặt ngưỡng hiệu chỉnh từ baseline miệng đóng (`max(0.50, base + 0.40)`), script bỏ qua hoàn toàn các đoạn nói chuyện ở `cab_1005` nhưng vẫn bắt chính xác đoạn ngáp bỏ sót `124-175` trên `cab_1008` (`dms_cab_1008_ear.png`, `dms_cab_1008_f150.png`, MAR ~`0,96`).
