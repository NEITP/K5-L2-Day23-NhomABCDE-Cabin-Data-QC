# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: NhomABCDE
- Level/lớp: K5 · L2
- URL fork public: https://github.com/NEITP/K5-L2-Day23-NhomABCDE-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603028 | Đinh Quốc Tiến (Lead) | Setup fork, tích hợp `src/kiem_cabin.py`, TODO-1, TODO-2, Danh tính nâng cao (`src/qc_hoso.py`), xác nhận cờ Hồ sơ, soát nộp | Trần Đình Quang Vinh |
| 2A202603041 | Trần Đình Quang Vinh | TODO-6 (Bài 2 mặt nạ), TODO-7 (Bài 4 pose), OMS nâng cao (`src/qc_oms.py`), xác nhận cờ OMS mức cao cùng QA Lead | Phùng Danh Khoa |
| 2A202603198 | Trần Phạm Hoàng Phong | TODO-3 (sự kiện ↔ frame), TODO-4 (EAR theo clip), MAR & kịch bản (`src/qc_dms_ev_ear.py`), xác nhận cờ DMS | Nguyễn Công Quý |
| 2A202603149 | Nguyễn Công Quý | TODO-5 (Bài 3 cấu trúc), Vị trí Bài 3 (`src/qc_dms_bai3.py`), `ket-qua/prompt_ai.md` (5 sai / 5 đúng), xác nhận cờ Bài 3 & mẫu DMS ngoài cờ | Trần Phạm Hoàng Phong |
| 2A202603206 | Phùng Danh Khoa | QA Lead: tổng hợp `ket-qua/issue_list.csv`, xác nhận cờ OMS mức cao & mẫu OMS ngoài cờ, viết Ô 4 (`report/team/group_report.md`), test đối chứng | Đinh Quốc Tiến |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Đinh Quốc Tiến | Fork public, merge đủ 5 nhánh vào `main`, `src/kiem_cabin.py` + 4 mô-đun `src/qc_*.py`, `CAB-L01`: recall 100,0%, precision 92,9% (40/40đ) + 5/5 điểm cộng, `23/23` unit tests PASS |
| Đối chiếu cờ DMS, OMS và hồ sơ | Phùng Danh Khoa (chủ trì) cùng cả nhóm | `ket-qua/issue_list.csv` (48 dòng `I-001`–`I-048`, đủ 11/11 OMS mức `cao`), `ket-qua/issue/` (33 ảnh chuẩn), `ket-qua/prompt_ai.md` + `ket-qua/test_prompt_ai_bai3.py` (5/5 sai, 0/5 đúng) |
| Tổng hợp Ô 4 và quyết định lô | Phùng Danh Khoa & Đinh Quốc Tiến | `report/team/group_report.md` (khớp 73/73 cờ, 49 `cao`, precision mẫu 89,6%, quyết định **Rework** dẫn mã `I-001`–`I-048`) |
| Soát fork và hồ sơ nộp | Đinh Quốc Tiến & Phùng Danh Khoa | `ket-qua/report_CAB-B01.csv` (73 cờ, khớp bản tái tạo), nguyên vẹn `lo/` & `luyen/`, đủ 5 báo cáo cá nhân trong `report/team/`, 5 tệp Ô 5 nộp riêng trên LMS |
