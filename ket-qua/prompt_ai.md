# Nhờ trợ lý AI viết một quy tắc kiểm — mẫu 4 phần (Day 23 · chặng 4)

Người thực hiện: Nguyễn Công Quý (`2A202603149`) · Nhóm: NhomABCDE
Phạm vi: **Bài 3 · Facial Landmark 50** — `TODO-5` (`todo5_bai3_cau_truc`) và điểm cộng Vị trí Bài 3 (`tuychon_bai3_vi_tri`), code nằm trong `src/qc_dms_bai3.py`.
Bộ thử: [`ket-qua/test_prompt_ai_bai3.py`](test_prompt_ai_bai3.py) — chạy `python ket-qua/test_prompt_ai_bai3.py` từ gốc repo (chỉ thư viện chuẩn, mã thoát 1 nếu có ca trượt).

> **Không dán ảnh mặt hay video vào trợ lý AI.** Prompt dưới đây chỉ có tên tệp, tên cột, kiểu dữ liệu và vài dòng toạ độ **giả danh hoá** (clip `syn_*`, toạ độ tự dựng — không lấy từ clip thật, không có `person_id`/tên/biển số).

## A. Prompt 4 phần đã gửi cho trợ lý AI

1. **Dữ liệu vào** *(chỉ schema & dữ liệu giả danh hoá, KHÔNG ảnh mặt/video)*:
   - `dms/face_points.csv` — mỗi dòng là 1 điểm mốc của 1 frame. Cột: `clip` (chuỗi, vd `syn_s1`), `frame` (số nguyên ≥ 0, 30 fps), `group` (chuỗi, mỗi khuôn mặt một group, vd `F1`), `skeleton` (một trong 7 tên: `longmaytrai, longmayphai, songmui, mattrai, matphai, moingoai, moitrong`), `point_id` (0–49), `x`, `y` (số thực, **đơn vị pixel**, gốc trái-trên ảnh 1280×720; **chuỗi rỗng** khi điểm Outside, vd khẩu trang), `occluded` (`"0"`/`"1"`), `outside` (`"0"`/`"1"`).
   - `dms/frames.csv` — mỗi dòng 1 frame. Cột dùng: `clip`, `frame`, `face_x1, face_y1, face_x2, face_y2` (hộp mặt, pixel), `head` (`front|left|right|down|up`); các cột `eye, mouth, gaze, can_review` không dùng ở quy tắc này.
   - Script đã nạp sẵn (hàm `nap_lo`, không cần đọc CSV lại): `L["diem"][(clip, frame)]` → list dict dòng `face_points` (**mọi giá trị là chuỗi**, khoá `frame` là `int`); `L["frames"][clip]` → list dict dòng `frames.csv` đã sắp theo frame (giá trị là chuỗi).
   - Hàm có sẵn được truyền vào: `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)`, `gop_frame(frames)` (`[3,4,5,9]` → `[[3,5],[9,9]]`), `diem_dung_duoc(L, clip, frame)` (dict `point_id → (x, y)` của điểm có toạ độ và `outside == "0"`). Hằng `SKELETON` trong `cabin_chuan.py`.
   - Vài dòng mẫu (giả danh hoá):
     ```
     clip,frame,group,skeleton,point_id,x,y,occluded,outside
     syn_s1,10,F1,longmaytrai,0,527.0,278.0,0,0
     syn_s1,10,F1,mattrai,14,544.0,320.0,0,0
     syn_s1,10,F1,matphai,22,658.0,320.0,0,0
     syn_d2,10,F1,moingoai,30,,,0,1
     clip,frame,face_x1,face_y1,face_x2,face_y2,eye,mouth,head,gaze,can_review
     syn_s1,10,500.0,245.0,750.0,485.0,open,closed,front,road,0
     ```
2. **Quy tắc** *(chép nguyên văn từ `docs/tasks/TASK_Quy.md` mục 2 và `src/cabin_chuan.py` — guideline Day 21/22, không để AI tự đoán)*:
   - Skeleton (trái/phải **TÍNH THEO ẢNH**): `longmaytrai` 0–4, `longmayphai` 5–9, `songmui` 10–13, `mattrai` 14–21, `matphai` 22–29, `moingoai` 30–41, `moitrong` 42–49.
   - **`trung_point_id`** (`muc="cao"`, `bai="Bài 3"`): Trong cùng `(clip, frame, group)`, có `point_id` xuất hiện > 1 lần.
   - **`thieu_skeleton`** (`muc="cao"`, `bai="Bài 3"`): Trong `SKELETON` (7 skeleton của `cabin_chuan.py`), có skeleton nào không có **bất kỳ dòng nào** trong `(clip, frame)` (lưu ý: nếu khẩu trang đánh `outside=1` nhưng vẫn có dòng thì KHÔNG phải thiếu skeleton — tránh cờ nhầm bẫy `CAB-L01-012`!).
   - **`occ_va_out`** (`muc="cao"`, `bai="Bài 3"`): Bất kỳ dòng điểm nào có đồng thời `occluded == "1"` và `outside == "1"`.
   - **`dao_trai_phai`** (`muc="cao"`, `bai="Bài 3"`): **Trái/phải TÍNH THEO ẢNH** (chỉ xét các điểm có tọa độ `x != ""` và `outside == "0"`): trung bình `x` của `mattrai` (14–21) phải **nhỏ hơn** `matphai` (22–29); trung bình `x` của `longmaytrai` (0–4) phải **nhỏ hơn** `longmayphai` (5–9). Nếu ngược lại → cờ `dao_trai_phai` và gộp frame bằng `gop_frame()`.
   - *(Điểm cộng)* **`diem_ngoai_hop`** (`muc="tb"`): Điểm có tọa độ và `outside == "0"` nằm ngoài hộp mặt `(face_x1, face_y1, face_x2, face_y2)` của `L["frames"][clip]` tại frame đó (có thể thêm biên nhỏ hợp lý nếu cần).
   - *(Điểm cộng)* **`nhay_diem`** (`muc="tb"`): Giữa 2 frame liên tiếp `f-1` và `f`, độ dịch chuyển trung bình của một skeleton vượt quá `10%` bề rộng hộp mặt `w = face_x2 - face_x1`.
   - *(Điểm cộng)* **`thu_tu_doc`** (`muc="thap"`): Kiểm tra thứ tự dọc `y_mat < y_mui < y_mieng` (mức `thap` vì mặt ngửa nhìn trần với camera táp-lô như kịch bản `DMS-06` là hợp lệ — cần giải thích rõ giới hạn).
3. **Kết quả ra**: thêm dòng vào `ket-qua/report_CAB-B01.csv` (qua hàm `flag`) với các cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet` theo `docs/ma-quy-tac.md`: `phan="dms"`, `doi_tuong=<mã clip>`, `vi_tri=f"{start}-{end}"` (frame, tính cả hai đầu, **kể cả 1 frame vẫn ghi `a-a`**; gộp frame liền nhau bằng `gop_frame()` **theo từng (clip, quy_tac)** → một đoạn lỗi = một cờ), `quy_tac` đúng một trong 7 mã trên, `muc` như trên, `bai="Bài 3"`, `chi_tiet` tiếng Việt nêu point_id / skeleton / số đo để người kiểm mở đúng chỗ. Mỗi cờ là **câu hỏi** cho người kiểm, chưa phải kết luận.
4. **Ràng buộc**: chỉ thư viện chuẩn Python (`collections`, `math`, `statistics`, `csv`...); viết trong 2 hàm `todo5_bai3_cau_truc(L, flag, gop_frame)` và `tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame)`, không sửa `kiem_cabin.py`; không đọc ảnh/video; so sánh chuỗi `"0"`/`"1"` (không ép sang số); không được crash khi `x` rỗng/không phải số, thiếu dòng `frames.csv`, bề rộng mặt bằng 0, skeleton vắng ở frame trước; mỗi lỗi chỉ báo **một mã** (không sinh cờ nhảy giả ở biên đoạn đã bị `dao_trai_phai`/trùng ID, không báo bước "quay về" của một frame đặt sai); ngắn gọn, chú thích tiếng Việt, dễ kiểm.

## B. Bộ thử trước khi tin (5 ca sai cố ý & 5 ca đúng)

Dữ liệu thử dựng trong bộ nhớ đúng dạng `nap_lo()`: một "mặt chuẩn" 50 điểm giả danh hoá + hộp mặt `(500, 245)–(750, 485)` (w = 250 px → ngưỡng nhảy 25 px), mỗi clip 3 frame **10, 11, 12** (cố ý không bắt đầu từ 0 để kiểm `vi_tri` dùng số frame thật). Mỗi ca chạy **cả hai hàm** (`todo5_bai3_cau_truc` + `tuychon_bai3_vi_tri`) với `flag/gop_frame/diem_dung_duoc` thật của `kiem_cabin.py`, xoá `FLAGS` trước mỗi ca. Ca SAI chỉ **ĐẠT** khi ra **đúng 1 cờ** đúng `quy_tac`, `vi_tri`, `muc`, `phan="dms"`, `doi_tuong=clip`, `bai="Bài 3"` và `chi_tiet` có nêu point/skeleton lỗi; ca ĐÚNG chỉ ĐẠT khi ra 0 cờ.

### 1) 5 ca SAI cố ý (kỳ vọng: ra đủ 5 cờ)
| # | Dữ liệu thử (giả danh hóa) | Kỳ vọng | Kết quả script |
|---|---|---|---|
| 1 | `syn_s1` f11: thêm 2 dòng lặp `point_id` 16 và 25 trong group `F1` | 1 cờ `trung_point_id` @`11-11` (cao) | 1 cờ `trung_point_id` @`11-11` (cao) — *"1 frame: group F1: point 16 lặp; group F1: point 25 lặp \| frame 11: point 16 xuất hiện 2 lần; point 25 xuất hiện 2 lần"* — **ĐẠT** |
| 2 | `syn_s2` f11: xoá hẳn 4 dòng `songmui` (10–13) | 1 cờ `thieu_skeleton` @`11-11` (cao) | 1 cờ `thieu_skeleton` @`11-11` (cao) — *"1 frame: thiếu skeleton songmui \| frame 11: có 46 dòng"* — **ĐẠT** |
| 3 | `syn_s3` f11 và f12: điểm 33 `occluded=1` & `outside=1` (giữ toạ độ) | 1 cờ `occ_va_out` @`11-12` (cao, gộp 2 frame) | 1 cờ `occ_va_out` @`11-12` (cao) — *"2 frame: point 33 vừa Occluded vừa Outside"* — **ĐẠT** |
| 4 | `syn_s4` cả clip: ID `mattrai` 14–21 ↔ `matphai` 22–29 bị đổi (đánh theo người thay vì theo ảnh) | 1 cờ `dao_trai_phai` @`10-12` (cao) | 1 cờ `dao_trai_phai` @`10-12` (cao) — *"3 frame: mattrai không nằm bên trái matphai (theo ảnh) \| frame 10: x̄ mattrai=682 >= x̄ matphai=568"* — **ĐẠT** |
| 5 | `syn_s5` cả clip: **chỉ lông mày** 0–4 ↔ 5–9 bị đổi, mắt vẫn đúng | 1 cờ `dao_trai_phai` @`10-12` (cao) | 1 cờ `dao_trai_phai` @`10-12` (cao) — *"3 frame: longmaytrai không nằm bên trái longmayphai (theo ảnh) \| frame 10: x̄ longmaytrai=691 >= x̄ longmayphai=559"* — **ĐẠT** |

- Tổng số cờ trên bộ sai: **5/5** (5/5 ca đúng mã, đúng vị trí; không ca nào sinh cờ thừa từ phần điểm cộng)

### 2) 5 ca ĐÚNG / hợp lệ (kỳ vọng: ra 0 cờ)
| # | Dữ liệu thử (giả danh hóa) | Kỳ vọng | Kết quả script |
|---|---|---|---|
| 1 | `syn_d1` mặt chuẩn đủ 50 điểm, đầu trôi tự nhiên 1,5 px/frame ngang + 0,5 px/frame dọc (hộp mặt trôi theo) | 0 cờ | 0 cờ — **ĐẠT** |
| 2 | `syn_d2` **khẩu trang** (bẫy `CAB-L01-012`): 20 dòng môi 30–49 vẫn có, `x,y` rỗng, `occluded=0`, `outside=1` | 0 cờ (không `thieu_skeleton`, không crash `float("")`, không `thu_tu_doc`) | 0 cờ — **ĐẠT** |
| 3 | `syn_d3` tay che mắt trái ảnh: 8 điểm `mattrai` `occluded=1`, `outside=0`, toạ độ ước lượng | 0 cờ (Occluded một mình là hợp lệ) | 0 cờ — **ĐẠT** |
| 4 | `syn_d4` mặt quay nghiêng/đeo kính: `matphai` và `longmayphai` dồn sang trái 50 px, hai mắt chỉ cách nhau ~16 px nhưng **đúng thứ tự theo ảnh** | 0 cờ | 0 cờ — **ĐẠT** |
| 5 | `syn_d5` mắt phải ảnh khuất khỏi khung: điểm 22–25 `outside=1` nhưng **còn toạ độ cũ x=420** (nếu tính vào x̄ sẽ thành "đảo", và nằm ngoài hộp) | 0 cờ (guideline: chỉ xét điểm `outside == "0"`) | 0 cờ — **ĐẠT** |

- Tổng số cờ trên bộ đúng: **0/5** (mục tiêu: 0)

### 3) Ca bổ sung cho phần điểm cộng (Vị trí Bài 3) — chạy cùng script
| # | Dữ liệu thử (giả danh hóa) | Kỳ vọng | Kết quả script |
|---|---|---|---|
| C1 | `syn_c1` 1 frame (f20): điểm 12 (sống mũi) `x=830` > `face_x2=750` | 1 cờ `diem_ngoai_hop` @`20-20` (tb) | 1 cờ — *"point 12 ngoài hộp mặt \| frame 20: point 12=(830,351) ngoài hộp (500,245)-(750,485)"* — **ĐẠT** |
| C2 | `syn_c2` f11: cả `mattrai` dịch +40 px (> 25 px), f12 quay về | 1 cờ `nhay_diem` @`11-11` (tb) — chỉ frame đặt sai, giống dạng đáp án `CAB-L01-002` (150-150) | 1 cờ — *"mattrai nhảy > 10% bề rộng mặt \| frame 11: mattrai dịch 40px > 25px (w=250)"* — **ĐẠT** |
| C3 | `syn_c3` 1 frame (f30): sống mũi đặt lên trên mắt (y=284–302) | 1 cờ `thu_tu_doc` @`30-30` (thap) | 1 cờ — *"thứ tự dọc sai \| frame 30: y mắt=318, mũi=293, miệng=420"* — **ĐẠT** |
| C7 | `syn_c7` clip f10–13, chỉ f11–12 đảo ID mắt (giống `CAB-L01-004` nằm giữa clip) | chỉ 1 cờ `dao_trai_phai` @`11-12`, **không** cờ `nhay_diem` trùng ở biên | 1 cờ `dao_trai_phai` @`11-12` — **ĐẠT** |
| C4 | `syn_c4` đầu dịch 8 px/frame (< 25 px), hộp mặt dịch theo | 0 cờ | 0 cờ — **ĐẠT** |
| C5 | `syn_c5` hộp mặt bó sát: lông mày cao hơn `face_y1` 3 px | 0 cờ (trong biên nhỏ 5%) | 0 cờ — **ĐẠT** |
| C6 | `syn_c6` `head=up` (DMS-06, camera táp-lô): mắt hiện **thấp hơn** mũi trong ảnh | 0 cờ (hợp lệ) | 0 cờ — **ĐẠT** |

### 4) Kết quả chạy thật (`python ket-qua/test_prompt_ai_bai3.py`, Python 3.13, 09/12/2026)
```
Ca  | Clip    | Dữ liệu thử                                        | Kỳ vọng                                | Số cờ | Kết quả script                           | KQ
S1  | syn_s1  | f11: point_id 16 và 25 lặp trong group F1          | 1 cờ trung_point_id @11-11 (cao)       |     1 | trung_point_id @11-11 (cao)              | ĐẠT
S2  | syn_s2  | f11: mất hết 4 dòng songmui (10–13)                | 1 cờ thieu_skeleton @11-11 (cao)       |     1 | thieu_skeleton @11-11 (cao)              | ĐẠT
S3  | syn_s3  | f11–12: điểm 33 occluded=1 & outside=1             | 1 cờ occ_va_out @11-12 (cao)           |     1 | occ_va_out @11-12 (cao)                  | ĐẠT
S4  | syn_s4  | cả clip: ID mattrai<->matphai đổi (theo người)     | 1 cờ dao_trai_phai @10-12 (cao)        |     1 | dao_trai_phai @10-12 (cao)               | ĐẠT
S5  | syn_s5  | cả clip: chỉ lông mày 0–4<->5–9 đổi                | 1 cờ dao_trai_phai @10-12 (cao)        |     1 | dao_trai_phai @10-12 (cao)               | ĐẠT
D1  | syn_d1  | mặt chuẩn, trôi 1,5 px/frame                       | 0 cờ                                   |     0 | —                                        | ĐẠT
D2  | syn_d2  | khẩu trang: môi 30–49 có dòng, x trống, outside=1  | 0 cờ                                   |     0 | —                                        | ĐẠT
D3  | syn_d3  | tay che: mattrai occluded=1, outside=0             | 0 cờ                                   |     0 | —                                        | ĐẠT
D4  | syn_d4  | mặt nghiêng/kính: 2 mắt sát nhau, đúng thứ tự      | 0 cờ                                   |     0 | —                                        | ĐẠT
D5  | syn_d5  | 22–25 outside=1 còn x cũ=420 (phải bỏ qua)         | 0 cờ                                   |     0 | —                                        | ĐẠT
C1  | syn_c1  | 1 frame: điểm 12 x=830 > face_x2=750               | 1 cờ diem_ngoai_hop @20-20 (tb)        |     1 | diem_ngoai_hop @20-20 (tb)               | ĐẠT
C2  | syn_c2  | f11: mattrai dịch +40 px (>25 px) rồi về           | 1 cờ nhay_diem @11-11 (tb)             |     1 | nhay_diem @11-11 (tb)                    | ĐẠT
C3  | syn_c3  | 1 frame: sống mũi nằm trên mắt                     | 1 cờ thu_tu_doc @30-30 (thap)          |     1 | thu_tu_doc @30-30 (thap)                 | ĐẠT
C4  | syn_c4  | đầu dịch 8 px/frame, hộp mặt theo                  | 0 cờ                                   |     0 | —                                        | ĐẠT
C5  | syn_c5  | lông mày cao hơn face_y1 3 px (hộp bó sát)         | 0 cờ                                   |     0 | —                                        | ĐẠT
C6  | syn_c6  | head=up (DMS-06): mắt thấp hơn mũi trong ảnh       | 0 cờ                                   |     0 | —                                        | ĐẠT
C7  | syn_c7  | f11–12 đảo ID mắt giữa clip (không cờ nhảy trùng)  | 1 cờ dao_trai_phai @11-12 (cao)        |     1 | dao_trai_phai @11-12 (cao)               | ĐẠT
Bộ SAI : 5 cờ, 5/5 ca bắt đúng 1 cờ đúng mã/vị trí  -> tổng cờ trên bộ sai: 5/5
Bộ ĐÚNG: 0 cờ trên 5 ca (mục tiêu 0) -> 0/5
Điểm cộng: SAI 4/4 đạt, ĐÚNG 0 cờ
KẾT LUẬN: TẤT CẢ ĐẠT        (mã thoát 0)
```
Đối chiếu trên dữ liệu thật (chạy `kiem_cabin.py`, không đưa dữ liệu/ảnh nào cho AI): `CAB-L01` bắt đúng `004` `dao_trai_phai` (cab_9002 160-190), `007` `trung_point_id`, `008` `occ_va_out`, điểm cộng `002` `nhay_diem` (cab_9001 150-150), `011` `diem_ngoai_hop` (cab_9004 260); **0 cờ nhầm** ở `012` (khẩu trang). `CAB-B01`: 6 cờ Bài 3 (cab_1002 30-60 `dao_trai_phai`, cab_1005 200-209 `trung_point_id`, cab_1006 20-80 `thieu_skeleton`, cab_1006 220-230 `occ_va_out`, cab_1007 90 `diem_ngoai_hop`, cab_1001 180 `nhay_diem`), 0 `thu_tu_doc`.

## C. Chỗ đã phải sửa code AI viết

1. **Lỗi thật — `chi_tiet` của 3 quy tắc điểm cộng bị hỏng (string thay vì tuple).** Lần chạy bộ thử đầu tiên, `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` vẫn ra đúng mã và vị trí nhưng `chi_tiet` là rác: `"1 frame: p | frame 20: o"`, `"1 frame: m | frame 11: a"`, `"1 frame: y | frame 30:  "`. Nguyên nhân: code AI lưu **một chuỗi** cho mỗi frame vào `ngoai/nhay/doc`, trong khi hàm gộp `_bao_co` đọc `theo_frame[f][0]`/`[1]` như **tuple `(kiểu lỗi, số đo)`** → lấy ký tự đầu của chuỗi. Lỗi này sẽ đi thẳng vào `report_CAB-B01.csv` và người kiểm không biết điểm nào sai. Đã báo kèm ca tái hiện, code được sửa thành tuple `(kieu, vi_du)`; sau khi sửa, `chi_tiet` nêu đúng point/skeleton/số đo (bảng mục B.3). Tôi thêm kiểm tra `chi_tiet` phải chứa point/skeleton lỗi (`CHI_TIET_CAN` trong script) để lỗi này không quay lại.
2. **`nhay_diem` sinh cờ trùng — sửa cho "1 lỗi = 1 mã".** Bản tham chiếu ngây thơ (người kiểm chéo chạy độc lập, chỉ so dịch chuyển `f-1 → f`) cờ cả frame `f` lẫn `f+1` khi một skeleton đặt sai đúng 1 frame (bước nhảy ra + bước quay về: cab_9001 150 & 151; cab_9004 260/261 trùng với lỗi `diem_ngoai_hop`) và cờ ở hai biên đoạn đảo trái/phải (cab_9002 160 & 191) → cờ thừa so với đáp án `CAB-L01-002` (chỉ `150-150`). Đã yêu cầu và kiểm lại code: chỉ báo frame đặt sai `f` (bỏ bước quay về khi skeleton về gần vị trí `f-1`), bỏ qua cặp frame đã có cờ cao `trung_point_id`/`dao_trai_phai`, và không tính lại điểm đã `diem_ngoai_hop`. Chính tôi cũng phải **sửa kỳ vọng trong bộ thử**: ca C2 ban đầu tôi đặt `11-12`, sau khi đối chiếu đáp án luyện đổi thành `11-11`; thêm ca C7 để khoá hành vi ở biên đoạn đảo.
3. **Các bẫy đã ghi thẳng vào prompt và được bộ thử khoá lại.** Để chắc bộ thử "có răng" chứ không chỉ chạy qua, tôi chèn lần lượt từng lỗi AI hay mắc vào **bản sao** của `qc_dms_bai3.py` (không sửa `src/`, script đột biến để trong thư mục nháp) và chạy lại bộ thử — mỗi đột biến đều bị ít nhất 1 ca bắt:

   | Lỗi điển hình của code AI (đột biến) | Ca bắt được |
   |---|---|
   | Trái/phải theo **người** (đảo phép so `x̄ trái >= x̄ phải`) | S1–S5, D1–D5, C1–C7 (17/17 ca trượt) |
   | Tính cả điểm `outside=1` (toạ độ cũ) vào x̄ | D5 |
   | `thieu_skeleton` đếm theo điểm `outside=0` thay vì theo **dòng** (bẫy khẩu trang `CAB-L01-012`) | D2 |
   | So `occluded == 1` (số) trong khi CSV là chuỗi `"1"` → không bao giờ cờ | S3 |
   | Không gộp frame bằng `gop_frame` (mỗi frame một cờ) | S3, S4, S5, C7 |
   | Không nới biên hộp mặt (hộp bó sát → cờ nhầm lông mày) | C5 |
   | Không bỏ qua `head=up` ở `thu_tu_doc` (DMS-06) | C6 |
   | Báo cả bước "quay về" của `nhay_diem` | C2 |
   | Không bỏ frame đã lỗi cấu trúc khi tính nhảy | C7 |

4. **Định dạng & kiểu dữ liệu đã kiểm:** `vi_tri` luôn là `start-end` kể cả 1 frame (`"11-11"`, grader từ chối dạng khác); khoá `L["diem"]` dùng `frame` kiểu `int` còn `L["frames"]` lưu `frame` dạng chuỗi → code phải ép kiểu khi ghép hộp mặt (ca S1–S5 dùng frame 10–12 để bắt lỗi lấy chỉ số thay số frame); `x` rỗng của khẩu trang không được đưa vào `float()` (D2 không crash).

**Giới hạn còn lại:** bộ thử là dữ liệu tổng hợp 1 khuôn mặt/1 group, chưa phủ trường hợp 2 group trong một frame; `thu_tu_doc` dựa vào nhãn `head` — nếu frame ngửa mặt bị gán nhầm `head=front` thì vẫn ra cờ `thap` (chấp nhận được vì mỗi cờ chỉ là câu hỏi, người kiểm mở frame xác nhận); biên 5% của `diem_ngoai_hop` là lựa chọn của nhóm (guideline cho phép "biên nhỏ hợp lý"), điểm lệch ít hơn 5% bề rộng hộp sẽ lọt.
