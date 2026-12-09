# Báo cáo cá nhân · Day 23

- MSSV: 2A202603149
- Họ và tên: Nguyễn Công Quý
- Tên nhóm: NhomABCDE

## Phần việc và bằng chứng

**1. Code `TODO-5` + điểm cộng Vị trí Bài 3 — `src/qc_dms_bai3.py`** (nối sẵn vào `src/kiem_cabin.py`, chỉ dùng thư viện chuẩn)
- `todo5_bai3_cau_truc`: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` (mức `cao`, `bai="Bài 3"`, `vi_tri="s-e"` gộp bằng `gop_frame()` theo từng clip × quy tắc). Trái/phải tính **theo ảnh**, chỉ dùng điểm có `x` và `outside=="0"`; `thieu_skeleton` xét theo **dòng** nên khẩu trang (môi `outside=1` vẫn có dòng) không bị cờ.
- `tuychon_bai3_vi_tri`: `diem_ngoai_hop` (`tb`, nới biên hộp 5%), `nhay_diem` (`tb`, dịch trung bình skeleton `f-1→f` > 10% bề rộng mặt; chỉ báo frame đặt sai, bỏ bước "quay về" và bỏ frame đã có cờ cấu trúc), `thu_tu_doc` (`thap`, bỏ qua frame `head=up` — giới hạn camera táp-lô ghi trong docstring).
- Kết quả lô luyện (`python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`): bắt đúng **CAB-L01-004** `dao_trai_phai` (cab_9002 160-190), **007** `trung_point_id` (cab_9003 40-49), **008** `occ_va_out` (cab_9003 300-310); điểm cộng **002** `nhay_diem` (cab_9001 150-150) và **011** `diem_ngoai_hop` (cab_9004 260-260) → Bài 3 bắt buộc 3/3, điểm cộng Vị trí Bài 3 2/2, precision điểm cộng 100%; **0 cờ nhầm trên bẫy 012** (khẩu trang) và "Cờ không khớp đáp án nào: 0". `pytest`: 8 passed.
- Code được kiểm lại độc lập: kết quả trùng 100% với một bản tham chiếu viết riêng; thử thêm ca biên (x không phải số, thiếu dòng frames, hộp mặt rộng 0, frame không có dòng điểm, nhảy 1 frame / dịch 2 frame) không lỗi.

**2. Quy tắc nhờ AI — `ket-qua/prompt_ai.md` + `ket-qua/test_prompt_ai_bai3.py`**
- Prompt 4 phần (Dữ liệu vào: schema `face_points.csv`/`frames.csv`, dữ liệu giả danh `syn_*`, không ảnh mặt; Quy tắc chép từ guideline; Kết quả ra theo `docs/ma-quy-tac.md`; Ràng buộc).
- Chạy thật `python ket-qua/test_prompt_ai_bai3.py`: **5 ca sai → 5/5 cờ đúng mã và vị trí**, **5 ca đúng → 0 cờ** (gồm khẩu trang outside=1 còn dòng, occluded=1 đơn lẻ, outside=1 còn x cũ); điểm cộng 4/4 ca sai đạt, 3 ca hợp lệ (dịch 8 px, biên hộp 3 px, `head=up`) 0 cờ → "KẾT LUẬN: TẤT CẢ ĐẠT".
- Chỗ phải sửa code AI (mục C): `chi_tiet` của 3 quy tắc điểm cộng bị rác do lưu chuỗi thay vì tuple `(kiểu, số đo)`; `nhay_diem` cờ trùng ở frame quay về và ở biên đoạn đảo trái/phải (cab_9001 151, cab_9002 160/191) → sửa cho "1 lỗi = 1 mã". Bộ thử được kiểm bằng 9 đột biến lỗi AI điển hình, đột biến nào cũng bị ít nhất 1 ca bắt.

**3. Kiểm tay cờ Bài 3 trên `lo/CAB-B01` — `ket-qua/bai3_kiem_tay_Quy.md`, ảnh cắt `ket-qua/issue/bai3_*.png`**
- Script ra **6 cờ Bài 3**; mở từng frame bằng `src/xem.py dms` (kèm frame đối chứng trước đoạn lỗi): **6/6 là lỗi thật** → dòng issue đề xuất gửi Phùng Danh Khoa:
  - `Q3-01` cab_1002 30-60 `dao_trai_phai` (điểm "…trai" nằm bên phải ảnh)
  - `Q3-02` cab_1005 200-209 `trung_point_id` (point 20 hai lần, thiếu 21)
  - `Q3-03` cab_1006 20-80 `thieu_skeleton` (không có dòng longmayphai dù ảnh thấy rõ lông mày)
  - `Q3-04` cab_1006 220-230 `occ_va_out` (point 27)
  - `Q3-05` cab_1007 90 `diem_ngoai_hop` (point 11 ra nền, ngoài hộp mặt)
  - `Q3-06` cab_1001 180 `nhay_diem` (môi ngoài lệch 45 px trong 1 frame)
  - Ca hợp lệ đối chứng: `Q3-07` cab_1006 122-188 mặt ngửa DMS-06 (không cờ `thu_tu_doc`), `Q3-08` cab_1007 khẩu trang (không cờ `thieu_skeleton`).
  - *(Mã chính thức trong `ket-qua/issue_list.csv`: Q3-01→I-029, Q3-02→I-030, Q3-03→I-031, Q3-04→I-032, Q3-05→I-033, Q3-06→I-034.)*
- Kiểm tay 2 clip **không bị cờ Bài 3** (cab_1003 đeo kính, cab_1008 trong hầm; 6 frame): 0 lỗi cấu trúc Bài 3, nhưng tìm thêm 2 lỗi lọt: `Q3-09`/**I-023** cab_1003 154-171 điểm mắt trái dẹp do lóa kính (chỉ `ear_vs_nhan` bắt được), `Q3-10`/**I-028** cab_1008 122-177 ngáp không gán (chỉ `mar_vs_nhan` bắt được) → gửi Khoa cho mục ước lượng lỗi lọt Ô 4.

**4. Kiểm chéo `TODO-3`, `TODO-4`, MAR/kịch bản của Trần Phạm Hoàng Phong** (`src/qc_dms_ev_ear.py`; chi tiết mục 4 trong `ket-qua/bai3_kiem_tay_Quy.md`)
- Lần 1 (commit `c8a4d77`): code còn khung `pass` → chưa chấp nhận; đã lập checklist + bảng kỳ vọng (0 cờ nhầm `ear_vs_nhan` trên cab_9002, bỏ qua sự kiện ngắn, bắt đủ cab_1003/1004/1008).
- Lần 2 (commit `2cb65ed`, đã merge vào `main`): pull `main` mới nhất, đọc code và chạy lại theo checklist:
  - CAB-L01: bắt đúng **001** (`su_kien_vs_frame` 156-213 + `frame_thieu_su_kien` 56-113), **003** (`frame_thieu_su_kien` 80-123), **009** (`ear_vs_nhan` 142-159); **0 cờ `ear_vs_nhan` trên cab_9002** (bẫy kính 005, ngưỡng 45% trung vị theo clip, không dùng 0,2); sự kiện ngắn 48-53 chỉ còn `su_kien_qua_ngan`. `cham_report`: bắt buộc 26/26, điểm script 40/40. `pytest` 23 passed.
  - CAB-B01: cab_1003 `frame_thieu_su_kien` 230-277 + `ear_vs_nhan` 154-171 chỉ mattrai (I-022, I-023); cab_1004 `su_kien_vs_frame` 70-109 + `ear_vs_nhan` 92-109 + `gia_tri_khong_hop_le` 300-304 (I-024, I-025); cab_1008 `mar_vs_nhan` 124-175 (I-028); cab_1005 141-146 không bị cờ nhầm `su_kien_vs_frame` (I-026).
- **Kết luận: Đạt.** Góp ý nhỏ không chặn: `chi_tiet` của `ear_vs_nhan` nên ghi thêm ngưỡng và nhắc kiểm "nhãn sai hay điểm sai" (ca lóa kính cab_1003 → I-023 sửa điểm, giữ `eye=open`).
- Mã issue chính thức của phần Bài 3 do tôi xác nhận (Khoa gom vào `ket-qua/issue_list.csv`): Q3-01…Q3-06 → **I-029…I-034**, Q3-09 → **I-023**, Q3-10 → **I-028**.

## Điều rút ra

**Một cờ đúng chưa chắc đã chỉ đúng chỗ phải sửa — và cờ "không ra" chưa chắc là sạch.** Trên clip đeo kính `cab_1003`, TODO-5 không cờ gì cả vì 50 điểm vẫn đủ 7 skeleton, đúng phía theo ảnh, nằm trong hộp mặt và không nhảy. Khi kiểm tay clip "không bị cờ", tôi mở frame 160 và phóng to: mắt bên trái ảnh vẫn **mở** (thấy con ngươi), nhưng 8 điểm 14–21 bị dẹp thành một đường cạnh vệt lóa trên tròng kính. EAR của mắt đó tụt dưới 45% trung vị trong 154–171, nên cờ `ear_vs_nhan` (TODO-4) sẽ đúng — nhưng hành động là **sửa điểm Bài 3, giữ `eye=open`**, không phải sửa nhãn mắt như ca `nhan_mat_sai` của cab_1004. Tôi đã ghi rõ điều này trong `Q3-09` và trong checklist kiểm chéo cho Phong.

Hai bẫy Bài 3 khác cũng chỉ xử lý được nhờ đọc guideline thay vì để AI đoán: (1) khẩu trang — môi `outside=1`, `x` rỗng nhưng vẫn có dòng → `thieu_skeleton` phải đếm theo dòng, không theo điểm thấy được (bẫy CAB-L01-012, ca D2 trong bộ thử, cab_1007 trên lô chấm); (2) mặt ngửa với camera táp-lô (DMS-06, cab_1006 122–188) làm mũi chiếu lên trên mắt — hợp lệ, nên `thu_tu_doc` chỉ để mức `thap` và bỏ qua frame `head=up`. Giới hạn còn lại: quy tắc này tin vào nhãn `head`; nếu frame thật sự sai thứ tự lại bị gán nhầm `head=up` thì sẽ lọt, nên khi làm Ô 4 nhóm cần kiểm mẫu vài frame `head=up` bằng `xem.py`.
