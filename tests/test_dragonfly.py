"""Headless tests for all 4 Dragonfly Reverb widgets in dragonfly.zyngui.lv2."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "dragonfly.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(
    os.environ.get("TOMITA_UI_DIR")
    or os.environ.get("ZYNTHIAN_UI_DIR")
    or str(ROOT.parent / "zynthian-ui")
)
WIDGET_CHECK_PATH = Path("/home/demetry/.gemini/config/skills/zynthian-lv2-plugin/scripts/widget_check.py")

WIDGETS = [
    ("zynthian_widget_dragonfly_early_reflections", ["dry_level", "early_level", "program", "size", "width", "low_cut", "high_cut"]),
    ("zynthian_widget_dragonfly_hall_reverb", ["dry_level", "early_level", "late_level", "size", "width", "delay", "diffuse", "low_cut", "low_xo", "low_mult", "high_cut", "high_xo", "high_mult", "spin", "wander", "decay", "early_send", "modulation"]),
    ("zynthian_widget_dragonfly_plate_reverb", ["dry_level", "early_level", "algorithm", "width", "predelay", "decay", "low_cut", "high_cut", "early_damp"]),
    ("zynthian_widget_dragonfly_room_reverb", ["dry_level", "early_level", "early_send", "late_level", "size", "width", "predelay", "decay", "diffuse", "spin", "wander", "in_high_cut", "early_damp", "late_damp", "low_boost", "boost_freq", "in_low_cut"]),
]


def _load_touch():
    spec_t = importlib.util.spec_from_file_location(
        "zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py"
    )
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    touch_mod = tmod._install_fake_tk_and_base()
    return tmod, touch_mod


class DragonflyBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.touch_mod = _load_touch()

    def test_all_4_widgets_lifecycle_and_navigation(self):
        for mod_name, syms in WIDGETS:
            with self.subTest(widget=mod_name):
                spec = importlib.util.spec_from_file_location(mod_name, BUNDLE / f"{mod_name}.py")
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                cls = getattr(mod, mod_name)
                self.assertTrue(issubclass(cls, self.touch_mod.ZynthianTouchWidget))

                cdict = {}
                for s in syms:
                    if s in ("program", "algorithm"):
                        cdict[s] = self.tmod.FakeZCtrl(s, value=0, vmin=0, vmax=2, default=0, labels=["A", "B", "C"], ticks=[0, 1, 2])
                    else:
                        cdict[s] = self.tmod.FakeZCtrl(s, value=0.5, vmin=0.0, vmax=1.0, default=0.5)
                raw = {f"Raw {i//4+1}": list(cdict.values())[i:i+4] for i in range(0, len(cdict), 4)}
                proc = self.tmod.FakeProcessor(cdict, raw)
                ctrl = self.tmod.FakeControlView(proc)
                w = cls(ctrl)
                w.width, w.height = 640, 400
                w.set_processor(proc)
                w.show()
                w.redraw()
                before = len(w.widget_canvas.items)
                w.redraw()
                self.assertEqual(len(w.widget_canvas.items), before)
                self.assertFalse(w.cuia_arrow_left())
                self.assertFalse(w.cuia_arrow_right())
                w.hide()
                self.assertTrue(proc.ctrl_screens_dict)

    def test_widget_check_all_4(self):
        if not WIDGET_CHECK_PATH.is_file():
            self.skipTest("widget_check.py not found")
        for mod_name, _ in WIDGETS:
            with self.subTest(widget=mod_name):
                res = subprocess.run(
                    [
                        sys.executable,
                        str(WIDGET_CHECK_PATH),
                        str(BUNDLE / f"{mod_name}.py"),
                        "--fixture",
                        str(ROOT / "tests" / "widget_check_touch_fixture.py"),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)


if __name__ == "__main__":
    unittest.main()
