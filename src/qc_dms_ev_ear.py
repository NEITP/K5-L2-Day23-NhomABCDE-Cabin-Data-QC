"""qc_dms_ev_ear.py — Nhánh feat/dms-ev-ear-phong (Trần Phạm Hoàng Phong · 2A202603198).

Triển khai:
- todo3_dms_su_kien_vs_frame(L, flag, gop_frame)
- todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame)
- tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame)
"""
import statistics
from collections import Counter

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs


def todo3_dms_su_kien_vs_frame(L, flag, gop_frame):
    """TODO-3 (DMS · Đối chiếu 2 chiều events.csv <-> frames.csv).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - su_kien_vs_frame
    - frame_thieu_su_kien
    - gia_tri_khong_hop_le
    - chong_lan
    """
    # TODO: Viết kiểm tra 2 chiều sự kiện <-> frame, giá trị ngoài GIA_TRI và sự kiện chồng lấn
    pass


def todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame):
    """TODO-4 (DMS x Bài 3 · EAR theo từng clip).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - ear_vs_nhan
    Lưu ý: ngưỡng mở = trung vị EAR lúc eye=open của chính clip đó; cờ đoạn >= 5 frame < 45% mức mở.
    """
    # TODO: Tính trung vị EAR khi eye=open từng mắt theo clip và cờ đoạn bất thường
    pass


def tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame):
    """(+) MAR & Kịch bản.

    Mã quy tắc (phan='dms', doi_tuong=clip):
    - mar_vs_nhan   : vi_tri=f'{s}-{e}' (MAR cao >= 10 frame mà mouth != 'yawn')
    - lech_kich_ban : vi_tri='' (số sự kiện khác su_kien_ky_vong trong kich_ban.csv)
    """
    # TODO: Viết kiểm tra MAR và đối chiếu số sự kiện kỳ vọng theo kich_ban.csv
    pass
