# Báo cáo cá nhân · Day 23

- MSSV `2A202603041`
- Họ và tên Trần Đình Quang Vinh
- Nhóm NhomABCDE

## Phần việc

Triển khai [`src/qc_oms.py`](../../src/qc_oms.py) trên nhánh `feat/oms-vinh`. TODO-6 kiểm mặt nạ chéo theo ghế, cổ tay Visible nằm trong polygon và độ giao lớn hơn 30% diện tích mặt nạ nhỏ hơn. TODO-7 kiểm thiếu skeleton, trạng thái Occluded/Outside, `UNCERTAIN_SCOPE` và thứ tự vai/hông trái–phải theo ảnh. Phần nâng cao kiểm ghế theo trung điểm hông, căn cứ gán dây và quan hệ giữa hộp người với ghế trẻ em.

Sơ đồ camera trần lấy từ `so_do_ghe.json` của từng lô. S1 và S3 ở bên phải ảnh. Các cặp vai 6/7 và hông 12/13 dùng quy ước trái–phải theo ảnh. Ca người lớn bế trẻ, trẻ trong ghế trẻ em và khoanh tay được đối chiếu với các mẫu hợp lệ trên CAB-L01.

## Kết quả trên CAB-L01

| Kiểm tra | Kết quả |
| --- | --- |
| TODO-6/7 | Khớp đủ 4 lỗi có đáp án, `CAB-L01-021`, `022`, `023`, `025` |
| OMS bắt buộc gồm cả Bài 1 cơ bản | Khớp 7/7 lỗi trên 9 cờ, precision 77,8%, recall 100% |
| OMS nâng cao | Khớp đủ 3 lỗi có đáp án, `CAB-L01-014`, `026`, `028` |
| Mẫu hợp lệ | Không cờ ở các ca bế trẻ `015/016`, trẻ trong ghế `019/020`, khoanh tay `024` và che chân vẫn thấy dây `027` |

Hai cờ thiếu mặt nạ ngoài đáp án bắt buộc đều có căn nguyên đã được nhận diện ở quy tắc khác. Ảnh 3 cần sửa seat của person #19, ảnh 13 cần gán `belt=unknown` cho person #73. Cờ ghế trẻ em trống ở ảnh 1 và 16 được xác nhận là hợp lệ khi mở ảnh. Ảnh 2 có thêm cờ hông thuộc S4, cùng căn nguyên với trùng ghế trong đáp án.

Grader toàn nhánh trước triển khai cho precision 26,7%, recall 30,8% trên phần bắt buộc. Sau triển khai đạt 33,3% và 46,2% (12/26). Grader tính cả TODO-1 đến TODO-5 và checker hồ sơ cơ bản của nhánh hiện tại. Đã chạy qua 8 bài kiểm thử có sẵn trong repo và 10 tình huống mô phỏng, gồm kiểm ngưỡng giao đúng 30%, cổ tay Occluded và các điều kiện biên của pose.

## Kiểm ảnh CAB-B01

Chạy [report CAB-B01](../../ket-qua/report_CAB-B01.csv) trên nhánh Vinh, thu được 24 cờ OMS gồm 11 mức cao, 7 mức trung bình và 6 mức thấp. Dùng `src/xem.py oms` để mở ảnh, so ảnh gốc với lớp phủ COCO/pose và đối chiếu dòng CSV khi cần. [Danh sách bàn giao cho Khoa](../../ket-qua/issue_list_OMS_Vinh.csv) có quyết định cho cả 24 cờ và ảnh cắt tương ứng. Các mã `OMS-01` đến `OMS-11` bao phủ 11/11 cờ OMS mức cao. Trong 24 cờ có 19 dòng dẫn tới nhãn cần chỉnh và 5 dòng được xác nhận hợp lệ. Một số dòng cùng chỉ tới một căn nguyên.

- [OMS-06](../../ket-qua/issue/OMS-06.png). Ảnh 21 cho thấy tay che dây. Cổ tay 10 tại (996.8, 597) nằm trong polygon #146, cần chỉnh phần polygon phủ bàn tay.
- [OMS-10](../../ket-qua/issue/OMS-10.png) và [OMS-20](../../ket-qua/issue/OMS-20.png). Ảnh 33 có vật chắn trước ngực, hai vai Occluded. Nhãn cần sửa là `belt=unknown`.
- [OMS-11](../../ket-qua/issue/OMS-11.png) và [OMS-23](../../ket-qua/issue/OMS-23.png). Người trong ảnh 38 nghiêng đầu về phía S4, hông ở S3. Giữ mặt nạ #247 và đổi seat của person #246 về S3.
- [OMS-21](../../ket-qua/issue/OMS-21.png) và [OMS-22](../../ket-qua/issue/OMS-22.png). Ảnh 36 thấy trẻ trong ghế nhưng thiếu hộp person. Ảnh 37 thấy ghế trống, giữ nguyên.
- Mẫu đối chứng CAB-B01 gồm trẻ trong ghế ở ảnh 14 và 25, người khoanh tay ở ảnh 24. Cả ba ảnh đều không phát sinh cờ OMS.

Đề xuất riêng cho phần OMS là `Rework` rồi chạy lại QC. Các vị trí ưu tiên gồm mặt nạ phủ tay, pose đảo trái–phải và trẻ thiếu hộp person. Checker dùng cổ tay làm điểm kiểm tra nên có thể bỏ lọt che khuất ở pixel khác. Ghế theo hông cần hai mốc hông có tọa độ để đối chiếu. Quyết định lô cuối do nhóm tổng hợp ở Ô 4.

## Kiểm chéo nhánh hồ sơ của Tiến

Kiểm `feat/hoso-tien` tại `ffe391d` trên hai lô. Trên CAB-L01, TODO-1/2 khớp đủ 9 ca đáp án từ `033` đến `042` có `la_loi=1`. Trên CAB-L01 và CAB-B01 có lần lượt 21 và 54 dòng synthetic bỏ trống consent. Cả hai lô có 0 cờ consent cho các dòng này. Có lần lượt 2 và 3 dòng synthetic nằm trong test, tất cả đều được gắn `synth_trong_test`. 11 bài kiểm thử trên nhánh hồ sơ đều qua. Nhánh của Tiến đã bỏ checker thiếu phiếu cơ bản khỏi vòng lặp `main()`.
