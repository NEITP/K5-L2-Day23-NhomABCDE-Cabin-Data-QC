"""Tests for the Day 23 grading, viewer regressions, and control cases."""

import ast
import csv
import importlib
import inspect
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


def _ast_is_pass_only(func):
    """Return True if func body contains only a docstring and/or pass."""
    try:
        src = textwrap.dedent(inspect.getsource(func))
        tree = ast.parse(src)
    except (OSError, TypeError, SyntaxError):
        return False
    fdef = next((n for n in tree.body if isinstance(n, ast.FunctionDef)), None)
    if fdef is None:
        return False
    stmts = [
        s for s in fdef.body
        if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))
    ]
    return len(stmts) == 1 and isinstance(stmts[0], ast.Pass)


def _is_unimplemented(func_name, module_name=None):
    """Detect whether a kiem_cabin hook (or its delegated qc_* module) is still a stub."""
    fn = getattr(qc, func_name, None)
    if fn is None or _ast_is_pass_only(fn):
        return True
    if module_name:
        try:
            mod = importlib.import_module(module_name)
        except ImportError:
            return True
        sub = getattr(mod, func_name, None)
        if sub is None or _ast_is_pass_only(sub):
            return True
    return False


def _run_checker(fn, lot):
    """Run a kiem_cabin checker function against a synthetic lot fixture and return its flags."""
    captured = []
    with patch.object(qc, "FLAGS", captured):
        fn(lot)
    return list(captured)


def _make_face_points(clip, frame, eye_open=0.30, mouth_mar=0.08, *,
                      cx=640.0, cy=380.0, head_up=False, mask_outside=False,
                      oob_point11=False, jump_lip_dx=0.0):
    """Build a valid 50-point Bài 3 landmark frame with optional controlled perturbations."""
    rows = []

    def add(skel, pid, x, y, occ="0", out="0"):
        rows.append({
            "clip": clip,
            "frame": str(frame),
            "group": "F1",
            "skeleton": skel,
            "point_id": str(pid),
            "x": "" if out == "1" else f"{x:.1f}",
            "y": "" if out == "1" else f"{y:.1f}",
            "occluded": occ,
            "outside": out,
        })

    # Eyebrows: longmaytrai (0-4) left of image, longmayphai (5-9) right of image
    for i in range(5):
        add("longmaytrai", i, cx - 95 + i * 14, cy - 82)
    for i in range(5):
        add("longmayphai", 5 + i, cx + 39 + i * 14, cy - 82)

    # Nose bridge (10-13): shifted above eyes when head_up=True (camera táp-lô DMS-06)
    nose_top = cy - 62 if head_up else cy - 30
    for i in range(4):
        nx = cx + 180.0 if (oob_point11 and i == 1) else cx
        ny = nose_top + i * (4 if head_up else 16)
        add("songmui", 10 + i, nx, ny)

    # Eyes: mattrai (14-21), matphai (22-29); EAR = dy / dx
    eye_y = cy - 42 if head_up else cy - 46
    for skel, base_id, ex in (("mattrai", 14, cx - 64), ("matphai", 22, cx + 64)):
        w = 40.0
        dy = eye_open * w / 2.0
        pts = [
            (ex - w / 2, eye_y),          # +0 left corner
            (ex - w / 4, eye_y - dy),     # +1 upper-left
            (ex,         eye_y - dy),     # +2 upper-mid
            (ex + w / 4, eye_y - dy),     # +3 upper-right
            (ex + w / 2, eye_y),          # +4 right corner
            (ex + w / 4, eye_y + dy),     # +5 lower-right
            (ex,         eye_y + dy),     # +6 lower-mid
            (ex - w / 4, eye_y + dy),     # +7 lower-left
        ]
        for off, (px, py) in enumerate(pts):
            add(skel, base_id + off, px, py)

    # Outer mouth (30-41) and inner mouth (42-49); MAR = kc(44, 48) / kc(42, 46)
    my = cy + 56
    mw = 60.0
    mdy = mouth_mar * mw / 2.0
    out_flag = "1" if mask_outside else "0"
    for i in range(12):
        angle_x = -mw / 2 + (i % 6) * (mw / 5) if i < 6 else mw / 2 - (i - 6) * (mw / 5)
        angle_y = -mdy if i < 6 else mdy
        add("moingoai", 30 + i, cx + angle_x + jump_lip_dx, my + angle_y, out=out_flag)
    inner_pts = [
        (cx - mw / 2, my),           # 42 left corner
        (cx - mw / 4, my - mdy),     # 43
        (cx,          my - mdy),     # 44 top center
        (cx + mw / 4, my - mdy),     # 45
        (cx + mw / 2, my),           # 46 right corner
        (cx + mw / 4, my + mdy),     # 47
        (cx,          my + mdy),     # 48 bottom center
        (cx - mw / 4, my + mdy),     # 49
    ]
    for off, (px, py) in enumerate(inner_pts):
        add("moitrong", 42 + off, px, py, out=out_flag)

    return rows


def _make_pose(img_id, person_id, hip_cx, hip_cy, *,
               crossed_wrists=False, shoulders_occluded=False,
               legs_occluded=False, only_head_visible=False, scope=""):
    """Build a valid 17-point Bài 4 pose (L = odd = left of image, R = even = right)."""
    coords = {
        1:  (hip_cx,      hip_cy - 180),
        2:  (hip_cx + 12, hip_cy - 190),
        3:  (hip_cx - 12, hip_cy - 190),
        4:  (hip_cx + 26, hip_cy - 182),
        5:  (hip_cx - 26, hip_cy - 182),
        6:  (hip_cx + 60, hip_cy - 120),  # vai_R (phải ảnh)
        7:  (hip_cx - 60, hip_cy - 120),  # vai_L (trái ảnh)
        8:  (hip_cx + 72, hip_cy - 60),
        9:  (hip_cx - 72, hip_cy - 60),
        10: (hip_cx - 25 if crossed_wrists else hip_cx + 45, hip_cy - 15),  # co_tay_R
        11: (hip_cx + 25 if crossed_wrists else hip_cx - 45, hip_cy - 15),  # co_tay_L
        12: (hip_cx + 42, hip_cy),        # hang_R (phải ảnh)
        13: (hip_cx - 42, hip_cy),        # hang_L (trái ảnh)
        14: (hip_cx + 40, hip_cy + 70),
        15: (hip_cx - 40, hip_cy + 70),
        16: (hip_cx + 40, hip_cy + 130),
        17: (hip_cx - 40, hip_cy + 130),
    }
    out = {}
    for pt, (x, y) in coords.items():
        occ = "0"
        outside = "0"
        if pt in (16, 17):
            outside = "1"
        elif only_head_visible and pt > 5:
            occ = "1"
        elif shoulders_occluded and pt in (6, 7, 12, 13):
            occ = "1"
        elif legs_occluded and pt in (14, 15):
            occ = "1"
        out[pt] = {
            "image_id": str(img_id),
            "person_ann_id": str(person_id),
            "point": str(pt),
            "x": "" if outside == "1" else f"{x:.1f}",
            "y": "" if outside == "1" else f"{y:.1f}",
            "occluded": occ,
            "outside": outside,
            "scope": scope,
        }
    return out


VUNG_GHE_TRAN = {
    "S1": [770, 430, 1190, 800],
    "S2": [90, 430, 510, 800],
    "S3": [830, 120, 1100, 400],
    "S4": [530, 120, 750, 400],
    "S5": [180, 120, 450, 400],
}


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


class MandatoryControlCasesTest(unittest.TestCase):
    """Ca hợp lệ đối chứng bắt buộc (tránh cờ nhầm các ngoại lệ đúng theo guideline Day 21–23)."""

    def test_oms_adult_holding_child_same_seat_is_valid(self):
        """Ngoại lệ Day 22: 1 người lớn bế 1 trẻ cùng ghế S3 là hợp lệ (be_tre_hop_le)."""
        lot = {
            "ten_lop": {1: "person"},
            "anh": {
                7: [
                    {"id": 38, "category_id": 1, "attributes": {"seat": "S3", "age": "adult", "belt": "fastened", "can_review": False}},
                    {"id": 41, "category_id": 1, "attributes": {"seat": "S3", "age": "child", "belt": "not_fastened", "can_review": True}},
                ]
            },
        }
        self.assertEqual(_run_checker(qc.oms_bai1_co_ban, lot), [])

    def test_oms_child_seat_with_child_and_can_review_is_valid(self):
        """Ngoại lệ Day 22: child_seat + person(child, can_review=True) cùng ghế S4 là hợp lệ."""
        lot = {
            "ten_lop": {1: "person", 2: "child_seat"},
            "anh": {
                14: [
                    {"id": 101, "category_id": 2, "attributes": {"seat": "S4"}},
                    {"id": 102, "category_id": 1, "attributes": {"seat": "S4", "age": "child", "belt": "unknown", "can_review": True}},
                ]
            },
        }
        self.assertEqual(_run_checker(qc.oms_bai1_co_ban, lot), [])

    def test_dms_minimum_valid_event_durations_are_not_flagged(self):
        """Ngưỡng sự kiện Day 21: eyes_closed >= 16 frame, yawn/phone >= 30 frame là hợp lệ."""
        lot = {
            "events": {
                "cab_ok": [
                    {"row": "2", "clip": "cab_ok", "event": "eyes_closed", "start": "10", "end": "25"},
                    {"row": "3", "clip": "cab_ok", "event": "yawn", "start": "50", "end": "79"},
                    {"row": "4", "clip": "cab_ok", "event": "phone", "start": "100", "end": "129"},
                ]
            }
        }
        self.assertEqual(_run_checker(qc.dms_bang_su_kien, lot), [])

    def test_todo1_synth_without_consent_is_valid_control(self):
        """Bẫy synthetic (Ô 2): dòng source='synth' không có người thật nên consent_id rỗng là hợp lệ."""
        if _is_unimplemented("todo1_hoso_phieu", "qc_hoso"):
            self.skipTest("Chờ cài đặt và merge src/qc_hoso.py (TODO-1)")
        lot = {
            "manifest": [
                {"file": "syn_0001.png", "person_id": "", "scenario": "OMS-05",
                 "camera": "tran", "light": "nang_gat", "source": "synth", "consent_id": "", "ghi_chu": ""},
            ],
            "phieu": {},
        }
        self.assertEqual(_run_checker(qc.todo1_hoso_phieu, lot), [])

    def test_todo4_glasses_low_ear_does_not_false_flag(self):
        """Bẫy đeo kính (TODO-4): EAR lúc mở ~0,21 ổn định toàn clip (ngưỡng theo clip không được cờ nhầm)."""
        if _is_unimplemented("todo4_dms_ear", "qc_dms_ev_ear"):
            self.skipTest("Chờ cài đặt và merge src/qc_dms_ev_ear.py (TODO-4)")
        frames = [
            {"clip": "cab_kinh", "frame": str(i), "face_x1": "515", "face_y1": "260",
             "face_x2": "765", "face_y2": "500", "eye": "open", "mouth": "closed",
             "head": "front", "gaze": "road", "can_review": "0"}
            for i in range(30)
        ]
        diem = {("cab_kinh", i): _make_face_points("cab_kinh", i, eye_open=0.21) for i in range(30)}
        lot = {"frames": {"cab_kinh": frames}, "diem": diem}
        self.assertEqual(_run_checker(qc.todo4_dms_ear, lot), [])

    def test_todo6_split_mask_around_hand_is_valid_control(self):
        """Bẫy tay đặt trên dây (TODO-6): mặt nạ đã tách 2 polygon né cổ tay (như oms_0022) không bị cờ."""
        if _is_unimplemented("todo6_bai2_mat_na", "qc_oms"):
            self.skipTest("Chờ cài đặt và merge src/qc_oms.py (TODO-6)")
        lot = {
            "coco": {"images": [{"id": 22, "width": 1280, "height": 800}]},
            "ten_lop": {1: "person", 4: "seatbelt"},
            "anh": {
                22: [
                    {"id": 154, "category_id": 1, "bbox": [180, 400, 250, 380],
                     "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                    # Hai polygon tách rời phía trên và phía dưới cổ tay (345, 585)
                    {"id": 155, "category_id": 4, "bbox": [240, 500, 120, 200],
                     "segmentation": [
                         [240, 500, 260, 500, 320, 560, 300, 560],
                         [330, 610, 350, 610, 370, 690, 350, 690],
                     ],
                     "attributes": {"part": "diagonal", "seat": "S2"}},
                ]
            },
            "pose": {154: _make_pose(22, 154, 300, 600)},
        }
        self.assertEqual(_run_checker(qc.todo6_bai2_mat_na, lot), [])

    def test_todo7_crossed_wrists_and_uncertain_scope_are_valid_controls(self):
        """Bẫy Bài 4 (TODO-7): khoanh tay bắt chéo cổ tay (oms_0024) và UNCERTAIN_SCOPE hợp lệ (oms_0029)."""
        if _is_unimplemented("todo7_bai4_pose", "qc_oms"):
            self.skipTest("Chờ cài đặt và merge src/qc_oms.py (TODO-7)")
        lot = {
            "ten_lop": {1: "person"},
            "anh": {
                24: [{"id": 166, "category_id": 1, "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}}],
                29: [{"id": 198, "category_id": 1, "attributes": {"seat": "S5", "age": "adult", "belt": "unknown"}}],
            },
            "pose": {
                166: _make_pose(24, 166, 300, 620, crossed_wrists=True),
                198: _make_pose(29, 198, 315, 315, only_head_visible=True, scope="UNCERTAIN_SCOPE"),
            },
        }
        self.assertEqual(_run_checker(qc.todo7_bai4_pose, lot), [])


class BonusGroup1IdentityControlTest(unittest.TestCase):
    """Nhóm điểm cộng 1 — Danh tính nâng cao: lỗi thật + mẫu hợp lệ đối chứng + giới hạn.

    Giới hạn đã biết: regex họ tên tiếng Việt chữ thường có thể lọt tên nước ngoài hoặc tên không
    có dấu phân cách; script chỉ đọc metadata dạng văn bản trong manifest.csv, không quét EXIF/GPS
    nhúng trực tiếp trong luồng nhị phân của tệp .mp4/.jpg.
    """

    def test_advanced_identity_detects_errors_and_skips_gps_trap(self):
        if _is_unimplemented("tuychon_danh_tinh_nang_cao", "qc_hoso"):
            self.skipTest("Chờ cài đặt và merge src/qc_hoso.py (Danh tính nâng cao)")
        lot = {
            "manifest": [
                # 3 lỗi thật nâng cao
                {"file": "tran.thi.binh_dms03.mp4", "person_id": "P031", "ghi_chu": ""},
                {"file": "cab_2078.mp4", "person_id": "P033", "ghi_chu": "bãi thử 21.0131, 105.7768"},
                {"file": "cab_2276.mp4", "person_id": "P025", "ghi_chu": "xe 30A-512.34, cửa trái"},
                # 2 mẫu hợp lệ đối chứng (KHÔNG được gắn cờ)
                {"file": "cab_2019.mp4", "person_id": "P036", "ghi_chu": "GPS tắt khi thu"},
                {"file": "cab_2020.mp4", "person_id": "P037", "ghi_chu": "tốc độ 42.5 km/h, mã lô CAB-B01"},
            ]
        }
        flags = _run_checker(qc.tuychon_danh_tinh_nang_cao, lot)
        flagged_files = {f["doi_tuong"] for f in flags}
        flagged_rules = {f["quy_tac"] for f in flags}
        self.assertTrue({"danh_tinh_ten_nang_cao", "danh_tinh_gps_nang_cao", "danh_tinh_bien_so"} <= flagged_rules)
        self.assertNotIn("cab_2019.mp4", flagged_files)
        self.assertNotIn("cab_2020.mp4", flagged_files)


class BonusGroup2MarScenarioControlTest(unittest.TestCase):
    """Nhóm điểm cộng 2 — MAR & kịch bản: lỗi thật + mẫu hợp lệ đối chứng + giới hạn.

    Giới hạn đã biết: MAR chỉ đo tỷ lệ mở miệng 2D nên có thể báo nhầm khi tài xế hát hoặc cười lớn
    kéo dài; quy tắc lech_kich_ban chỉ so tổng số sự kiện cấp clip nên không chỉ rõ đoạn frame lệch
    và vẫn cần đối chiếu lại khi hành vi thực tế phát sinh ngoài kịch bản (vd ngáp tự nhiên ở DMS-08).
    """

    def test_mar_and_scenario_detect_errors_and_skip_talking_control(self):
        if _is_unimplemented("tuychon_dms_mar_kich_ban", "qc_dms_ev_ear"):
            self.skipTest("Chờ cài đặt và merge src/qc_dms_ev_ear.py (MAR & kịch bản)")
        # Clip 1 (lỗi thật): ngáp 15 frame MAR=0.95 nhưng mouth=talk, đồng thời lệch kịch bản DMS-03
        frs_err = [
            {"clip": "cab_err", "frame": str(i), "face_x1": "515", "face_y1": "260",
             "face_x2": "765", "face_y2": "500", "eye": "open",
             "mouth": "talk" if 10 <= i <= 24 else "closed",
             "head": "front", "gaze": "road", "can_review": "0"}
            for i in range(40)
        ]
        # Clip 2 (mẫu đối chứng hợp lệ): nói chuyện 25 frame MAR=0.26 (noi_khong_phai_ngap) & khớp kịch bản DMS-05
        frs_ok = [
            {"clip": "cab_talk", "frame": str(i), "face_x1": "515", "face_y1": "260",
             "face_x2": "765", "face_y2": "500", "eye": "open",
             "mouth": "talk" if 5 <= i <= 29 else "closed",
             "head": "front", "gaze": "road", "can_review": "0"}
            for i in range(40)
        ]
        diem = {}
        for i in range(40):
            diem[("cab_err", i)] = _make_face_points("cab_err", i, mouth_mar=0.95 if 10 <= i <= 24 else 0.08)
            diem[("cab_talk", i)] = _make_face_points("cab_talk", i, mouth_mar=0.26 if 5 <= i <= 29 else 0.08)
        lot = {
            "manifest": [
                {"file": "cab_err.mp4", "scenario": "DMS-03"},
                {"file": "cab_talk.mp4", "scenario": "DMS-05"},
            ],
            "kich_ban": {
                "DMS-03": {"scenario": "DMS-03", "su_kien_ky_vong": "eyes_closed=2"},
                "DMS-05": {"scenario": "DMS-05", "su_kien_ky_vong": "-"},
            },
            "frames": {"cab_err": frs_err, "cab_talk": frs_ok},
            "events": {"cab_err": [{"row": "2", "clip": "cab_err", "event": "eyes_closed", "start": "0", "end": "20"}],
                       "cab_talk": []},
            "diem": diem,
        }
        flags = _run_checker(qc.tuychon_dms_mar_kich_ban, lot)
        err_rules = {f["quy_tac"] for f in flags if f["doi_tuong"] == "cab_err"}
        ok_flags = [f for f in flags if f["doi_tuong"] == "cab_talk"]
        self.assertTrue({"mar_vs_nhan", "lech_kich_ban"} <= err_rules)
        self.assertEqual(ok_flags, [])


class BonusGroup3OmsAdvancedControlTest(unittest.TestCase):
    """Nhóm điểm cộng 3 — OMS nâng cao: lỗi thật + mẫu hợp lệ đối chứng + giới hạn.

    Giới hạn đã biết: ghe_tre_khong_tre không nhìn được ảnh nên cờ cả ghế trẻ em trống hợp lệ
    (oms_0010/18/37/39) lẫn ca bỏ sót nhãn trẻ (oms_0036) — bắt buộc đặt mức thấp và mở ảnh xác nhận;
    seat_theo_hong phụ thuộc vào độ chính xác của pose hông (12–13) và sơ đồ so_do_ghe.json từng camera.
    """

    def test_oms_advanced_detects_errors_and_skips_valid_controls(self):
        if _is_unimplemented("tuychon_oms_nang_cao", "qc_oms"):
            self.skipTest("Chờ cài đặt và merge src/qc_oms.py (OMS nâng cao)")
        lot = {
            "ten_lop": {1: "person", 2: "child_seat"},
            "vung_ghe": VUNG_GHE_TRAN,
            "anh": {
                # Ảnh 1 (lỗi thật): hông ở S3 nhưng gán seat=S4 + che ngực nhưng belt=fastened
                1: [
                    {"id": 10, "category_id": 1, "bbox": [700, 130, 320, 230],
                     "attributes": {"seat": "S4", "age": "adult", "belt": "fastened"}},
                    {"id": 11, "category_id": 1, "bbox": [210, 140, 180, 210],
                     "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
                ],
                # Ảnh 2 (lỗi thật): trẻ nằm trong child_seat S4 nhưng gán seat=S5 + ghế S3 không có trẻ
                2: [
                    {"id": 20, "category_id": 2, "bbox": [590, 170, 100, 150], "attributes": {"seat": "S4"}},
                    {"id": 21, "category_id": 1, "bbox": [600, 190, 80, 120],
                     "attributes": {"seat": "S5", "age": "child", "belt": "unknown", "can_review": True}},
                    {"id": 22, "category_id": 2, "bbox": [910, 170, 100, 150], "attributes": {"seat": "S3"}},
                ],
                # Ảnh 3 (mẫu đối chứng hợp lệ): tài xế S1 bên phải ảnh, S3 che chân thấy dây, S4 child_seat + child khớp ghế
                3: [
                    {"id": 30, "category_id": 1, "bbox": [840, 440, 260, 340],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 31, "category_id": 1, "bbox": [870, 140, 170, 210],
                     "attributes": {"seat": "S3", "age": "adult", "belt": "fastened"}},
                    {"id": 32, "category_id": 2, "bbox": [590, 170, 100, 150], "attributes": {"seat": "S4"}},
                    {"id": 33, "category_id": 1, "bbox": [600, 190, 80, 120],
                     "attributes": {"seat": "S4", "age": "child", "belt": "unknown", "can_review": True}},
                ],
            },
            "pose": {
                10: _make_pose(1, 10, 960, 320),                         # hông trong S3 [830..1100, 120..400]
                11: _make_pose(1, 11, 315, 320, shoulders_occluded=True),  # che ngực (vai 6,7 occluded)
                21: _make_pose(2, 21, 640, 300),                         # hông trong S4
                30: _make_pose(3, 30, 975, 620),                         # tài xế S1 (bên phải ảnh)
                31: _make_pose(3, 31, 960, 320, legs_occluded=True),     # che chân nhưng vai 6,7 Visible
                33: _make_pose(3, 33, 640, 300),                         # trẻ đúng S4
            },
        }
        flags = _run_checker(qc.tuychon_oms_nang_cao, lot)
        rules_img12 = {f["quy_tac"] for f in flags if f["doi_tuong"] in ("1", "2")}
        flags_img3 = [f for f in flags if f["doi_tuong"] == "3"]
        self.assertTrue({"seat_theo_hong", "belt_khong_can_cu", "ghe_tre_lech", "ghe_tre_khong_tre"} <= rules_img12)
        self.assertEqual(flags_img3, [])


class BonusGroup4Bai3PositionControlTest(unittest.TestCase):
    """Nhóm điểm cộng 4 — Vị trí Bài 3: lỗi thật + mẫu hợp lệ đối chứng + giới hạn.

    Giới hạn đã biết: quy tắc thu_tu_doc (y_mat < y_mui < y_mieng) sẽ cờ nhầm tư thế ngẩng đầu nhìn
    trần với camera táp-lô (kịch bản DMS-06, cab_1006 frame 122–188) nên chỉ đặt mức thấp; quy tắc
    nhay_diem dựa trên chênh lệch giữa hai frame liên tiếp dễ phát sinh cờ thứ phát tại biên lỗi đảo L/R.
    """

    def test_bai3_position_detects_errors_and_respects_mask_and_normal_motion(self):
        if _is_unimplemented("tuychon_bai3_vi_tri", "qc_dms_bai3"):
            self.skipTest("Chờ cài đặt và merge src/qc_dms_bai3.py (Vị trí Bài 3)")
        # Clip lỗi: frame 1 có điểm 11 ngoài hộp mặt, frame 3 có moingoai nhảy >10% bề rộng mặt
        frs_err = [
            {"clip": "cab_b3_err", "frame": str(i), "face_x1": "515", "face_y1": "260",
             "face_x2": "765", "face_y2": "500", "eye": "open", "mouth": "closed",
             "head": "front", "gaze": "road", "can_review": "0"}
            for i in range(5)
        ]
        # Clip đối chứng hợp lệ: đeo khẩu trang (môi outside=1) và dịch chuyển đầu mượt < 2% bề rộng mặt
        frs_ok = [
            {"clip": "cab_b3_ok", "frame": str(i), "face_x1": "515", "face_y1": "260",
             "face_x2": "765", "face_y2": "500", "eye": "open", "mouth": "occluded",
             "head": "front", "gaze": "road", "can_review": "0"}
            for i in range(5)
        ]
        diem = {
            ("cab_b3_err", 0): _make_face_points("cab_b3_err", 0),
            ("cab_b3_err", 1): _make_face_points("cab_b3_err", 1, oob_point11=True),
            ("cab_b3_err", 2): _make_face_points("cab_b3_err", 2),
            ("cab_b3_err", 3): _make_face_points("cab_b3_err", 3, jump_lip_dx=45.0),
            ("cab_b3_err", 4): _make_face_points("cab_b3_err", 4),
        }
        for i in range(5):
            diem[("cab_b3_ok", i)] = _make_face_points("cab_b3_ok", i, cx=640.0 + i * 2.0, mask_outside=True)
        lot = {"frames": {"cab_b3_err": frs_err, "cab_b3_ok": frs_ok}, "diem": diem}
        flags = _run_checker(qc.tuychon_bai3_vi_tri, lot)
        err_rules = {f["quy_tac"] for f in flags if f["doi_tuong"] == "cab_b3_err"}
        ok_flags = [f for f in flags if f["doi_tuong"] == "cab_b3_ok"]
        self.assertTrue({"diem_ngoai_hop", "nhay_diem"} <= err_rules)
        self.assertEqual(ok_flags, [])

    def test_head_up_vertical_order_is_recognized_as_valid_trap_by_grader(self):
        """Đối chứng giới hạn: thu_tu_doc khi ngẩng đầu (DMS-06) được grader xếp là ca hợp lệ điểm cộng."""
        truth = [{
            "ma": "CTRL-UP", "phan": "dms", "doi_tuong": "cab_1006", "vi_tri": "122-188",
            "loai": "mat_thap_hon_mui_hop_le", "la_loi": "0", "mo_ta": "ngẩng đầu camera táp-lô hợp lệ",
        }]
        flag = {"phan": "dms", "doi_tuong": "cab_1006", "vi_tri": "122-188", "quy_tac": "thu_tu_doc"}
        _, _, _, _, _, nham, nham_bay, _, _ = grade.cham([flag], truth)
        self.assertEqual(nham[grade.BAT_BUOC], 0)
        self.assertEqual(nham_bay["CTRL-UP"], 1)


if __name__ == "__main__":
    unittest.main()
