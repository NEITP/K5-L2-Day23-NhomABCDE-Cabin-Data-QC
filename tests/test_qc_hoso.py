"""Unit tests & ca đối chứng hợp lệ cho src/qc_hoso.py (nhánh feat/hoso-tien)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc
import qc_hoso


def _run_with_flags(fn, L):
    flags = []

    def _flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
        flags.append(dict(
            phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri,
            quy_tac=quy_tac, muc=muc, bai=bai, chi_tiet=chi_tiet,
        ))

    fn(L, _flag)
    return flags


def _phieu_hop_le(cid, pid):
    return {
        "consent_id": cid, "person_id": pid, "phien_ban": "v2",
        "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
        "rut_lai": "1", "lien_he": "1", "don_vi": "1",
        "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
    }


class Todo1HosoPhieuTest(unittest.TestCase):
    def test_cac_loi_phieu_va_doi_chung_hop_le(self):
        L = {
            "manifest": [
                {"file": "cab_ok.mp4", "person_id": "P001", "source": "real", "consent_id": "C001", "ghi_chu": ""},
                {"file": "syn_0001.png", "person_id": "SYN-1", "source": "synth", "consent_id": "", "ghi_chu": ""},
                {"file": "syn_0002.png", "person_id": "SYN-2", "source": "synthetic", "consent_id": "", "ghi_chu": ""},
                {"file": "cab_thieu.mp4", "person_id": "P002", "source": "real", "consent_id": "", "ghi_chu": "đã đồng ý miệng"},
                {"file": "cab_ko_co.mp4", "person_id": "P003", "source": "real", "consent_id": "C999", "ghi_chu": ""},
                {"file": "cab_sai_ng.mp4", "person_id": "P004", "source": "real", "consent_id": "C001", "ghi_chu": ""},
                {"file": "cab_rut.mp4", "person_id": "P005", "source": "real", "consent_id": "C005", "ghi_chu": ""},
                {"file": "cab_thieu_o.mp4", "person_id": "P006", "source": "real", "consent_id": "C006", "ghi_chu": ""},
                {"file": "cab_tick_san.mp4", "person_id": "P007", "source": "real", "consent_id": "C007", "ghi_chu": ""},
            ],
            "phieu": {
                "C001": _phieu_hop_le("C001", "P001"),
                "C005": {**_phieu_hop_le("C005", "P005"), "trang_thai": "da_rut", "ngay_rut": "2026-12-01"},
                "C006": {**_phieu_hop_le("C006", "P006"), "rut_lai": "0"},
                "C007": {**_phieu_hop_le("C007", "P007"), "nguoi_tick": "nhan_vien"},
            },
        }
        flags = _run_with_flags(qc_hoso.todo1_hoso_phieu, L)
        got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in flags}
        expected = {
            ("cab_thieu.mp4", "consent_id", "thieu_phieu"),
            ("cab_ko_co.mp4", "consent_id", "phieu_khong_ton_tai"),
            ("cab_sai_ng.mp4", "consent_id", "phieu_sai_nguoi"),
            ("cab_rut.mp4", "consent_id", "phieu_khong_hop_le"),
            ("cab_thieu_o.mp4", "consent_id", "phieu_khong_hop_le"),
            ("cab_tick_san.mp4", "consent_id", "phieu_khong_hop_le"),
        }
        self.assertEqual(got, expected)


class Todo2ChiaTapMaTranTest(unittest.TestCase):
    def test_synth_trong_test_ro_ri_nguoi_va_o_thieu(self):
        L = {
            "manifest": [
                {"file": "cab_1.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "cab_2.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "cab_3.mp4", "person_id": "P002", "source": "real", "light": "ham"},
                {"file": "syn_1.png", "person_id": "SYN-1", "source": "synth", "light": "ham"},
                {"file": "syn_2.png", "person_id": "SYN-2", "source": "synthetic", "light": "ham"},
            ],
            "chia_tap": {
                "cab_1.mp4": "train",
                "cab_2.mp4": "test",
                "cab_3.mp4": "train",
                "syn_1.png": "test",
                "syn_2.png": "train",
            },
            "nguoi": {
                "P001": {"phu_kien": "kinh"},
                "P002": {"phu_kien": "khau_trang"},
                "SYN-1": {"phu_kien": "khau_trang"},
                "SYN-2": {"phu_kien": "khau_trang"},
            },
            "muc_tieu": {
                "muc_tieu_moi_o": 2,
                "hang": ["kinh", "khau_trang"],
                "cot": ["ngay", "ham"],
            },
        }
        flags = _run_with_flags(qc_hoso.todo2_hoso_chia_tap_ma_tran, L)
        got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in flags}
        expected = {
            ("syn_1.png", "split", "synth_trong_test"),
            ("P001", "split", "ro_ri_nguoi"),
            ("ma_tran", "kinh|ham", "o_thieu"),
            ("ma_tran", "khau_trang|ngay", "o_thieu"),
            ("ma_tran", "khau_trang|ham", "o_thieu"),
        }
        self.assertEqual(got, expected)


class DanhTinhNangCaoTest(unittest.TestCase):
    def test_ca_sai_va_ca_hop_le_doi_chung_khong_trung_co(self):
        L = {
            "manifest": [
                # 5 ca sai (2 cơ bản + 3 nâng cao)
                {"file": "Nguyen_Van_An_ngap.mp4", "ghi_chu": ""},
                {"file": "cab_2252.mp4", "ghi_chu": "GPS 21.0285,105.8542 bãi thử"},
                {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
                {"file": "cab_2078.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
                {"file": "cab_2276.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
                {"file": "cab_bien5.mp4", "ghi_chu": "xe 51G-12345 chạy thử"},
                # 5 ca hợp lệ đối chứng (phải 0 cờ)
                {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
                {"file": "cab_2020.mp4", "ghi_chu": "GPS tắt"},
                {"file": "cab_2033.mp4", "ghi_chu": "phiếu gửi sau"},
                {"file": "syn_0001.png", "ghi_chu": "tốc độ 30.5 km/h, DMS-01"},
                {"file": "cab_2001.mp4", "ghi_chu": "xe không có biển, cửa phải"},
            ]
        }
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(L)
            qc.tuychon_danh_tinh_nang_cao(L)
            got = [(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS]

        expected = [
            ("Nguyen_Van_An_ngap.mp4", "file", "danh_tinh_ten"),
            ("cab_2252.mp4", "ghi_chu", "danh_tinh_gps"),
            ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
            ("cab_2078.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
            ("cab_2276.mp4", "ghi_chu", "danh_tinh_bien_so"),
            ("cab_bien5.mp4", "ghi_chu", "danh_tinh_bien_so"),
        ]
        self.assertEqual(got, expected)


if __name__ == "__main__":
    unittest.main()
