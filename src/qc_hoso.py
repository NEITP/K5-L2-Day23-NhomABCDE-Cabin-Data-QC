"""qc_hoso.py — Nhánh feat/hoso-tien (Đinh Quốc Tiến · 2A202603028).

Triển khai:
- todo1_hoso_phieu(L, flag)
- todo2_hoso_chia_tap_ma_tran(L, flag)
- tuychon_danh_tinh_nang_cao(L, flag)

Sau khi hoàn thành todo1_hoso_phieu, đã bỏ `hoso_thieu_phieu_co_ban` khỏi
vòng lặp trong `main()` của `src/kiem_cabin.py` để tránh cờ nhầm synthetic.
"""
import re
from collections import Counter, defaultdict

O_TICK_BAT_BUOC = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

HO_VN = (
    "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|"
    "duong|ly|dinh|trinh|doan|truong|mai|cao|luong|ta|chau|phung|dao|"
    "ha|chu|thai|to|vuong|quach|kieu"
)

# Khớp với mẫu cơ bản trong hoso_danh_tinh_co_ban để tránh phát cờ trùng
RE_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+(?:_[A-Z][a-z]+)+")
RE_GPS_CO_BAN = re.compile(
    r"(?i)\bgps\b[^0-9\-\n]{0,10}"
    r"(-?(?:[1-8]?\d|90)\.\d{2,})\s*[,;]\s*(-?(?:1[0-7]\d|[1-9]?\d|180)\.\d{2,})"
)

# Mẫu nâng cao: tên chữ thường dạng tran.thi.binh_..., tọa độ số thực không cần chữ GPS, biển số VN
RE_TEN_NANG_CAO = re.compile(
    rf"(?i)(?<![a-z0-9])(?:{HO_VN})(?:[._\-][a-z]{{2,}}(?![a-z0-9])){{1,3}}"
)
RE_TOA_DO = re.compile(
    r"(?<![\d.])(-?(?:[1-8]?\d|90)\.\d{2,})\s*[,;]\s*(-?(?:1[0-7]\d|[1-9]?\d|180)\.\d{2,})(?![\d.])"
)
RE_BIEN_SO = re.compile(
    r"\b(?:1[1-9]|[2-9]\d)[A-Z]{1,2}\d?-\d{3}(?:\.\d{2}|\d{1,2})\b"
)


def _la_real(row):
    return row.get("source", "").strip().lower() == "real"


def _la_synth(row):
    return row.get("source", "").strip().lower() in ("synth", "synthetic")


def todo1_hoso_phieu(L, flag):
    """TODO-1 (Ô 2 · Đồng ý).

    Mã quy tắc (phan='hoso', doi_tuong=r['file'], vi_tri='consent_id'):
    - thieu_phieu
    - phieu_khong_ton_tai
    - phieu_sai_nguoi
    - phieu_khong_hop_le (thiếu 1 trong 6 ô tick, nguoi_tick != nguoi_tham_gia, trang_thai == da_rut)
    """
    phieu_map = L["phieu"]
    for r in L["manifest"]:
        if not _la_real(r):
            continue
        f = r["file"]
        pid = r.get("person_id", "").strip()
        cid = r.get("consent_id", "").strip()

        if not cid:
            ghi_chu = r.get("ghi_chu", "").strip()
            mo_ta = f"clip thật ({pid}) thiếu consent_id"
            if ghi_chu:
                mo_ta += f" (ghi_chu: {ghi_chu})"
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", mo_ta)
            continue

        if cid not in phieu_map:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id={cid} không tồn tại trong phieu_dong_y.csv")
            continue

        p = phieu_map[cid]
        if p.get("person_id", "").strip() != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p.get('person_id')}, manifest ghi {pid}")

        ly_do = []
        trang_thai = p.get("trang_thai", "").strip()
        if trang_thai == "da_rut":
            ngay_rut = p.get("ngay_rut", "").strip()
            ly_do.append(f"đã rút đồng ý{f' ({ngay_rut})' if ngay_rut else ''}")
        elif trang_thai != "hieu_luc":
            ly_do.append(f"trang_thai={trang_thai}")

        nguoi_tick = p.get("nguoi_tick", "").strip()
        if nguoi_tick != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={nguoi_tick} (không phải nguoi_tham_gia)")

        thieu_o = [k for k in O_TICK_BAT_BUOC if p.get(k, "").strip() != "1"]
        if thieu_o:
            ly_do.append("thiếu ô tick: " + ",".join(thieu_o))

        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({pid}): " + "; ".join(ly_do))


def todo2_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1 & Ô 3 · Chia tập và Ma trận phủ).

    Mã quy tắc (phan='hoso'):
    - synth_trong_test : doi_tuong=r['file'], vi_tri='split'
    - ro_ri_nguoi      : doi_tuong=person_id, vi_tri='split'
    - o_thieu          : doi_tuong='ma_tran', vi_tri=f'{phu_kien}|{light}'
    """
    chia_tap = L["chia_tap"]
    nguoi_map = L["nguoi"]

    splits_theo_nguoi = defaultdict(set)
    files_theo_nguoi = defaultdict(lambda: defaultdict(list))
    dem_ma_tran = Counter()

    for r in L["manifest"]:
        f = r["file"]
        pid = r.get("person_id", "").strip()
        sp = chia_tap.get(f, "").strip()

        if _la_synth(r) and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 f"dữ liệu synthetic ({r.get('source')}) nằm trong tập test")

        if pid and sp:
            splits_theo_nguoi[pid].add(sp)
            files_theo_nguoi[pid][sp].append(f)

        if _la_real(r):
            info = nguoi_map.get(pid)
            if info:
                dem_ma_tran[(info.get("phu_kien", "").strip(), r.get("light", "").strip())] += 1

    for pid in sorted(splits_theo_nguoi):
        if "train" in splits_theo_nguoi[pid] and "test" in splits_theo_nguoi[pid]:
            n_train = len(files_theo_nguoi[pid]["train"])
            n_test = len(files_theo_nguoi[pid]["test"])
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở cả train ({n_train} clip) và test ({n_test} clip)")

    muc_tieu = L["muc_tieu"]
    nguong = int(muc_tieu["muc_tieu_moi_o"])
    for pk in muc_tieu["hang"]:
        for lg in muc_tieu["cot"]:
            so = dem_ma_tran[(pk, lg)]
            if so < nguong:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lg}: {so} clip thật < mục tiêu {nguong} (thiếu {nguong - so})")


def tuychon_danh_tinh_nang_cao(L, flag):
    """(+) Danh tính nâng cao.

    Mã quy tắc (phan='hoso', doi_tuong=r['file'], vi_tri='file' hoặc 'ghi_chu'):
    - danh_tinh_ten_nang_cao
    - danh_tinh_gps_nang_cao
    - danh_tinh_bien_so
    Lưu ý: không cờ 'GPS tắt' khi không có tọa độ.
    """
    for r in L["manifest"]:
        f = r["file"]
        for cot in ("file", "ghi_chu"):
            text = r.get(cot, "")
            if not text:
                continue

            m_ten = RE_TEN_NANG_CAO.search(text)
            if m_ten and not RE_TEN_CO_BAN.search(text):
                flag("hoso", f, cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"nghi tên thật dạng thường ở {cot}: '{m_ten.group(0)}'")

            m_td = RE_TOA_DO.search(text)
            if m_td and not RE_GPS_CO_BAN.search(text):
                flag("hoso", f, cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                     f"tọa độ kinh/vĩ độ không có nhãn GPS ở {cot}: '{m_td.group(0)}'")

            m_bs = RE_BIEN_SO.search(text)
            if m_bs:
                flag("hoso", f, cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"nghi biển số xe ở {cot}: '{m_bs.group(0)}'")
