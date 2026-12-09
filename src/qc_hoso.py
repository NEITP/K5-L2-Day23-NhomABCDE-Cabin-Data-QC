"""qc_hoso.py — Nhánh feat/hoso-tien (Đinh Quốc Tiến · 2A202603028).

Triển khai:
- todo1_hoso_phieu(L, flag)
- todo2_hoso_chia_tap_ma_tran(L, flag)
- tuychon_danh_tinh_nang_cao(L, flag)

Sau khi hoàn thành todo1_hoso_phieu, nhớ bỏ `hoso_thieu_phieu_co_ban` khỏi
vòng lặp trong `main()` của `src/kiem_cabin.py` để tránh cờ nhầm synthetic.
"""
import re
from collections import Counter, defaultdict

O_TICK_BAT_BUOC = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")


def todo1_hoso_phieu(L, flag):
    """TODO-1 (Ô 2 · Đồng ý).

    Mã quy tắc (phan='hoso', doi_tuong=r['file'], vi_tri='consent_id'):
    - thieu_phieu
    - phieu_khong_ton_tai
    - phieu_sai_nguoi
    - phieu_khong_hop_le (thiếu 1 trong 6 ô tick, nguoi_tick != nguoi_tham_gia, trang_thai == da_rut)
    """
    # TODO: Viết logic kiểm tra phiếu đồng ý cho clip source == 'real'
    pass


def todo2_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1 & Ô 3 · Chia tập và Ma trận phủ).

    Mã quy tắc (phan='hoso'):
    - synth_trong_test : doi_tuong=r['file'], vi_tri='split'
    - ro_ri_nguoi      : doi_tuong=person_id, vi_tri='split'
    - o_thieu          : doi_tuong='ma_tran', vi_tri=f'{phu_kien}|{light}'
    """
    # TODO: Viết logic kiểm tra chia_tap.csv và ma trận phủ muc_tieu.json
    pass


def tuychon_danh_tinh_nang_cao(L, flag):
    """(+) Danh tính nâng cao.

    Mã quy tắc (phan='hoso', doi_tuong=r['file'], vi_tri='file' hoặc 'ghi_chu'):
    - danh_tinh_ten_nang_cao
    - danh_tinh_gps_nang_cao
    - danh_tinh_bien_so
    Lưu ý: không cờ 'GPS tắt' khi không có tọa độ.
    """
    # TODO: Viết regex bắt tên thường, tọa độ không có chữ GPS, biển số VN
    pass
