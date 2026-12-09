"""qc_dms_bai3.py — Nhánh feat/dms-bai3-quy (Nguyễn Công Quý · 2A202603149).

Triển khai:
- todo5_bai3_cau_truc(L, flag, gop_frame)
- tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame)

Mọi cờ: phan='dms', doi_tuong=<clip>, vi_tri='<start>-<end>' (gộp frame liền nhau bằng gop_frame),
bai='Bài 3'. Trái/phải TÍNH THEO ẢNH. Chỉ dùng thư viện chuẩn.
"""
from collections import Counter, defaultdict

from cabin_chuan import SKELETON, kc

BAI = "Bài 3"

# Point ID dùng cho các kiểm tra vị trí
MAT = SKELETON["mattrai"] + SKELETON["matphai"]   # 14–29
MUI = SKELETON["songmui"]                         # 10–13
MIENG = SKELETON["moingoai"]                      # 30–41

# Ngưỡng tuỳ chọn
BIEN_HOP = 0.05     # biên nới hộp mặt: 5% bề rộng/cao hộp (điểm viền lông mày/cằm hay sát mép hộp)
NGUONG_NHAY = 0.10  # skeleton dịch > 10% bề rộng mặt giữa 2 frame liên tiếp


# ---------------------------------------------------------------------
# Tiện ích đọc số an toàn
# ---------------------------------------------------------------------
def _so(v):
    """Chuỗi -> float; rỗng / không phải số -> None."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _so_nguyen(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


def _diem_hop_le(dong):
    """Các dòng có toạ độ số và outside == '0' -> list (point_id, x, y, dòng)."""
    out = []
    for p in dong:
        if p.get("outside") != "0" or p.get("x", "") == "":
            continue
        pid, x, y = _so_nguyen(p.get("point_id")), _so(p.get("x")), _so(p.get("y"))
        if pid is None or x is None or y is None:
            continue
        out.append((pid, x, y, p))
    return out


def _trung_binh(ds):
    return sum(ds) / len(ds) if ds else None


def _frame_theo_clip(L):
    """clip -> list frame (đã sắp) có dòng điểm trong face_points."""
    fc = defaultdict(list)
    for (clip, frame) in L["diem"]:
        fc[clip].append(frame)
    for c in fc:
        fc[c].sort()
    return fc


def _hop_mat(L):
    """(clip, frame) -> (x1, y1, x2, y2) lấy từ frames.csv; bỏ dòng thiếu/hỏng số."""
    hop = {}
    for clip, rows in L["frames"].items():
        for r in rows:
            f = _so_nguyen(r.get("frame"))
            b = tuple(_so(r.get(k)) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            if f is None or None in b:
                continue
            hop[(clip, f)] = b
    return hop


def _bao_co(flag, gop_frame, ghi, quy_tac, muc):
    """ghi: clip -> {frame: (kieu, vi_du)}. Gộp frame liền nhau rồi gọi flag() theo đoạn.

    kieu  : mô tả không chứa số đo (để gom các frame cùng loại lỗi), ví dụ "point 20 lặp".
    vi_du : số đo cụ thể của frame đầu đoạn (giúp người kiểm mở đúng chỗ).
    """
    for clip in sorted(ghi):
        theo_frame = ghi[clip]
        for s, e in gop_frame(list(theo_frame)):
            trong = [f for f in sorted(theo_frame) if s <= f <= e]
            kieu = []
            for f in trong:
                k = theo_frame[f][0]
                if k not in kieu:
                    kieu.append(k)
            them = f" (+{len(kieu) - 3} kiểu khác)" if len(kieu) > 3 else ""
            ct = f"{len(trong)} frame: " + "; ".join(kieu[:3]) + them
            vd = theo_frame[trong[0]][1]
            if vd:
                ct += f" | frame {trong[0]}: {vd}"
            flag("dms", clip, f"{s}-{e}", quy_tac, muc, BAI, ct)


def _point_lap(dong):
    """Các (group, point_id, số lần) xuất hiện > 1 lần trong cùng group."""
    dem = Counter((p.get("group", ""), str(p.get("point_id", "")).strip()) for p in dong)
    lap = [(g, pid, n) for (g, pid), n in dem.items() if n > 1]
    return sorted(lap, key=lambda t: (t[0], _so_nguyen(t[1]) if _so_nguyen(t[1]) is not None else 999, t[1]))


def _dao_trai_phai(dong):
    """Theo ẢNH, từng group: list (group, trai, phai, x̄_trai, x̄_phai) khi x̄_trai >= x̄_phai.
    Chỉ dùng điểm có toạ độ và outside == '0'; skeleton không còn điểm dùng được -> bỏ qua cặp đó."""
    theo_group = defaultdict(list)
    for p in dong:
        theo_group[p.get("group", "")].append(p)
    loi = []
    for g, ds in sorted(theo_group.items()):
        xs = defaultdict(list)
        for pid, x, _y, _p in _diem_hop_le(ds):
            xs[pid].append(x)
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xt = _trung_binh([x for pid in SKELETON[trai] for x in xs.get(pid, [])])
            xp = _trung_binh([x for pid in SKELETON[phai] for x in xs.get(pid, [])])
            if xt is not None and xp is not None and xt >= xp:
                loi.append((g, trai, phai, xt, xp))
    return loi


# ---------------------------------------------------------------------
# TODO-5
# ---------------------------------------------------------------------
def todo5_bai3_cau_truc(L, flag, gop_frame):
    """TODO-5 (Bài 3 · Facial Landmark 50).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - trung_point_id : Point ID lặp trong cùng (clip, frame, group)
    - thieu_skeleton : skeleton không có dòng nào trong (clip, frame)
    - occ_va_out     : điểm vừa occluded == '1' vừa outside == '1'
    - dao_trai_phai  : mean_x(mattrai) >= mean_x(matphai) hoặc mean_x(longmaytrai) >= mean_x(longmayphai)

    Ghi chú:
    - thieu_skeleton xét theo DÒNG (kể cả dòng outside=1, x rỗng): khẩu trang đánh môi outside=1
      nhưng vẫn đủ dòng -> KHÔNG cờ (bẫy CAB-L01-012).
    - Frame có trong frames.csv nhưng không có dòng điểm nào -> thiếu cả 7 skeleton.
    - dao_trai_phai chỉ dùng điểm có toạ độ và outside == '0'; skeleton không còn điểm dùng được thì bỏ qua cặp đó.
    """
    ghi = {q: defaultdict(dict) for q in ("trung_point_id", "thieu_skeleton", "occ_va_out", "dao_trai_phai")}

    # mọi (clip, frame) cần xét: có dòng điểm hoặc có trong frames.csv
    tat_ca = set(L["diem"].keys())
    for clip, rows in L["frames"].items():
        for r in rows:
            f = _so_nguyen(r.get("frame"))
            if f is not None:
                tat_ca.add((clip, f))

    for (clip, frame) in sorted(tat_ca):
        dong = L["diem"].get((clip, frame), [])   # .get không tạo khoá mới trong defaultdict

        # 1) trung_point_id
        lap = _point_lap(dong)
        if lap:
            ghi["trung_point_id"][clip][frame] = (
                "; ".join(f"group {g}: point {pid} lặp" for g, pid, _n in lap),
                "; ".join(f"point {pid} xuất hiện {n} lần" for _g, pid, n in lap))

        # 2) thieu_skeleton: skeleton coi là có nếu có >= 1 dòng (theo cột skeleton hoặc theo point_id),
        #    KHÔNG quan tâm outside/x rỗng -> khẩu trang (môi outside=1, vẫn có dòng) không bị cờ
        co_mat = set()
        for p in dong:
            if p.get("skeleton", "") in SKELETON:
                co_mat.add(p["skeleton"])
            pid = _so_nguyen(p.get("point_id"))
            co_mat.update(ten for ten, ds in SKELETON.items() if pid in ds)
        thieu = [s for s in SKELETON if s not in co_mat]
        if thieu:
            ghi["thieu_skeleton"][clip][frame] = (
                "thiếu skeleton " + ", ".join(thieu),
                "không có dòng nào trong face_points" if not dong else f"có {len(dong)} dòng")

        # 3) occ_va_out: so sánh chuỗi '1' (dữ liệu CSV là chuỗi)
        hai = sorted({str(p.get("point_id", "")).strip() for p in dong
                      if p.get("occluded") == "1" and p.get("outside") == "1"},
                     key=lambda v: (_so_nguyen(v) is None, _so_nguyen(v) or 0, v))
        if hai:
            ghi["occ_va_out"][clip][frame] = ("point " + ",".join(hai) + " vừa Occluded vừa Outside", "")

        # 4) dao_trai_phai (trái/phải theo ảnh)
        loi = _dao_trai_phai(dong)
        if loi:
            ghi["dao_trai_phai"][clip][frame] = (
                "; ".join(f"{trai} không nằm bên trái {phai} (theo ảnh)" for _g, trai, phai, _a, _b in loi),
                "; ".join(f"x̄ {trai}={xt:.0f} >= x̄ {phai}={xp:.0f}" for _g, trai, phai, xt, xp in loi))

    for q, g in ghi.items():
        _bao_co(flag, gop_frame, g, q, "cao")


# ---------------------------------------------------------------------
# Điểm cộng · Vị trí Bài 3
# ---------------------------------------------------------------------
def _diem_an_toan(L, diem_dung_duoc, clip, frame):
    """Dùng diem_dung_duoc của kiem_cabin; nếu dữ liệu hỏng (x/y không phải số) thì tự lọc."""
    try:
        return diem_dung_duoc(L, clip, frame)
    except (TypeError, ValueError, KeyError):
        return {pid: (x, y) for pid, x, y, _p in _diem_hop_le(L["diem"].get((clip, frame), []))}


def _frame_loi_cau_truc(L):
    """(clip, frame) bị trùng Point ID hoặc đảo trái/phải -> bỏ qua khi tính nhảy điểm
    (đã có cờ mức cao; tính tiếp chỉ sinh cờ nhảy giả ở đầu/cuối đoạn đảo)."""
    return {k for k, dong in L["diem"].items() if _point_lap(dong) or _dao_trai_phai(dong)}


def _dich_skeleton(a, b, ds):
    """Độ dịch trung bình của các điểm chung (trong ds) giữa 2 frame; None nếu không có điểm chung."""
    chung = [p for p in ds if p in a and p in b]
    if not chung:
        return None
    return sum(kc(a[p], b[p]) for p in chung) / len(chung)


def tuychon_bai3_vi_tri(L, flag, diem_dung_duoc, gop_frame):
    """(+) Vị trí Bài 3.

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - diem_ngoai_hop : điểm không outside nằm ngoài hộp mặt (face_x1..face_y2), nới biên 5% (muc='tb')
    - nhay_diem      : skeleton nhảy > 10% bề rộng mặt giữa hai frame liên tiếp f-1 -> f; báo frame f (muc='tb')
    - thu_tu_doc     : thứ tự dọc mắt < mũi < miệng (muc='thap')

    GIỚI HẠN thu_tu_doc: camera đặt trên táp-lô nhìn ngược lên mặt. Khi tài xế ngẩng đầu nhìn trần
    (kịch bản DMS-06, head='up'), hình chiếu có thể làm mắt nằm THẤP hơn mũi/miệng trong ảnh — đó là
    nhãn HỢP LỆ, không phải lỗi. Vì vậy: (1) bỏ qua frame có head='up'; (2) chỉ để muc='thap'; mỗi cờ
    chỉ là câu hỏi cho người kiểm (mở frame xem nhãn head hay điểm Bài 3 sai), không phải kết luận.

    nhay_diem: một điểm/skeleton đặt sai đúng 1 frame sẽ tạo 2 bước nhảy (f-1->f và f->f+1).
    Nếu ở f+1 skeleton đã quay về gần vị trí f-1 thì chỉ báo f (frame đặt sai), không báo f+1.
    Bỏ qua cặp frame có frame bị trùng Point ID / đảo trái-phải (đã có cờ cao ở TODO-5).
    """
    hop = _hop_mat(L)
    frame_clip = _frame_theo_clip(L)
    head = {(c, _so_nguyen(r.get("frame"))): r.get("head", "") for c, rs in L["frames"].items() for r in rs}
    bo_qua = _frame_loi_cau_truc(L)

    ngoai = defaultdict(dict)
    nhay = defaultdict(dict)
    doc = defaultdict(dict)

    for clip, frames in frame_clip.items():
        truoc_f, truoc_d = None, {}      # frame liền trước và điểm (đã bỏ điểm ngoài hộp) để tính nhảy
        goc_nhay = {}                    # (frame f đã báo nhảy, skeleton) -> điểm ở f-1 (để nhận ra bước quay về)
        for frame in frames:
            d = _diem_an_toan(L, diem_dung_duoc, clip, frame)
            b = hop.get((clip, frame))

            # 1) diem_ngoai_hop: hộp mặt nới biên BIEN_HOP mỗi phía
            ra = set()
            if b and abs(b[2] - b[0]) > 0 and abs(b[3] - b[1]) > 0:   # hộp suy biến (rộng/cao = 0) -> bỏ qua
                x1, y1, x2, y2 = b
                bx, by = BIEN_HOP * abs(x2 - x1), BIEN_HOP * abs(y2 - y1)
                lo_x, hi_x = min(x1, x2) - bx, max(x1, x2) + bx
                lo_y, hi_y = min(y1, y2) - by, max(y1, y2) + by
                ra = {p for p, (x, y) in d.items() if not (lo_x <= x <= hi_x and lo_y <= y <= hi_y)}
                if ra:
                    ds = sorted(ra)
                    ngoai[clip][frame] = (
                        "point " + ",".join(map(str, ds[:8])) + ("…" if len(ds) > 8 else "") + " ngoài hộp mặt",
                        "; ".join(f"point {p}=({d[p][0]:.0f},{d[p][1]:.0f})" for p in ds[:3])
                        + f" ngoài hộp ({x1:.0f},{y1:.0f})-({x2:.0f},{y2:.0f})")

            # 2) nhay_diem: chỉ xét 2 frame liền nhau, cả 2 không lỗi cấu trúc, bề rộng mặt > 0.
            #    Bỏ điểm đã ngoài hộp (đã có cờ diem_ngoai_hop) để một lỗi không bị báo 2 mã.
            w = abs(b[2] - b[0]) if b else 0
            d_xet = {p: v for p, v in d.items() if p not in ra}
            if (truoc_f == frame - 1 and w > 0 and (clip, frame) not in bo_qua
                    and (clip, truoc_f) not in bo_qua):
                nhay_sk = []
                for ten, ds in SKELETON.items():
                    dich = _dich_skeleton(truoc_d, d_xet, ds)
                    if dich is None or dich <= NGUONG_NHAY * w:
                        continue
                    # f-1 vừa bị báo nhảy và f quay về gần vị trí f-2 -> bước quay về, không báo lại
                    goc = goc_nhay.get((truoc_f, ten))
                    if goc is not None:
                        ve = _dich_skeleton(goc, d_xet, ds)
                        if ve is not None and ve <= NGUONG_NHAY * w:
                            continue
                    nhay_sk.append((ten, dich))
                    goc_nhay[(frame, ten)] = truoc_d
                if nhay_sk:
                    nhay[clip][frame] = (
                        "; ".join(f"{ten} nhảy > 10% bề rộng mặt" for ten, _ in nhay_sk),
                        "; ".join(f"{ten} dịch {dich:.0f}px > {NGUONG_NHAY * w:.0f}px (w={w:.0f})"
                                  for ten, dich in nhay_sk))

            # 3) thu_tu_doc (bỏ qua head='up' — mặt ngửa với camera táp-lô là hợp lệ)
            if head.get((clip, frame)) != "up":
                ym = _trung_binh([d[p][1] for p in MAT if p in d])
                yn = _trung_binh([d[p][1] for p in MUI if p in d])
                yi = _trung_binh([d[p][1] for p in MIENG if p in d])
                if None not in (ym, yn, yi) and not (ym < yn < yi):
                    doc[clip][frame] = ("thứ tự dọc sai (cần y mắt < y mũi < y miệng)",
                                        f"y mắt={ym:.0f}, mũi={yn:.0f}, miệng={yi:.0f}")

            truoc_f, truoc_d = frame, d_xet

    _bao_co(flag, gop_frame, ngoai, "diem_ngoai_hop", "tb")
    _bao_co(flag, gop_frame, nhay, "nhay_diem", "tb")
    _bao_co(flag, gop_frame, doc, "thu_tu_doc", "thap")
