"""qc_oms.py — Nhánh feat/oms-vinh (Trần Đình Quang Vinh · 2A202603041).

Triển khai:
- todo6_bai2_mat_na(L, flag)
- todo7_bai4_pose(L, flag)
- tuychon_oms_nang_cao(L, flag)
"""
from collections import defaultdict
from itertools import combinations

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def _theo_lop(L, annotations):
    theo_lop = defaultdict(list)
    for ann in annotations:
        theo_lop[L["ten_lop"][ann["category_id"]]].append(ann)
    return theo_lop


def _flag_oms(flag, img_id, ann_ids, quy_tac, muc, bai, chi_tiet):
    vi_tri = "ann=" + ";".join(map(str, ann_ids))
    flag("oms", str(img_id), vi_tri, quy_tac, muc, bai, chi_tiet)


def _toa_do(diem):
    if diem and diem["outside"] == "0" and diem["x"] != "" and diem["y"] != "":
        return float(diem["x"]), float(diem["y"])
    return None


def _visible(diem):
    return _toa_do(diem) is not None and diem["occluded"] == "0"


def _ve_mat_na(ann, kich_thuoc):
    anh = Image.new("1", kich_thuoc)
    ve = ImageDraw.Draw(anh)
    for polygon in ann.get("segmentation", []):
        if len(polygon) >= 6 and len(polygon) % 2 == 0:
            ve.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
    return np.asarray(anh, dtype=bool)


def _chua_diem(vung, x, y):
    x1, y1, x2, y2 = vung
    return x1 <= x <= x2 and y1 <= y <= y2


def todo6_bai2_mat_na(L, flag):
    """TODO-6 (Bài 2 · Mặt nạ dây an toàn, category 'seatbelt').

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<id>[;<id>]'):
    - thieu_mat_na   : person belt=fastened mà ghế đó không có mặt nạ part=diagonal
    - mat_na_phu_tay : cổ tay (pose 10, 11) Visible nằm trong polygon dây chéo
    - mat_na_trung   : hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
    """
    kich_thuoc = {anh["id"]: (anh["width"], anh["height"]) for anh in L["coco"]["images"]}
    for img_id, anns in L["anh"].items():
        theo_lop = _theo_lop(L, anns)
        mat_na = []
        day_cheo = defaultdict(list)
        for ann in theo_lop["seatbelt"]:
            pixels = _ve_mat_na(ann, kich_thuoc[img_id])
            mat_na.append((ann["id"], pixels, np.count_nonzero(pixels)))
            at = ann.get("attributes", {})
            if at.get("part") == "diagonal" and at.get("seat"):
                day_cheo[at["seat"]].append((ann["id"], pixels))

        for person in theo_lop["person"]:
            person_id = person["id"]
            at = person.get("attributes", {})
            ghe = at.get("seat")
            if ghe and at.get("belt") == "fastened" and not day_cheo[ghe]:
                _flag_oms(flag, img_id, (person_id,), "thieu_mat_na", "cao", "Bài 2",
                          f"{ghe}: belt=fastened, thiếu mặt nạ dây chéo")
            pose = L["pose"].get(person_id, {})
            for mask_id, pixels in day_cheo.get(ghe, ()):
                cao, rong = pixels.shape
                bi_phu = []
                for so in (10, 11):
                    diem = pose.get(so)
                    if not _visible(diem):
                        continue
                    x, y = _toa_do(diem)
                    if 0 <= x < rong and 0 <= y < cao and pixels[int(y), int(x)]:
                        bi_phu.append(f"{so} ({x:g}, {y:g})")
                if bi_phu:
                    _flag_oms(flag, img_id, (mask_id, person_id), "mat_na_phu_tay", "cao", "Bài 2",
                              f"{ghe}: mặt nạ dây chéo chứa cổ tay Visible " + ", ".join(bi_phu))

        for (id1, mask1, area1), (id2, mask2, area2) in combinations(mat_na, 2):
            dien_tich_nho = min(area1, area2)
            if not dien_tich_nho:
                continue
            ty_le = np.count_nonzero(mask1 & mask2) / dien_tich_nho
            if ty_le > 0.30:
                _flag_oms(flag, img_id, (id1, id2), "mat_na_trung", "cao", "Bài 2",
                          f"Hai mặt nạ giao {ty_le:.1%} diện tích mặt nạ nhỏ hơn")


def todo7_bai4_pose(L, flag):
    """TODO-7 (Bài 4 · Human Pose 17 điểm, L = trái ảnh = số lẻ).

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<person_id>'):
    - thieu_pose       : person không có skeleton nào
    - pose_occ_out     : điểm vừa occluded == '1' vừa outside == '1'
    - pose_thieu_scope : < 6 điểm Visible (còn mốc đầu 1-5) mà scope != 'UNCERTAIN_SCOPE'
    - pose_dao_lr      : x(7) >= x(6) hoặc x(13) >= x(12) (KHÔNG kiểm cổ tay 10/11)
    """
    for img_id, anns in L["anh"].items():
        for person in _theo_lop(L, anns)["person"]:
            person_id = person["id"]
            pose = L["pose"].get(person_id)
            if not pose:
                _flag_oms(flag, img_id, (person_id,), "thieu_pose", "cao", "Bài 4",
                          "Không có dòng pose cho person_ann_id")
                continue

            diem_xung_dot = [so for so, diem in sorted(pose.items())
                             if diem["occluded"] == diem["outside"] == "1"]
            if diem_xung_dot:
                _flag_oms(flag, img_id, (person_id,), "pose_occ_out", "cao", "Bài 4",
                          f"Occluded và Outside cùng bật ở điểm {diem_xung_dot}")

            so_visible = sum(_visible(diem) for diem in pose.values())
            co_moc_dau = any(_toa_do(pose.get(so)) is not None for so in MOC_DAU)
            co_scope = any(diem.get("scope") == "UNCERTAIN_SCOPE" for diem in pose.values())
            if so_visible < NGUONG_POSE_VISIBLE and co_moc_dau and not co_scope:
                _flag_oms(flag, img_id, (person_id,), "pose_thieu_scope", "tb", "Bài 4",
                          f"Có mốc đầu, {so_visible}/17 điểm Visible, thiếu UNCERTAIN_SCOPE")

            cap_dao = []
            for phai, trai in ((6, 7), (12, 13)):
                xy_phai = _toa_do(pose.get(phai))
                xy_trai = _toa_do(pose.get(trai))
                if xy_phai is not None and xy_trai is not None and xy_trai[0] >= xy_phai[0]:
                    cap_dao.append(f"x({trai})={xy_trai[0]:g} ≥ x({phai})={xy_phai[0]:g}")
            if cap_dao:
                _flag_oms(flag, img_id, (person_id,), "pose_dao_lr", "cao", "Bài 4",
                          "Vai/hông lệch thứ tự trái–phải theo ảnh: " + ", ".join(cap_dao))


def tuychon_oms_nang_cao(L, flag):
    """(+) OMS nâng cao.

    Mã quy tắc (phan='oms', doi_tuong=str(img_id), vi_tri='ann=<id>'):
    - seat_theo_hong    : trung điểm hông (pose 12-13) rơi vào vùng ghế khác (so_do_ghe.json)
    - belt_khong_can_cu : belt=fastened mà cả hai vai (pose 6, 7) không Visible
    - ghe_tre_lech      : person nằm trong box child_seat nhưng khác seat
    - ghe_tre_khong_tre : child_seat không có trẻ (muc='thap', phải mở ảnh xác nhận)
    """
    for img_id, anns in L["anh"].items():
        theo_lop = _theo_lop(L, anns)
        nguoi = theo_lop["person"]
        ghe_co_tre = set()
        for person in nguoi:
            person_id = person["id"]
            at = person.get("attributes", {})
            ghe = at.get("seat")
            if at.get("age") == "child" and ghe:
                ghe_co_tre.add(ghe)

            pose = L["pose"].get(person_id, {})
            hong_phai, hong_trai = (_toa_do(pose.get(so)) for so in (12, 13))
            if ghe and hong_phai is not None and hong_trai is not None:
                x = (hong_phai[0] + hong_trai[0]) / 2
                y = (hong_phai[1] + hong_trai[1]) / 2
                ghe_theo_hong = [ten for ten, vung in L["vung_ghe"].items() if _chua_diem(vung, x, y)]
                if len(ghe_theo_hong) == 1 and ghe != ghe_theo_hong[0]:
                    _flag_oms(flag, img_id, (person_id,), "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                              f"Hông ({x:.1f}, {y:.1f}) nằm ở {ghe_theo_hong[0]}, nhãn seat={ghe}")

            if at.get("belt") == "fastened" and not any(_visible(pose.get(so)) for so in (6, 7)):
                _flag_oms(flag, img_id, (person_id,), "belt_khong_can_cu", "tb", "Bài 1",
                          "belt=fastened nhưng pose không có vai Visible, cần mở ảnh kiểm dây")

        for child_seat in theo_lop["child_seat"]:
            ghe = child_seat.get("attributes", {}).get("seat")
            if not ghe:
                continue
            child_seat_id = child_seat["id"]
            x, y, w, h = child_seat["bbox"]
            for person in nguoi:
                ghe_nguoi = person.get("attributes", {}).get("seat")
                px, py, pw, ph = person["bbox"]
                if ghe_nguoi and ghe_nguoi != ghe and _chua_diem((x, y, x + w, y + h),
                                                               px + pw / 2, py + ph / 2):
                    _flag_oms(flag, img_id, (person["id"], child_seat_id), "ghe_tre_lech", "tb", "Bài 1",
                              f"Tâm hộp person seat={ghe_nguoi} nằm trong hộp child_seat seat={ghe}")

            if ghe not in ghe_co_tre:
                _flag_oms(flag, img_id, (child_seat_id,), "ghe_tre_khong_tre", "thap", "Bài 1",
                          f"{ghe}: ghế trống hoặc thiếu nhãn trẻ, cần mở ảnh phân biệt")
