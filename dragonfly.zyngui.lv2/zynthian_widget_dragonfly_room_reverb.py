#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Dragonfly Room Reverb Touch Widget for Zynthian (ZynthianTouchWidget)."""

import importlib.util as _ilu
from pathlib import Path as _Path
import sys as _sys

_base_path = _Path(__file__).with_name("dragonfly_touch_base.py")
_base_stamp = (_base_path.stat().st_mtime_ns, _base_path.stat().st_size)
_base_mod = _sys.modules.get("_dragonfly_touch_base")
if getattr(_base_mod, "_source_stamp", None) != _base_stamp:
    _spec = _ilu.spec_from_file_location("_dragonfly_touch_base", _base_path)
    _base_mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_base_mod)
    _base_mod._source_stamp = _base_stamp
    _sys.modules["_dragonfly_touch_base"] = _base_mod

MULTI_INSTANCE = True


class zynthian_widget_dragonfly_room_reverb(_base_mod.DragonflyTouchWidget):
    MULTI_INSTANCE = True
    PLUGIN_TITLE = 'Dragonfly Room Reverb'
    VIZ_MODE = 'room'
    SECTION_SPECS = [('Space', [('Room', ['size', 'decay', 'predelay', 'diffuse']), ('Stereo', ['width', 'early_send', 'early_level', 'late_level'])]), ('Mix', [('Levels', ['dry_level', 'early_level', 'late_level', 'early_send'])]), ('Tone', [('Damp', ['early_damp', 'late_damp', 'in_low_cut', 'in_high_cut']), ('Low Boost', ['low_boost', 'boost_freq', 'early_damp', 'late_damp'])]), ('Mod', [('Modulation', ['spin', 'wander', 'diffuse', 'width'])])]
