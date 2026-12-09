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

Trước khi hợp nhất, báo cáo CAB-L01 trên nhánh Vinh ghi precision 26,7% và recall 30,8% trước triển khai. Sau khi bổ sung phần OMS, hai chỉ số toàn nhánh đạt 33,3% và 46,2% (12/26) cho phần bắt buộc. Phần OMS đã qua 8 bài kiểm thử có sẵn và 10 tình huống mô phỏng, gồm ngưỡng giao đúng 30%, cổ tay Occluded và các điều kiện biên của pose.

Sau khi hợp nhất lên `main`, script tích hợp đạt **40/40 điểm phần bắt buộc trên CAB-L01**, với precision **92,9%** và recall **100%** (26/26). Phần điểm cộng khớp 5/5 lỗi có đáp án. Xem [báo cáo nhóm](group_report.md) để đối chiếu kết quả tích hợp.

## Kiểm ảnh CAB-B01

[Report CAB-B01 trên `main`](../../ket-qua/report_CAB-B01.csv) là bản tích hợp **73 cờ**, gồm 29 Hồ sơ, 20 DMS và 24 OMS. Phần OMS có 11 cờ mức cao, 7 mức trung bình và 6 mức thấp.

Trước khi hợp nhất, lần chạy riêng của nhánh Vinh có 85 cờ toàn lô. Vinh đã kiểm đủ 24 cờ OMS (`OMS-01`–`OMS-24`) bằng `src/xem.py oms`, so ảnh gốc với lớp phủ COCO/pose và đối chiếu CSV. Sau khi gộp các cờ cùng căn nguyên và chuẩn hóa mã, [danh sách issue của nhóm](../../ket-qua/issue_list.csv) ghi **19 mục OMS `I-001`–`I-019`**, gồm 14 lỗi thật và 5 trường hợp hợp lệ. Các mục `I-001`–`I-011` bao phủ 11/11 cờ OMS mức cao.

- Ảnh 21 cho thấy tay che dây. Cổ tay 10 tại (996.8, 597) nằm trong polygon #146, cần chỉnh phần polygon phủ bàn tay. [I-006](../../ket-qua/issue/oms_21_ann146_145_mat_na_phu_tay.png)
- Ảnh 33 có vật chắn trước ngực, hai vai Occluded. Nhãn cần sửa là `belt=unknown`. [I-010](../../ket-qua/issue/oms_33_ann219_che_nguc_belt.png)
- Người trong ảnh 38 nghiêng đầu về phía S4, hông ở S3. Giữ mặt nạ #247 và đổi seat của person #246 về S3. [I-011](../../ket-qua/issue/oms_38_ann246_seat_theo_hong.png)
- Ảnh 36 thấy trẻ trong ghế và thiếu hộp person. Ảnh 37 thấy ghế trống, giữ nguyên nhãn. [I-014](../../ket-qua/issue/oms_36_ann237_thieu_tre.png) · [I-018](../../ket-qua/issue/oms_37_ann242_ghe_tre_trong.png)
- Ảnh 31 thấy rõ dây chéo. Cờ `belt_khong_can_cu` xuất hiện vì thiếu pose ở cùng người. Giữ nhãn dây và bổ sung skeleton. [I-015 và I-009](../../ket-qua/issue/oms_31_ann206_thieu_pose.png)
- Mẫu đối chứng CAB-B01 gồm trẻ trong ghế ở ảnh 14 và 25, người khoanh tay ở ảnh 24. Cả ba ảnh đều không phát sinh cờ OMS.

Nhóm quyết định `Rework` tại [Ô 4](group_report.md#4-quyết-định-lô-release--hold--rework). Các vị trí OMS ưu tiên gồm mặt nạ phủ tay, pose đảo trái–phải và trẻ thiếu hộp person. Checker dùng cổ tay làm điểm kiểm tra nên có thể bỏ lọt che khuất ở pixel khác. Ghế theo hông cần hai mốc hông có tọa độ để đối chiếu.

## Kiểm chéo nhánh hồ sơ của Tiến

Kiểm `feat/hoso-tien` tại `ffe391d` trên hai lô. Trên CAB-L01, TODO-1/2 khớp đủ 9 ca đáp án từ `033` đến `042` có `la_loi=1`. Trên CAB-L01 và CAB-B01 có lần lượt 21 và 54 dòng synthetic bỏ trống consent. Cả hai lô có 0 cờ consent cho các dòng này. Có lần lượt 2 và 3 dòng synthetic nằm trong test, tất cả đều được gắn `synth_trong_test`. 11 bài kiểm thử trên nhánh hồ sơ đều qua. Nhánh của Tiến đã bỏ checker thiếu phiếu cơ bản khỏi vòng lặp `main()`.
