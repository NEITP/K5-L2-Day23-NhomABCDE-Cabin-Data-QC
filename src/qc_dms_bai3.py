"""qc_dms_bai3.py — Nhánh feat/dms-bai3-quy (Nguyễn Công Quý · 2A202603149).

Triển khai:
- todo5_bai3_cau_truc(L, flag, gop_frame)
- tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame)
"""
from collections import Counter, defaultdict

from cabin_chuan import SKELETON, kc


def todo5_bai3_cau_truc(L, flag, gop_frame):
    """TODO-5 (Bài 3 · Facial Landmark 50).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - trung_point_id : Point ID lặp trong cùng (clip, frame, group)
    - thieu_skeleton : skeleton không có dòng nào trong (clip, frame)
    - occ_va_out     : điểm vừa occluded == '1' vừa outside == '1'
    - dao_trai_phai  : mean_x(mattrai) >= mean_x(matphai) hoặc mean_x(longmaytrai) >= mean_x(longmayphai)
    """
    # TODO: Kiểm tra 4 quy tắc cấu trúc Bài 3 và gộp đoạn frame bằng gop_frame()
    pass


def tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame):
    """(+) Vị trí Bài 3.

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - diem_ngoai_hop : điểm không outside nằm ngoài hộp mặt (face_x1..face_y2)
    - nhay_diem      : skeleton nhảy > 10% bề rộng mặt giữa hai frame liên tiếp
    - thu_tu_doc     : thứ tự dọc mắt < mũi < miệng (muc='thap', chú ý mặt ngửa camera táp-lô hợp lệ)
    """
    # TODO: Viết kiểm tra điểm ngoài hộp, nhảy điểm và thứ tự dọc
    pass
