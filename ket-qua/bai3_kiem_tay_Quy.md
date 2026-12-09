# Kiểm tay Bài 3 trên `lo/CAB-B01` + kiểm chéo nhánh Phong — Nguyễn Công Quý (2A202603149)

> Người kiểm: Nguyễn Công Quý · Nhóm NhomABCDE · Script: `src/qc_dms_bai3.py` (TODO-5 + điểm cộng Vị trí Bài 3), nhánh `feat/dms-bai3-quy`.
> Ảnh xác nhận mở bằng `python src/xem.py dms lo/CAB-B01 <clip> <frame>`, cắt vùng mặt (phóng 2×) lưu ở `ket-qua/issue/bai3_<clip>_f<frame>_<loại>.png`.
> Ảnh là hình mô phỏng của lô; **không dán ảnh/video vào AI hay web bên ngoài** — chỉ xem cục bộ.

## 1. Kết quả máy quét Bài 3 trên CAB-B01

Lệnh: `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` → **6 cờ Bài 3** (4 `cao` + 2 `tb`, 0 `thap`).

| # | clip | vi_tri | quy_tac | muc | chi_tiet (rút gọn) | Mở frame | Kết luận |
|---|---|---|---|---|---|---|---|
| 1 | cab_1002 | 30-60 | `dao_trai_phai` | cao | x̄ mattrai=703 ≥ x̄ matphai=589; x̄ longmaytrai=711 ≥ x̄ longmayphai=580 | f45 (+ f29 đối chứng) | **Lỗi thật** |
| 2 | cab_1005 | 200-209 | `trung_point_id` | cao | group F1: point 20 xuất hiện 2 lần | f205 (+ f199 đối chứng) | **Lỗi thật** |
| 3 | cab_1006 | 20-80 | `thieu_skeleton` | cao | thiếu skeleton longmayphai (45/50 dòng) | f50 (+ f19 đối chứng) | **Lỗi thật** |
| 4 | cab_1006 | 220-230 | `occ_va_out` | cao | point 27 vừa Occluded vừa Outside | f225 | **Lỗi thật** |
| 5 | cab_1007 | 90-90 | `diem_ngoai_hop` | tb | point 11 = (852,448) ngoài hộp (525,266)-(774,506) | f90 (+ f89 đối chứng) | **Lỗi thật** |
| 6 | cab_1001 | 180-180 | `nhay_diem` | tb | moingoai dịch 45px > 25px (w=248) | f180 (+ f179 đối chứng) | **Lỗi thật** |

Tỉ lệ xác nhận: **6/6 cờ Bài 3 là lỗi thật, 0 cờ nhầm**. Kết quả trùng khớp 100% với một bản cài đặt tham chiếu độc lập do người kiểm tự viết (chỉ để đối chiếu, không nộp).

## 2. Dòng issue đề xuất (dán vào `ket-qua/issue_list.csv` — Phùng Danh Khoa đánh lại mã `I-xxx`)

Cột theo `mau/issue_list.csv`. Mã `Q3-xx` là mã tạm của Quý.

```csv
ma_issue,phan,doi_tuong,vi_tri,anh_cat_hoac_toa_do,bai_phien_ban_dieu_khoan,quyet_dinh,viec_can_lam,nguoi_xu_ly,quy_tac_script,ghi_chu
Q3-01,dms,cab_1002,30-60,ket-qua/issue/bai3_cab_1002_f45_dao_trai_phai.png,"Bài 3 · Day21 · Facial Landmark 50: trái/phải tính theo ẢNH (mattrai 14–21, longmaytrai 0–4 nằm bên trái ảnh)",loi_that,"đổi lại Point ID theo ảnh cho 31 frame 30–60: 14–21↔22–29 và 0–4↔5–9",Nhóm gán nhãn DMS (Quý theo dõi),dao_trai_phai,"f45: điểm xanh (...trai) nằm bên PHẢI ảnh; f29 đúng (bai3_cab_1002_f29_doi_chung.png); f30 x̄ mattrai=703 ≥ x̄ matphai=589"
Q3-02,dms,cab_1005,200-209,ket-qua/issue/bai3_cab_1005_f205_trung_point_id.png,"Bài 3 · Day21 · Facial Landmark 50: mỗi Point ID đúng 1 lần trong một group (mattrai 14–21 vòng kín)",loi_that,"sửa Point ID thứ hai của 20 thành 21 (khoé dưới mắt trái ảnh; f200 tại (564.7,341.4)) cho 10 frame 200–209",Nhóm gán nhãn DMS (Quý theo dõi),trung_point_id,"group F1 có 2 điểm 20 và thiếu 21; f199 đủ 14–21 (bai3_cab_1005_f199_doi_chung.png)"
Q3-03,dms,cab_1006,20-80,ket-qua/issue/bai3_cab_1006_f50_thieu_skeleton.png,"Bài 3 · Day21 · Facial Landmark 50: đủ 7 skeleton mỗi frame; điểm bị che vẫn phải có dòng (Occluded/Outside), không được bỏ dòng",loi_that,"gán bổ sung 5 điểm longmayphai (5–9) cho 61 frame 20–80",Nhóm gán nhãn DMS (Quý theo dõi),thieu_skeleton,"ảnh f50 vẫn thấy rõ lông mày bên phải ảnh nhưng không có dòng 5–9 (45/50 dòng); f19 đủ 7 skeleton (bai3_cab_1006_f19_doi_chung.png). Không phải bẫy khẩu trang (người không đeo khẩu trang)"
Q3-04,dms,cab_1006,220-230,ket-qua/issue/bai3_cab_1006_f225_occ_va_out.png,"Bài 3 · Day21 · Facial Landmark 50: Occluded và Outside loại trừ nhau — chọn một trạng thái",loi_that,"point 27 nằm trong khung hình, trong mắt phải ảnh → đặt outside=0; ảnh không thấy vật che nên xem lại occluded (đề xuất 0)",Nhóm gán nhãn DMS (Quý theo dõi),occ_va_out,"11 frame 220–230, point 27 (matphai) occluded=1 và outside=1; ảnh f225 điểm 27 vẽ vòng rỗng ngay trên mắt"
Q3-05,dms,cab_1007,90-90,ket-qua/issue/bai3_cab_1007_f90_diem_ngoai_hop.png,"Bài 3 · Day21 · Facial Landmark 50: điểm Visible phải nằm trên mặt (trong hộp mặt)",loi_that,"đặt lại point 11 (sống mũi) giữa điểm 10 và 12, khoảng (649,353) như f89",Nhóm gán nhãn DMS (Quý theo dõi),diem_ngoai_hop,"f90 point 11=(852,448) nằm ngoài hộp mặt (525,266)-(774,506), lệch hẳn ra nền; f89 đúng (bai3_cab_1007_f89_doi_chung.png). Clip khẩu trang: 12,13 occluded và môi outside=1 là hợp lệ"
Q3-06,dms,cab_1001,180-180,ket-qua/issue/bai3_cab_1001_f180_nhay_diem.png,"Bài 3 · Day21 · Facial Landmark 50: điểm bám đúng vị trí bộ phận từng frame (nhảy > 10% bề rộng mặt giữa 2 frame là bất thường)",loi_that,"đặt lại 12 điểm moingoai (30–41) của frame 180 theo môi thật (nội suy f179/f181)",Nhóm gán nhãn DMS (Quý theo dõi),nhay_diem,"f180 môi ngoài lệch lên-phải 45px (> 25px = 10% w) trong khi môi trong 42–49 và miệng thật đứng yên; f179 đúng (bai3_cab_1001_f179_doi_chung.png)"
```

### Ca hợp lệ đã mở để đối chứng (script KHÔNG cờ — đúng)

```csv
ma_issue,phan,doi_tuong,vi_tri,anh_cat_hoac_toa_do,bai_phien_ban_dieu_khoan,quyet_dinh,viec_can_lam,nguoi_xu_ly,quy_tac_script,ghi_chu
Q3-07,dms,cab_1006,122-188,ket-qua/issue/bai3_cab_1006_f150_thu_tu_doc_hop_le.png,"Bài 3 × DMS-06 · ngẩng đầu nhìn trần với camera táp-lô",hop_le,giữ nguyên,—,thu_tu_doc (không cờ),"67 frame thứ tự dọc mắt<mũi<miệng bị đảo nhưng head=up, kịch bản DMS-06 camera táp-lô: mặt ngửa làm mũi chiếu lên trên mắt là hợp lệ; script bỏ qua frame head=up và chỉ để muc=thap"
Q3-08,dms,cab_1007,0-359,ket-qua/issue/bai3_cab_1007_f200_khong_co.png,"Bài 3 · khẩu trang: môi Outside, mouth=occluded",hop_le,giữ nguyên,—,thieu_skeleton (không cờ),"P038 đeo khẩu trang: 20 dòng môi (30–49) outside=1, x rỗng nhưng vẫn có dòng → không phải thiếu skeleton (giống bẫy CAB-L01-012)"
```

## 3. Kiểm tay clip DMS KHÔNG bị cờ Bài 3 (cho Ô 4 — ước lượng lỗi lọt)

Chọn mẫu: 2 clip không có cờ Bài 3 nào và khác điều kiện nhau — `cab_1003` (đeo kính, ban ngày, DMS-03) và `cab_1008` (trong hầm, nhìn điện thoại, DMS-08); mỗi clip mở 3 frame rải đầu/giữa/cuối (6 frame). Sau khi thấy dấu hiệu, mở thêm biểu đồ EAR/MAR để khoanh đoạn.

| clip | frame mở | Ảnh | Bài 3 (50 điểm) | Ghi nhận khác |
|---|---|---|---|---|
| cab_1003 | 30, 300 | `bai3_cab_1003_f30_khong_co.png`, `bai3_cab_1003_f300_khong_co.png` | đủ 7 skeleton, trái/phải đúng theo ảnh, điểm bám mặt | — |
| cab_1003 | 160 | `bai3_cab_1003_f160_diem_mat_sai_loa.png` | **lỗi điểm lọt**: mắt trái ảnh vẫn MỞ (thấy con ngươi) nhưng 8 điểm 14–21 dẹp thành 1 đường; có vệt lóa trên tròng kính trái | EAR mattrai < 45% trung vị trong **154–171** (18 frame, eye=open). Nhãn `eye=open` đúng → **sửa điểm Bài 3, không sửa nhãn** |
| cab_1008 | 50, 250 | `bai3_cab_1008_f50_khong_co.png`, `bai3_cab_1008_f250_khong_co.png` | đúng (head=down: điểm 13 sát môi trên nhưng vẫn ở trên 33 — hợp lệ) | — |
| cab_1008 | 150 | `bai3_cab_1008_f150_ngap_bo_sot.png` | điểm môi đúng (bám miệng há to) | **lỗi nhãn lọt (ngoài Bài 3)**: miệng há to kiểu ngáp, MAR > 3× nền trong **122–177** (56 frame ≥ 30) nhưng `mouth=closed/talk` và không có sự kiện yawn |

**Kết luận cho Ô 4:**
- Trong 6 frame mẫu của 2 clip không bị cờ: **0 lỗi cấu trúc Bài 3** (trùng ID / thiếu skeleton / Occ+Out / đảo trái-phải / ngoài hộp / nhảy) → quy tắc cấu trúc TODO-5 có vẻ không lọt.
- Nhưng có **1 lỗi điểm Bài 3 lọt khỏi quy tắc Bài 3**: `cab_1003 154-171` (điểm mắt dẹp do lóa kính). TODO-5 không bắt được vì điểm vẫn đủ, đúng phía, trong hộp, không nhảy đột ngột. Chỉ `ear_vs_nhan` (TODO-4, Phong) bắt được → khi xử lý cờ đó phải ghi "sửa điểm", không sửa `eye`.
- Có **1 lỗi nhãn frame lọt**: `cab_1008 122-177` ngáp không gán (DMS-08 kỳ vọng `phone=2`, nên `lech_kich_ban` cũng không bắt). Chỉ `mar_vs_nhan` (điểm cộng của Phong) bắt được.
- Ước lượng: 2 lỗi / 2 clip "sạch Bài 3" → mỗi clip DMS còn khoảng ~1 lỗi mà quy tắc cấu trúc Bài 3 không thấy; các lỗi này nằm ở **độ chính xác vị trí điểm** và **nhãn frame**, cần TODO-4 + MAR + mở ảnh mẫu.

Dòng issue đề xuất cho 2 lỗi lọt (để Khoa cân nhắc đưa vào issue_list):

```csv
ma_issue,phan,doi_tuong,vi_tri,anh_cat_hoac_toa_do,bai_phien_ban_dieu_khoan,quyet_dinh,viec_can_lam,nguoi_xu_ly,quy_tac_script,ghi_chu
Q3-09,dms,cab_1003,154-171,ket-qua/issue/bai3_cab_1003_f160_diem_mat_sai_loa.png,"DMS × Bài 3 · EAR theo từng người; đeo kính bị lóa — điểm mắt phải bám mí thật",loi_that,"đặt lại 8 điểm mattrai 14–21 theo mí mắt thật cho 18 frame; giữ eye=open",Nhóm gán nhãn DMS (Quý theo dõi),ear_vs_nhan (TODO-4),"kiểm tay clip không bị cờ Bài 3; mắt trái ảnh vẫn mở nhưng điểm dẹp; cờ đúng nhưng sửa ĐIỂM chứ không sửa nhãn"
Q3-10,dms,cab_1008,122-177,ket-qua/issue/bai3_cab_1008_f150_ngap_bo_sot.png,"DMS · Day21: ngáp ≥ 1 s (≥ 30 frame) → mouth=yawn + sự kiện yawn",loi_that,"sửa mouth=yawn cho 122–177 và thêm sự kiện yawn 122–177; báo team kịch bản (DMS-08 không kỳ vọng ngáp)",Nhóm gán nhãn DMS (Phong theo dõi),mar_vs_nhan (điểm cộng),"kiểm tay clip không bị cờ Bài 3; MAR môi trong > 3× nền lúc mouth=closed"
```

## 4. Kiểm chéo nhánh `origin/feat/dms-ev-ear-phong` (TODO-3, TODO-4 của Trần Phạm Hoàng Phong)

Cách kiểm: `git fetch` rồi `git show origin/feat/dms-ev-ear-phong:src/qc_dms_ev_ear.py` (không checkout, không sửa nhánh của Phong).

**Trạng thái tại commit `c8a4d77`:** nhánh mới có khung — `todo3_dms_su_kien_vs_frame`, `todo4_dms_ear`, `tuychon_dms_mar_kich_ban` đều chỉ có `pass`; `src/kiem_cabin.py` đã nối sẵn lời gọi sang `qc_dms_ev_ear`. ⇒ Chưa có code để chạy thử; dưới đây là **checklist review + kỳ vọng kiểm thử cụ thể** để Phong tự đối chiếu và để Quý kiểm lại khi Phong đẩy code.

### 4.1 Checklist review code

- [ ] `vi_tri` dạng `"s-e"`, gộp bằng `gop_frame()`; `phan="dms"`, `doi_tuong=clip`; `muc`/`bai` đúng TASK_Phong (`ear_vs_nhan` = `tb`, `"DMS × Bài 3"`).
- [ ] TODO-3 chỉ xét sự kiện hợp lệ `end >= start` (sự kiện đảo đã có `end_nho_hon_start` ở checker cơ bản → không cờ trùng).
- [ ] `frame_thieu_su_kien`: dùng `runs()`, ngưỡng `SO_FRAME_TOI_THIEU`; "được phủ" = có sự kiện **cùng loại** phủ ≥ 50% đoạn (sắp lại `start/end` trước khi tính giao).
- [ ] `gia_tri_khong_hop_le`: tính cả giá trị rỗng `""` (CAB-B01 có `gaze=""`).
- [ ] `chong_lan`: chỉ cùng loại, `max(s1,s2) <= min(e1,e2)`.
- [ ] TODO-4: EAR lấy từ `diem_dung_duoc` (chỉ điểm có toạ độ, `outside=="0"`); bỏ `None`; **trung vị theo từng clip, từng mắt**, chỉ trên frame `eye=="open"`; đoạn ≥ 5 frame liên tiếp `eye=="open"` và `ear < 0.45*med`; khử trùng khi hai mắt cùng thấp trong cùng đoạn.
- [ ] **Không** còn ngưỡng cố định `0.2` ở bất kỳ đâu.
- [ ] Không làm hỏng dữ liệu dùng chung: `diem_dung_duoc` dùng `L["diem"][...]` trên `defaultdict` → gọi cho frame không có điểm sẽ tạo khoá rỗng; TODO-5 của Quý đã chịu được (coi là thiếu skeleton thật), nhưng nên chỉ gọi cho frame có trong `frames.csv`.
- [ ] Mỗi cờ EAR là câu hỏi: nhãn sai (mắt nhắm thật) **hay** điểm Bài 3 sai (lóa kính) → ghi rõ trong `chi_tiet` mắt nào, trung vị, ngưỡng.

### 4.2 Kỳ vọng trên lô luyện CAB-L01 (đã tính bằng bản tham chiếu độc lập của Quý)

| Mã đáp án | Phải ra | Ghi chú |
|---|---|---|
| CAB-L01-001 `ngap_lech` cab_9001 56-213 | `su_kien_vs_frame` cab_9001 156-213 **và/hoặc** `frame_thieu_su_kien` cab_9001 56-113 | yawn 156–213 có 0/58 frame `mouth=yawn`; ngáp thật 56–113 (58 frame) không có sự kiện |
| CAB-L01-003 `nham_khong_su_kien` cab_9002 80-123 | `frame_thieu_su_kien` cab_9002 80-123 | 44 frame `eye=closed` ≥ 16, không có eyes_closed phủ |
| CAB-L01-009 `nhan_mat_sai` cab_9004 142-159 | `ear_vs_nhan` cab_9004 142-159 (+ có thể `su_kien_vs_frame` 120-159) | trung vị mở ≈ 0,300/0,306 → ngưỡng ≈ 0,135; 18 frame `eye=open` EAR ≈ 0,02–0,05 |
| **CAB-L01-005 `ear_thap_do_kinh` (bẫy) cab_9002** | **0 cờ `ear_vs_nhan` trên cab_9002** | đeo kính: trung vị EAR mở chỉ **0,216**; ngưỡng 0,45×0,216 ≈ 0,097 → không frame nào; nếu dùng ngưỡng cố định 0,2 sẽ cờ nhầm **81** frame (matphai) / **75** frame (mattrai) |
| CAB-L01-010 `su_kien_qua_ngan` cab_9004 48-53 | (checker cơ bản) | ⚠️ `su_kien_vs_frame` sẽ cũng bắn ở 48-53 vì có 1 frame `open` → **cờ nhầm** (không có đáp án `su_kien_vs_frame` ở đó). Gợi ý: bỏ qua sự kiện ngắn hơn `SO_FRAME_TOI_THIEU` (đã có cờ `su_kien_qua_ngan`) |
| CAB-L01-006 `end_nho_hon_start` cab_9003 | (checker cơ bản) | TODO-3 phải bỏ qua sự kiện đảo |

Mục tiêu sau TODO-3/4 trên CAB-L01: thêm 3 lỗi bắt buộc (001, 003, 009) mà không thêm cờ nhầm; Bài 3 hiện đã 3/3 bắt buộc + 2/2 điểm cộng, 0 cờ không khớp.

### 4.3 Kỳ vọng trên lô chấm CAB-B01 (để Phong mở ảnh xác nhận)

| clip | Kỳ vọng | Lưu ý |
|---|---|---|
| cab_1001 | `su_kien_vs_frame` 286-348 (yawn chỉ 3/63 frame `yawn`) + `frame_thieu_su_kien` 226-288 | giống `ngap_lech` của lô luyện |
| cab_1003 (đeo kính) | `frame_thieu_su_kien` 230-277 (eyes_closed 48 frame, DMS-03 kỳ vọng 2 lần nhắm, chỉ có 1 sự kiện); `ear_vs_nhan` **154-171 chỉ mattrai** | trung vị mở 0,210 → ngưỡng cố định 0,2 sẽ cờ nhầm 67–86 frame. Đoạn 154–171: **mắt vẫn mở trong ảnh**, điểm 14–21 dẹp do lóa kính → cờ đúng nhưng **sửa điểm, không sửa nhãn** (xem Q3-09) |
| cab_1004 | `su_kien_vs_frame` 70-109 + `ear_vs_nhan` 92-109 (cả 2 mắt; 18 frame `open` EAR ≈ 0,02) ; `gia_tri_khong_hop_le` 300-304 (`gaze=""`) | 92–109 giống `nhan_mat_sai` lô luyện → mở ảnh xem mắt nhắm thật |
| cab_1005 | sự kiện eyes_closed 141-146 (6 frame) → `su_kien_qua_ngan` (cơ bản) | ⚠️ tránh cờ trùng/nhầm `su_kien_vs_frame` 141-146 |
| cab_1007 | `chong_lan` 150-185 × 156-194 (2 sự kiện eyes_closed chồng) ; `su_kien_vs_frame` 156-194 (186–194 là open/half) | |
| cab_1008 | (điểm cộng) `mar_vs_nhan` 122-177 — ngáp không gán | `lech_kich_ban` không bắt vì DMS-08 không kỳ vọng ngáp |
| cab_1002 | phone 269>120 → `end_nho_hon_start` (cơ bản) | TODO-3 phải bỏ qua |

### 4.4 Kết luận kiểm chéo

- Chưa thể chấp nhận: nhánh Phong mới là khung (`pass`). Khi Phong đẩy code, Quý chạy lại `python src/kiem_cabin.py luyen/CAB-L01 --out r.csv && python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv` và đối chiếu bảng 4.2 (đặc biệt **0 cờ `ear_vs_nhan` trên cab_9002**), rồi bảng 4.3.
- Rủi ro chính cần Phong chú ý: (1) ngưỡng EAR cố định 0,2 (bẫy kính); (2) cờ `su_kien_vs_frame` trên sự kiện quá ngắn (48-53, 141-146) gây cờ nhầm; (3) cờ EAR do lóa kính cần ghi "sửa điểm".
