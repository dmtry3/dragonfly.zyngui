#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Dragonfly Plate Reverb Touch Widget for Zynthian (ZynthianTouchWidget)."""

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


class zynthian_widget_dragonfly_plate_reverb(_base_mod.DragonflyTouchWidget):
    MULTI_INSTANCE = True
    PLUGIN_TITLE = 'Dragonfly Plate Reverb'
    VIZ_MODE = 'plate'
    SECTION_SPECS = [('Space', [('Plate', ['algorithm', 'decay', 'predelay', 'width'])]), ('Tone', [('Mix & EQ', ['dry_level', 'early_level', 'low_cut', 'high_cut']), ('Damp', ['early_damp', 'low_cut', 'high_cut', 'decay'])])]
