"""qc_oms.py — Nhánh feat/oms-vinh (Trần Đình Quang Vinh · 2A202603041).

Triển khai:
- todo6_bai2_mat_na(L, flag)
- todo7_bai4_pose(L, flag)
- tuychon_oms_nang_cao(L, flag)
"""
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def todo6_bai2_mat_na(L, flag):
    """TODO-6 (Bài 2 · Mặt nạ dây an toàn, category 'seatbelt').

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<id>[;<id>]'):
    - thieu_mat_na   : person belt=fastened mà ghế đó không có mặt nạ part=diagonal
    - mat_na_phu_tay : cổ tay (pose 10, 11) Visible nằm trong polygon dây chéo
    - mat_na_trung   : hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
    """
    # TODO: Dùng PIL.ImageDraw.polygon + numpy để kiểm tra 3 quy tắc mặt nạ dây
    pass


def todo7_bai4_pose(L, flag):
    """TODO-7 (Bài 4 · Human Pose 17 điểm, L = trái ảnh = số lẻ).

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<person_id>'):
    - thieu_pose       : person không có skeleton nào
    - pose_occ_out     : điểm vừa occluded == '1' vừa outside == '1'
    - pose_thieu_scope : < 6 điểm Visible (còn mốc đầu 1-5) mà scope != 'UNCERTAIN_SCOPE'
    - pose_dao_lr      : x(7) >= x(6) hoặc x(13) >= x(12) (KHÔNG kiểm cổ tay 10/11)
    """
    # TODO: Viết kiểm tra 4 quy tắc pose Bài 4
    pass


def tuychon_oms_nang_cao(L, flag):
    """(+) OMS nâng cao.

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<id>'):
    - seat_theo_hong    : trung điểm hông (pose 12-13) rơi vào vùng ghế khác (so_do_ghe.json)
    - belt_khong_can_cu : belt=fastened mà cả hai vai (pose 6, 7) không Visible
    - ghe_tre_lech      : person nằm trong box child_seat nhưng khác seat
    - ghe_tre_khong_tre : child_seat không có trẻ (muc='thap', phải mở ảnh xác nhận)
    """
    # TODO: Viết 4 quy tắc OMS nâng cao
    pass
