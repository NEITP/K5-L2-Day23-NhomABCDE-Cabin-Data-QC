"""test_prompt_ai_bai3.py — "Thử trước khi tin" cho code AI viết (Bài 3 · Facial Landmark 50).

Nguyễn Công Quý (2A202603149) · nhánh feat/dms-bai3-quy.

Chạy từ gốc repo:   python ket-qua/test_prompt_ai_bai3.py

- Dữ liệu thử là TOẠ ĐỘ GIẢ DANH HOÁ dựng trong bộ nhớ (không đọc ảnh/video, không dùng clip thật):
  một "mặt chuẩn" 50 điểm (đơn vị px, khung 1280x720) + hộp mặt, clip tên syn_*, frame 10..12.
- L có đúng dạng như nap_lo(): L["diem"][(clip, frame)] -> list dòng (mọi trường là chuỗi),
  L["frames"][clip] -> list dòng frames.csv (face_x1..face_y2 là chuỗi).
- Gọi HÀM THẬT: todo5_bai3_cau_truc + tuychon_bai3_vi_tri (src/qc_dms_bai3.py) với
  flag / gop_frame / diem_dung_duoc của src/kiem_cabin.py. Mỗi ca chạy CẢ HAI hàm để bắt cả cờ nhầm
  của phần điểm cộng; FLAGS được xoá trước mỗi ca.
- 5 ca SAI cố ý  -> mỗi ca đúng 1 cờ, đúng quy_tac, đúng vi_tri, muc, bai.
- 5 ca ĐÚNG       -> 0 cờ.
- 3 ca SAI + 1 ca ĐÚNG phần điểm cộng (Vị trí Bài 3) — bảng riêng.
Thoát mã 1 nếu có ca không đạt.
"""
import os
import sys
import traceback
from collections import defaultdict

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "src"))

import kiem_cabin  # noqa: E402
from kiem_cabin import flag, gop_frame, diem_dung_duoc  # noqa: E402
from cabin_chuan import SKELETON, SKELETON_CUA_DIEM  # noqa: E402
from qc_dms_bai3 import todo5_bai3_cau_truc, tuychon_bai3_vi_tri  # noqa: E402

# ---------------------------------------------------------------------------
# Mặt chuẩn giả danh hoá (px). Trái/phải THEO ẢNH: mattrai, longmaytrai có x nhỏ hơn.
# ---------------------------------------------------------------------------
MAT_CHUAN = {
    0: (527, 278), 1: (545, 279), 2: (558, 275), 3: (577, 278), 4: (590, 283),          # longmaytrai
    5: (658, 281), 6: (674, 279), 7: (690, 275), 8: (710, 275), 9: (724, 282),          # longmayphai
    10: (624, 310), 11: (626, 332), 12: (626, 351), 13: (624, 376),                     # songmui
    14: (544, 320), 15: (559, 310), 16: (567, 310), 17: (578, 313),                     # mattrai
    18: (592, 316), 19: (581, 326), 20: (565, 326), 21: (558, 326),
    22: (658, 320), 23: (671, 312), 24: (683, 312), 25: (695, 311),                     # matphai
    26: (705, 318), 27: (693, 324), 28: (680, 326), 29: (673, 325),
    30: (584, 420), 31: (589, 416), 32: (604, 411), 33: (627, 411), 34: (644, 412),     # moingoai
    35: (662, 415), 36: (667, 419), 37: (659, 424), 38: (646, 430), 39: (627, 431),
    40: (606, 430), 41: (590, 423),
    42: (598, 419), 43: (607, 419), 44: (625, 420), 45: (643, 416), 46: (652, 418),     # moitrong
    47: (645, 422), 48: (624, 420), 49: (606, 419),
}
HOP_MAT = (500.0, 245.0, 750.0, 485.0)   # face_x1, face_y1, face_x2, face_y2 -> w = 250 px, 10% = 25 px
FRAMES = (10, 11, 12)                    # cố ý không bắt đầu từ 0 để kiểm vi_tri dùng số frame thật


def so(v):
    """Số -> chuỗi như trong CSV (1 chữ số thập phân)."""
    return f"{v:.1f}"


def dong(clip, f, pid, x, y, occ="0", out="0", group="F1", skeleton=None):
    return {"clip": clip, "frame": str(f), "group": group,
            "skeleton": skeleton or SKELETON_CUA_DIEM[pid], "point_id": str(pid),
            "x": "" if x is None else so(x), "y": "" if y is None else so(y),
            "occluded": occ, "outside": out}


def frame_chuan(clip, f, dx=0.0, dy=0.0, toa_do=None):
    """50 dòng của một frame; toa_do: dict pid -> (x, y) thay cho MAT_CHUAN."""
    td = toa_do or MAT_CHUAN
    return [dong(clip, f, p, td[p][0] + dx, td[p][1] + dy) for p in sorted(td)]


def dong_hop(clip, f, dx=0.0, dy=0.0, hop=HOP_MAT):
    x1, y1, x2, y2 = hop
    return {"clip": clip, "frame": str(f), "face_x1": so(x1 + dx), "face_y1": so(y1 + dy),
            "face_x2": so(x2 + dx), "face_y2": so(y2 + dy),
            "eye": "open", "mouth": "closed", "head": "front", "gaze": "road", "can_review": "0"}


def tao_L(clip, khung):
    """khung: dict frame -> (list dòng điểm, dòng hộp mặt)."""
    L = {"diem": defaultdict(list), "frames": defaultdict(list)}
    for f in sorted(khung):
        diem, hop = khung[f]
        L["diem"][(clip, f)] = diem
        L["frames"][clip].append(hop)
    return L


def clip_chuan(clip, sua=None, troi=(0.0, 0.0), frames=FRAMES, toa_do=None):
    """Clip 3 frame, mặt trôi nhẹ `troi` px mỗi frame; sua(f, rows) -> rows để cài lỗi."""
    khung = {}
    for i, f in enumerate(frames):
        dx, dy = troi[0] * i, troi[1] * i
        rows = frame_chuan(clip, f, dx, dy, toa_do)
        if sua:
            rows = sua(f, rows)
        khung[f] = (rows, dong_hop(clip, f, dx, dy))
    return tao_L(clip, khung)


def doi_id(rows, cap):
    """Đổi Point ID theo cặp (a<->b) — mô phỏng đánh trái/phải theo người thay vì theo ảnh."""
    m = {}
    for a, b in cap:
        m[a], m[b] = b, a
    out = []
    for r in rows:
        r = dict(r)
        p = int(r["point_id"])
        if p in m:
            r["point_id"] = str(m[p])
            r["skeleton"] = SKELETON_CUA_DIEM[m[p]]
        out.append(r)
    return out


def dat(rows, pid, **kv):
    for r in rows:
        if r["point_id"] == str(pid):
            r.update(kv)
    return rows


# ---------------------------------------------------------------------------
# 5 ca SAI cố ý (mỗi ca đúng 1 cờ)
# ---------------------------------------------------------------------------
def sai_1():
    # Frame 11: point_id 16 và 25 bị lặp (2 điểm trùng trong cùng frame -> vẫn chỉ 1 cờ đoạn 11-11)
    def sua(f, rows):
        if f == 11:
            rows.append(dong("syn_s1", f, 16, 568.0, 311.0))
            rows.append(dong("syn_s1", f, 25, 696.0, 312.0))
        return rows
    return clip_chuan("syn_s1", sua)


def sai_2():
    # Frame 11: xoá hẳn 4 dòng songmui (10–13) -> thiếu skeleton
    def sua(f, rows):
        return [r for r in rows if not (f == 11 and r["skeleton"] == "songmui")]
    return clip_chuan("syn_s2", sua)


def sai_3():
    # Frame 11 và 12: điểm 33 (môi ngoài) vừa occluded=1 vừa outside=1 -> 1 cờ gộp 11-12
    def sua(f, rows):
        if f in (11, 12):
            dat(rows, 33, occluded="1", outside="1")
        return rows
    return clip_chuan("syn_s3", sua)


def sai_4():
    # Cả clip: mattrai <-> matphai bị đánh theo người (đổi ID 14..21 <-> 22..29) -> dao_trai_phai 10-12
    cap = list(zip(SKELETON["mattrai"], SKELETON["matphai"]))
    return clip_chuan("syn_s4", lambda f, rows: doi_id(rows, cap))


def sai_5():
    # Cả clip: CHỈ lông mày bị đảo (0..4 <-> 5..9), mắt vẫn đúng -> dao_trai_phai 10-12
    cap = list(zip(SKELETON["longmaytrai"], SKELETON["longmayphai"]))
    return clip_chuan("syn_s5", lambda f, rows: doi_id(rows, cap))


# ---------------------------------------------------------------------------
# 5 ca ĐÚNG / hợp lệ (0 cờ) — có ca bẫy
# ---------------------------------------------------------------------------
def dung_1():
    # Mặt chuẩn, đầu trôi tự nhiên 1,5 px/frame ngang, 0,5 px/frame dọc (hộp mặt trôi theo)
    return clip_chuan("syn_d1", troi=(1.5, 0.5))


def dung_2():
    # Khẩu trang: 20 dòng môi (30–49) VẪN CÓ, x,y trống, occluded=0, outside=1 (bẫy CAB-L01-012)
    def sua(f, rows):
        for r in rows:
            if r["skeleton"] in ("moingoai", "moitrong"):
                r.update(x="", y="", occluded="0", outside="1")
        return rows
    return clip_chuan("syn_d2", sua)


def dung_3():
    # Tay che mắt trái ảnh: 8 điểm mattrai occluded=1, outside=0, toạ độ ước lượng -> hợp lệ
    def sua(f, rows):
        for r in rows:
            if r["skeleton"] == "mattrai":
                r["occluded"] = "1"
        return rows
    return clip_chuan("syn_d3", sua)


def dung_4():
    # Mặt quay nghiêng + đeo kính: hai mắt và hai lông mày sát nhau (cách ~12–20 px) nhưng đúng thứ tự ảnh
    td = dict(MAT_CHUAN)
    for p in SKELETON["matphai"] + SKELETON["longmayphai"]:
        x, y = td[p]
        td[p] = (x - 50.0, y)            # dồn nửa phải ảnh về giữa (mặt quay)
    return clip_chuan("syn_d4", toa_do=td)


def dung_5():
    # Mắt phải ảnh bị khuất khỏi khung: 4 điểm 22–25 outside=1 nhưng còn toạ độ cũ x=420 (lệch sang trái, ngoài hộp).
    # Theo guideline chỉ tính điểm outside=0 -> không đảo trái/phải, không ngoài hộp, không nhảy.
    def sua(f, rows):
        for p in (22, 23, 24, 25):
            dat(rows, p, x=so(420.0), outside="1")
        return rows
    return clip_chuan("syn_d5", sua)


# ---------------------------------------------------------------------------
# Phần điểm cộng (Vị trí Bài 3)
# ---------------------------------------------------------------------------
def cong_sai_1():
    # 1 frame duy nhất (không có frame trước để nhảy): điểm 12 (sống mũi) x=830 > face_x2=750 -> diem_ngoai_hop
    rows = frame_chuan("syn_c1", 20)
    dat(rows, 12, x=so(830.0))
    return tao_L("syn_c1", {20: (rows, dong_hop("syn_c1", 20))})


def cong_sai_2():
    # Frame 11: cả skeleton mattrai dịch +40 px (> 10% của w=250 là 25 px), vẫn trong hộp -> nhay_diem.
    # Frame 12 về lại vị trí cũ: đó là bước "quay về", frame đặt sai chỉ là 11
    # -> kỳ vọng 1 cờ 11-11 (giống dạng đáp án CAB-L01-002: cab_9001 150-150).
    def sua(f, rows):
        if f == 11:
            for r in rows:
                if r["skeleton"] == "mattrai":
                    r["x"] = so(float(r["x"]) + 40.0)
        return rows
    return clip_chuan("syn_c2", sua)


def cong_sai_3():
    # 1 frame: sống mũi (10–13) đặt lên trên mắt (y=290) -> thu_tu_doc (muc thap)
    rows = frame_chuan("syn_c3", 30)
    for p, y in zip(SKELETON["songmui"], (284.0, 290.0, 296.0, 302.0)):
        dat(rows, p, y=so(y))
    return tao_L("syn_c3", {30: (rows, dong_hop("syn_c3", 30))})


def cong_dung_1():
    # Đầu dịch 8 px/frame (dưới ngưỡng 25 px), hộp mặt dịch theo -> không nhảy, không ngoài hộp
    return clip_chuan("syn_c4", troi=(8.0, 2.0))


def cong_dung_2():
    # Hộp mặt bó sát: lông mày 0–9 cao hơn face_y1 3 px (y=242 < 245) -> trong biên nhỏ hợp lý, không cờ
    rows = frame_chuan("syn_c5", 40)
    for p in SKELETON["longmaytrai"] + SKELETON["longmayphai"]:
        dat(rows, p, y=so(242.0))
    return tao_L("syn_c5", {40: (rows, dong_hop("syn_c5", 40))})


def cong_dung_3():
    # DMS-06 mặt ngửa nhìn trần, camera táp-lô: head='up', mắt hiện THẤP hơn mũi trong ảnh -> hợp lệ
    rows = frame_chuan("syn_c6", 50)
    for p in SKELETON["mattrai"] + SKELETON["matphai"]:
        dat(rows, p, y=so(float(dict((r["point_id"], r) for r in rows)[str(p)]["y"]) + 60.0))
    hop = dong_hop("syn_c6", 50)
    hop["head"], hop["gaze"] = "up", "side"
    return tao_L("syn_c6", {50: (rows, hop)})


# (mã, nhóm, mô tả, hàm dựng L, kỳ vọng: None = 0 cờ, hoặc (quy_tac, vi_tri, muc))
def cong_sai_4():
    # Clip 4 frame 10..13, chỉ f11–12 đảo ID mắt (giống CAB-L01-004 nằm giữa clip): skeleton mắt "nhảy" ~114 px
    # ở biên đoạn nhưng đó là CÙNG một lỗi -> kỳ vọng chỉ 1 cờ dao_trai_phai 11-12, không cờ nhay_diem trùng.
    cap = list(zip(SKELETON["mattrai"], SKELETON["matphai"]))
    return clip_chuan("syn_c7", lambda f, rows: doi_id(rows, cap) if f in (11, 12) else rows,
                      frames=(10, 11, 12, 13))


CA = [
    ("S1", "SAI", "f11: point_id 16 và 25 lặp trong group F1", sai_1, ("trung_point_id", "11-11", "cao")),
    ("S2", "SAI", "f11: mất hết 4 dòng songmui (10–13)", sai_2, ("thieu_skeleton", "11-11", "cao")),
    ("S3", "SAI", "f11–12: điểm 33 occluded=1 & outside=1", sai_3, ("occ_va_out", "11-12", "cao")),
    ("S4", "SAI", "cả clip: ID mattrai<->matphai đổi (theo người)", sai_4, ("dao_trai_phai", "10-12", "cao")),
    ("S5", "SAI", "cả clip: chỉ lông mày 0–4<->5–9 đổi", sai_5, ("dao_trai_phai", "10-12", "cao")),
    ("D1", "ĐÚNG", "mặt chuẩn, trôi 1,5 px/frame", dung_1, None),
    ("D2", "ĐÚNG", "khẩu trang: môi 30–49 có dòng, x trống, outside=1", dung_2, None),
    ("D3", "ĐÚNG", "tay che: mattrai occluded=1, outside=0", dung_3, None),
    ("D4", "ĐÚNG", "mặt nghiêng/kính: 2 mắt sát nhau, đúng thứ tự", dung_4, None),
    ("D5", "ĐÚNG", "22–25 outside=1 còn x cũ=420 (phải bỏ qua)", dung_5, None),
    ("C1", "+SAI", "1 frame: điểm 12 x=830 > face_x2=750", cong_sai_1, ("diem_ngoai_hop", "20-20", "tb")),
    ("C2", "+SAI", "f11: mattrai dịch +40 px (>25 px) rồi về", cong_sai_2, ("nhay_diem", "11-11", "tb")),
    ("C3", "+SAI", "1 frame: sống mũi nằm trên mắt", cong_sai_3, ("thu_tu_doc", "30-30", "thap")),
    ("C4", "+ĐÚNG", "đầu dịch 8 px/frame, hộp mặt theo", cong_dung_1, None),
    ("C5", "+ĐÚNG", "lông mày cao hơn face_y1 3 px (hộp bó sát)", cong_dung_2, None),
    ("C6", "+ĐÚNG", "head=up (DMS-06): mắt thấp hơn mũi trong ảnh", cong_dung_3, None),
    ("C7", "+SAI", "f11–12 đảo ID mắt giữa clip (không cờ nhảy trùng)", cong_sai_4, ("dao_trai_phai", "11-12", "cao")),
]

# chi_tiet phải chỉ ra được chỗ lỗi (point/skeleton) để người kiểm mở đúng chỗ
CHI_TIET_CAN = {"S1": "16", "S2": "songmui", "S3": "33", "S4": "mattrai", "S5": "longmay",
                "C1": "12", "C2": "mattrai", "C3": "mũi", "C7": "mattrai"}


def chay_ca(dung_L):
    L = dung_L()
    kiem_cabin.FLAGS.clear()
    loi = None
    try:
        todo5_bai3_cau_truc(L, flag, gop_frame)
        tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame)
    except Exception as e:  # code AI hỏng trên edge case -> ca trượt
        loi = f"{type(e).__name__}: {e}"
        traceback.print_exc()
    return [dict(x) for x in kiem_cabin.FLAGS], loi


def danh_gia(ma, clip, ky_vong, co, loi):
    if loi:
        return False
    if ky_vong is None:
        return len(co) == 0
    qt, vt, muc = ky_vong
    if len(co) != 1:
        return False
    c = co[0]
    return (c["quy_tac"] == qt and c["vi_tri"] == vt and c["muc"] == muc and c["phan"] == "dms"
            and c["doi_tuong"] == clip and c["bai"] == "Bài 3"
            and CHI_TIET_CAN.get(ma, "") in c["chi_tiet"])


def main():
    hang, dem = [], defaultdict(lambda: [0, 0])     # nhóm -> [số cờ, số ca đạt]
    tong_ca = defaultdict(int)
    for ma, nhom, mo_ta, dung_L, ky_vong in CA:
        L = dung_L()
        clip = next(iter(L["frames"]))
        co, loi = chay_ca(dung_L)
        ok = danh_gia(ma, clip, ky_vong, co, loi)
        kv = "0 cờ" if ky_vong is None else f"1 cờ {ky_vong[0]} @{ky_vong[1]} ({ky_vong[2]})"
        kq = loi or ("; ".join(f"{c['quy_tac']} @{c['vi_tri']} ({c['muc']})" for c in co) or "—")
        hang.append((ma, clip, mo_ta, kv, len(co), kq, "ĐẠT" if ok else "TRƯỢT"))
        dem[nhom][0] += len(co)
        dem[nhom][1] += ok
        tong_ca[nhom] += 1
        for c in co:
            print(f"   [{ma}] {c['phan']},{c['doi_tuong']},{c['vi_tri']},{c['quy_tac']},{c['muc']},"
                  f"{c['bai']},{c['chi_tiet']}")

    print()
    print(f"{'Ca':3} | {'Clip':7} | {'Dữ liệu thử':50} | {'Kỳ vọng':38} | {'Số cờ':5} | "
          f"{'Kết quả script':40} | KQ")
    print("-" * 170)
    for ma, clip, mo_ta, kv, n, kq, ok in hang:
        print(f"{ma:3} | {clip:7} | {mo_ta:50} | {kv:38} | {n:5} | {kq:40} | {ok}")
    print("-" * 170)
    s_sai = sum(1 for h in hang if h[0].startswith("S") and h[6] == "ĐẠT")
    print(f"Bộ SAI : {dem['SAI'][0]} cờ, {s_sai}/{tong_ca['SAI']} ca bắt đúng 1 cờ đúng mã/vị trí  "
          f"-> tổng cờ trên bộ sai: {s_sai}/5")
    print(f"Bộ ĐÚNG: {dem['ĐÚNG'][0]} cờ trên {tong_ca['ĐÚNG']} ca (mục tiêu 0) "
          f"-> {dem['ĐÚNG'][0]}/5")
    print(f"Điểm cộng: SAI {dem['+SAI'][1]}/{tong_ca['+SAI']} đạt, ĐÚNG {dem['+ĐÚNG'][0]} cờ")
    so_truot = sum(1 for h in hang if h[6] != "ĐẠT")
    print("KẾT LUẬN:", "TẤT CẢ ĐẠT" if so_truot == 0 else f"{so_truot} ca TRƯỢT")
    return 0 if so_truot == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
