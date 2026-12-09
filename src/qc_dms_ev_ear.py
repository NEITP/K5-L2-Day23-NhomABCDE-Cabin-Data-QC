"""qc_dms_ev_ear.py — Nhánh feat/dms-ev-ear-phong (Trần Phạm Hoàng Phong · 2A202603198).

Triển khai:
- todo3_dms_su_kien_vs_frame(L, flag, gop_frame)
- todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame)
- tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame)
"""
import statistics
from collections import Counter, defaultdict

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs


def _su_kien_hop_le(ev_type, start, end, by_frame):
    """Kiểm tra tính nhất quán giữa một sự kiện và các frame trong [start, end]."""
    seg = [by_frame[f] for f in range(start, end + 1) if f in by_frame]
    if not seg:
        return False, "không có frame dữ liệu trong khoảng sự kiện"
    if ev_type == "eyes_closed":
        n_open = sum(1 for r in seg if r["eye"] == "open")
        if n_open > 0:
            return False, f"eyes_closed có {n_open}/{len(seg)} frame eye=open"
    elif ev_type == "yawn":
        n_yawn = sum(1 for r in seg if r["mouth"] == "yawn")
        if n_yawn * 2 < len(seg):
            return False, f"yawn chỉ có {n_yawn}/{len(seg)} frame mouth=yawn (<50%)"
    elif ev_type == "phone":
        n_phone = sum(1 for r in seg if r["gaze"] == "phone")
        if n_phone * 2 < len(seg):
            return False, f"phone chỉ có {n_phone}/{len(seg)} frame gaze=phone (<50%)"
    return True, ""


def _parse_ky_vong(su_kien_ky_vong):
    """Chuyển chuỗi su_kien_ky_vong (vd: 'eyes_closed=1;yawn=1' hoặc '-') thành Counter."""
    exp = Counter()
    text = (su_kien_ky_vong or "").strip()
    if not text or text == "-":
        return exp
    for part in text.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            exp[k.strip()] = int(v.strip())
    return exp


def todo3_dms_su_kien_vs_frame(L, flag, gop_frame):
    """TODO-3 (DMS · Đối chiếu 2 chiều events.csv <-> frames.csv).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - su_kien_vs_frame
    - frame_thieu_su_kien
    - gia_tri_khong_hop_le
    - chong_lan
    """
    clips = sorted(set(L["frames"]) | set(L["events"]))
    for clip in clips:
        frs = L["frames"].get(clip, [])
        evs = L["events"].get(clip, [])
        by_frame = {int(r["frame"]): r for r in frs}

        # 1. Sự kiện cùng loại chồng lấn (chỉ xét sự kiện end >= start)
        by_type = defaultdict(list)
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            if t >= s:
                by_type[e["event"]].append((s, t, e))

        bo_qua_le_chong = set()
        for ev_type, items in sorted(by_type.items()):
            items.sort(key=lambda x: (x[0], x[1]))
            for i in range(len(items)):
                s1, t1, e1 = items[i]
                for j in range(i + 1, len(items)):
                    s2, t2, e2 = items[j]
                    if max(s1, s2) <= min(t1, t2):
                        flag(
                            "dms",
                            clip,
                            f"{min(s1, s2)}-{max(t1, t2)}",
                            "chong_lan",
                            "cao",
                            "DMS",
                            f"{ev_type}: dòng {e1['row']} ({s1}-{t1}) chồng dòng {e2['row']} ({s2}-{t2})",
                        )
                        ok1, _ = _su_kien_hop_le(ev_type, s1, t1, by_frame)
                        ok2, _ = _su_kien_hop_le(ev_type, s2, t2, by_frame)
                        if ok1 and not ok2:
                            bo_qua_le_chong.add(id(e2))
                        elif ok2 and not ok1:
                            bo_qua_le_chong.add(id(e1))

        # 2. Sự kiện -> frame (bỏ qua sự kiện đảo hoặc quá ngắn đã bắt bởi dms_bang_su_kien)
        for e in evs:
            s, t, ev_type = int(e["start"]), int(e["end"]), e["event"]
            if t < s or (t - s + 1) < SO_FRAME_TOI_THIEU.get(ev_type, 1):
                continue
            ok, ly_do = _su_kien_hop_le(ev_type, s, t, by_frame)
            if not ok and id(e) not in bo_qua_le_chong:
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", f"dòng {e['row']}: {ly_do}")

        # 3. Frame -> sự kiện (dùng sorted(start, end) để không cờ nhầm sự kiện bị gõ ngược)
        checks = (
            ("eyes_closed", "eye", "closed"),
            ("yawn", "mouth", "yawn"),
            ("phone", "gaze", "phone"),
        )
        for ev_type, col, val in checks:
            min_len = SO_FRAME_TOI_THIEU[ev_type]
            for idx_s, idx_e in runs([r[col] == val for r in frs]):
                if idx_e - idx_s + 1 < min_len:
                    continue
                fs, fe = int(frs[idx_s]["frame"]), int(frs[idx_e]["frame"])
                run_len = fe - fs + 1
                covered = False
                for e in evs:
                    if e["event"] != ev_type:
                        continue
                    es, ee = sorted((int(e["start"]), int(e["end"])))
                    overlap = max(0, min(fe, ee) - max(fs, es) + 1)
                    if overlap * 2 >= run_len:
                        covered = True
                        break
                if not covered:
                    flag(
                        "dms",
                        clip,
                        f"{fs}-{fe}",
                        "frame_thieu_su_kien",
                        "cao",
                        "DMS",
                        f"{col}={val} liên tục {run_len} frame ({fs}-{fe}) thiếu sự kiện {ev_type}",
                    )

        # 4. Nhãn từng frame nằm ngoài tập GIA_TRI
        for col, hop_le in GIA_TRI.items():
            bad_frames = [int(r["frame"]) for r in frs if r.get(col, "") not in hop_le]
            for s, e in gop_frame(bad_frames):
                flag(
                    "dms",
                    clip,
                    f"{s}-{e}",
                    "gia_tri_khong_hop_le",
                    "cao",
                    "DMS",
                    f"cột {col} có giá trị ngoài {hop_le}",
                )


def todo4_dms_ear(L, flag, diem_dung_duoc, gop_frame):
    """TODO-4 (DMS x Bài 3 · EAR theo từng clip).

    Mã quy tắc (phan='dms', doi_tuong=clip, vi_tri=f'{s}-{e}'):
    - ear_vs_nhan
    Lưu ý: ngưỡng mở = trung vị EAR lúc eye=open của chính clip đó; cờ đoạn >= 5 frame < 45% mức mở.
    """
    for clip, frs in sorted(L["frames"].items()):
        pts_by_f = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"])) for r in frs}
        eye_by_frame = defaultdict(dict)

        for mat in ("mattrai", "matphai"):
            ear_seq = [ear_mat(pts_by_f[int(r["frame"])], mat) for r in frs]
            open_vals = [v for r, v in zip(frs, ear_seq) if r["eye"] == "open" and v is not None]
            if not open_vals:
                continue
            med = statistics.median(open_vals)
            thr = 0.45 * med
            low = [r["eye"] == "open" and v is not None and v < thr for r, v in zip(frs, ear_seq)]
            for idx_s, idx_e in runs(low):
                if idx_e - idx_s + 1 >= 5:
                    for k in range(idx_s, idx_e + 1):
                        eye_by_frame[int(frs[k]["frame"])][mat] = med

        for s, e in gop_frame(list(eye_by_frame.keys())):
            sides = {}
            for f in range(s, e + 1):
                sides.update(eye_by_frame.get(f, {}))
            mo_ta = ", ".join(f"{m} (mở med={v:.3f})" for m, v in sorted(sides.items()))
            flag(
                "dms",
                clip,
                f"{s}-{e}",
                "ear_vs_nhan",
                "tb",
                "DMS × Bài 3",
                f"eye=open nhưng EAR < 45% mức mở trên {mo_ta}",
            )


def tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc, gop_frame):
    """(+) MAR & Kịch bản.

    Mã quy tắc (phan='dms', doi_tuong=clip):
    - mar_vs_nhan   : vi_tri=f'{s}-{e}' (MAR cao >= 10 frame mà mouth != 'yawn')
    - lech_kich_ban : vi_tri='' (số sự kiện khác su_kien_ky_vong trong kich_ban.csv)
    """
    manifest_by_file = {r["file"]: r for r in L["manifest"]}

    for clip, frs in sorted(L["frames"].items()):
        mar_seq = [mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frs]
        closed_vals = [v for r, v in zip(frs, mar_seq) if r["mouth"] == "closed" and v is not None]
        base = statistics.median(closed_vals) if closed_vals else 0.06
        # Ngưỡng hiệu chỉnh từ baseline miệng đóng, cao hơn rõ mức talk (~0.30) để tránh bẫy noi_khong_phai_ngap
        thr = max(0.50, base + 0.40)

        high = [r["mouth"] not in ("yawn", "occluded") and v is not None and v > thr for r, v in zip(frs, mar_seq)]
        for idx_s, idx_e in runs(high):
            if idx_e - idx_s + 1 >= 10:
                fs, fe = int(frs[idx_s]["frame"]), int(frs[idx_e]["frame"])
                seg_vals = [v for v in mar_seq[idx_s:idx_e + 1] if v is not None]
                med_seg = statistics.median(seg_vals)
                flag(
                    "dms",
                    clip,
                    f"{fs}-{fe}",
                    "mar_vs_nhan",
                    "tb",
                    "DMS × Bài 3",
                    f"MAR cao (med={med_seg:.3f} > ngưỡng {thr:.3f}, base={base:.3f}) liên tục {idx_e - idx_s + 1} frame mà mouth != yawn",
                )

    for clip in sorted(set(L["frames"]) | set(L["events"])):
        man = manifest_by_file.get(f"{clip}.mp4")
        if not man:
            continue
        scen = man.get("scenario", "")
        kb = L["kich_ban"].get(scen)
        if not kb:
            continue
        exp = _parse_ky_vong(kb.get("su_kien_ky_vong"))
        actual = Counter(e["event"] for e in L["events"].get(clip, []))
        if actual != exp:
            flag(
                "dms",
                clip,
                "",
                "lech_kich_ban",
                "tb",
                "DMS",
                f"kịch bản {scen} kỳ vọng {dict(exp)} nhưng events.csv có {dict(actual)}",
            )
