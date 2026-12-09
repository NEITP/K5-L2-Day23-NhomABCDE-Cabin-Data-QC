# Nhiệm vụ nhánh `feat/qa-khoa` — Phùng Danh Khoa (`2A202603206` · QA Lead)

## 1. Phạm vi phụ trách
- **Issue List (`ket-qua/issue_list.csv` — 25 điểm Rubric):**
  - Chủ trì gom, chuẩn hóa và xác nhận đủ **ít nhất 20 cờ** trên `lo/CAB-B01`, bắt buộc bao gồm **100% cờ OMS mức `cao`** do script nhóm tạo ra + mẫu DMS và Hồ sơ.
  - Quản lý thư mục ảnh cắt bằng chứng `ket-qua/issue/` (dùng đường dẫn tương đối từ gốc repo, vd `ket-qua/issue/oms_21_ann49.png`).
  - **Nhớ xóa 2 dòng ví dụ (`I-001`, `I-002`)** trong `ket-qua/issue_list.csv` trước khi nộp!
- **Hồ sơ Ô 4 & Quyết định lô (`report/team/group_report.md` — 20 điểm Rubric):**
  - Tổng hợp bảng thống kê khớp tuyệt đối với `ket-qua/report_CAB-B01.csv` bản cuối.
  - Mô tả rõ cách chọn mẫu kiểm tay, tính `precision ước lượng`, kiểm tay **mẫu ngoài cờ** (phối hợp với Quý cho DMS và tự kiểm mẫu ảnh OMS không bị cờ) để ước lượng tỷ lệ lỗi lọt.
  - Ghi thẳng thắn phần rủi ro script không thấy được & quy tắc còn báo nhầm nhiều.
  - Chốt quyết định lô (**Release / Hold / Rework**) cùng **Đinh Quốc Tiến**, dẫn đầy đủ mã issue (`I-xxx`) và danh sách việc phải xong trước khi gửi khách.
- **Test đối chứng & Kiểm chéo:**
  - Bổ sung unit test & ca hợp lệ đối chứng vào `tests/test_qc.py` cho 4 nhóm nâng cao (giúp ăn tối đa `1đ/nhóm` cho tiêu chí mẫu đối chứng & giải thích giới hạn).
  - Kiểm chéo `TODO-6`, `TODO-7` & các ca ngoại lệ OMS (bế trẻ, ghế trẻ em, khoanh tay) của **Trần Đình Quang Vinh**.

## 2. Tiêu chuẩn bắt buộc cho `ket-qua/issue_list.csv` (11 cột)
| Cột | Yêu cầu |
|---|---|
| `ma_issue` | `I-001`, `I-002`, … (đánh lại liên tục sau khi xóa 2 dòng ví dụ) |
| `phan` | `hoso`, `dms`, hoặc `oms` |
| `doi_tuong` | Khớp `report_CAB-B01.csv` (tên file / `person_id` / `ma_tran` / mã clip / `image_id`) |
| `vi_tri` | Khớp `report_CAB-B01.csv` (`ann=<id>`, `a-b`, tên cột, `<phu_kien>\|<light>`) |
| `anh_cat_hoac_toa_do` | OMS/DMS: đường dẫn tương đối `ket-qua/issue/...png` hoặc tọa độ; Hồ sơ: `ten_bang.csv · khoa_dong · cot` |
| `bai_phien_ban_dieu_khoan` | Ví dụ: `Bài 2 · Day22-OMS · chỉ tô pixel nhìn thấy` hoặc `Ô 2 · Day23 · kiểm phiếu` |
| `quyet_dinh` | Phân biệt rõ `loi_that` hay `hop_le` (giữ nguyên) |
| `viec_can_lam` | Hành động cụ thể (sửa nhãn, sửa điểm, cắt mặt nạ, tạm giữ clip, xóa clip rút đồng ý…) |
| `nguoi_xu_ly` | Tên/vai trò phụ trách sửa (Annotation team / Data Ops / Team model / QA) |
| `quy_tac_script` | Khớp đúng mã `quy_tac` trong `report_CAB-B01.csv` |
| `ghi_chu` | Chi tiết quan sát khi mở ảnh/bảng (nếu là cờ đúng nhưng sửa khác chỗ thì ghi rõ) |

## 3. Phân bổ nguồn cờ gom vào `ket-qua/issue_list.csv`
- **Toàn bộ cờ OMS mức `cao`:** Phùng Danh Khoa + Trần Đình Quang Vinh (mở ảnh bằng `python src/xem.py oms lo/CAB-B01 <image_id>`).
- **~5–6 cờ DMS (sự kiện, EAR):** nhận từ Trần Phạm Hoàng Phong (`src/xem.py ear` & `dms`).
- **~3–4 cờ Bài 3 (Landmark 50):** nhận từ Nguyễn Công Quý (`src/xem.py dms`).
- **~5–6 cờ Hồ sơ:** nhận từ Đinh Quốc Tiến (tên bảng, khóa dòng, cột).
- **Mẫu kiểm tay ngoài cờ (cho Mục 2 Ô 4):**
  - Chọn 5–8 ảnh OMS *không bị cờ* mở bằng `src/xem.py oms` để kiểm tra lỗi lọt (box lỏng, thiếu hẳn nhãn, nhầm thuộc tính…).
  - Nhận thêm kết quả kiểm 1–2 clip DMS *không bị cờ* từ Nguyễn Công Quý.

## 4. Lệnh chạy kiểm tra
```sh
python -m unittest discover tests
python src/xem.py oms lo/CAB-B01 1
```

## 5. Checklist hoàn thành nhánh
- [ ] Đủ **≥ 20 dòng** trong `ket-qua/issue_list.csv`, gồm **100% cờ OMS mức `cao`**, đã xóa 2 dòng ví dụ
- [ ] Có ảnh cắt/bằng chứng rõ ràng trong `ket-qua/issue/` (hoặc tọa độ / bảng-khóa-cột cho Hồ sơ)
- [ ] Hoàn thiện `report/team/group_report.md` với số liệu khớp tuyệt đối `ket-qua/report_CAB-B01.csv`
- [ ] Bổ sung test đối chứng vào `tests/test_qc.py`
- [ ] Kiểm chéo nhánh `feat/oms-vinh` của Trần Đình Quang Vinh
- [ ] Hoàn thiện `report/team/2A202603206_PhungDanhKhoa.md` và nộp riêng `local/tu_cham_2A202603206.csv` trên LMS
