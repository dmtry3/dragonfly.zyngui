#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Shared ZynthianTouchWidget base for the full Dragonfly Reverb LV2 bundle."""

import math
import re

from zyngui.zynthian_widget_touch import (
    TouchSection,
    TouchSubpage,
    ZynthianTouchWidget,
    format_zctrl_value,
    mix_hex,
    reset_zctrl,
    set_zctrl_norm,
    zctrl_norm,
    zctrl_set_enum_index,
)

MULTI_INSTANCE = True

LOG_KEYS = {
    "low_cut", "high_cut", "low_xo", "high_xo",
    "in_low_cut", "in_high_cut", "early_damp", "late_damp", "boost_freq",
}

SEC_ACCENTS = {
    "Space": "#4dabf7",
    "Mix": "#51cf66",
    "EQ": "#ff922b",
    "Tone": "#ff922b",
    "Mod": "#cc5de8",
    "More": "#8b98a8",
}


def _norm_key(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")


def _fmt_hz(hz):
    return f"{hz / 1000.0:.1f}k" if hz >= 1000.0 else f"{hz:.0f}"


class DragonflyTouchWidget(ZynthianTouchWidget):
    """Base touch widget for Dragonfly Reverb plugins (Early, Hall, Plate, Room)."""

    MULTI_INSTANCE = True
    SHOW_ENCODER_BADGES = False
    short_bold_cuias = ("arrow_up", "arrow_down")
    PLUGIN_TITLE = "Dragonfly Reverb"
    # Subclasses define SECTION_SPECS: list of (section_title, [(sub_title, [sym1, sym2, sym3, sym4]), ...])
    SECTION_SPECS = []
    VIZ_MODE = "ir"  # "ir", "early", "plate", "room"

    def __init__(self, parent):
        super().__init__(parent)
        self._ctrl_by_norm = {}
        self._apply_dragonfly_palette()

    def font(self, size, bold=False):
        return self.fit_font("", 0, size, bold=bold)

    def _apply_dragonfly_palette(self):
        self.pal["bg"] = "#12161d"
        self.pal["panel"] = "#1b222d"
        self.pal["panel_alt"] = "#232c3a"
        self.pal["accent"] = "#4dabf7"
        self.pal["border"] = "#2f3b4d"
        self.pal["grid"] = "#232e3f"
        self.pal["text"] = "#eef3fa"
        self.pal["dim"] = "#8f9eb3"
        try:
            self.widget_canvas.configure(bg=self.pal["bg"])
        except Exception:
            pass

    def _index_controls(self, processor):
        self._ctrl_by_norm = {}
        cdict = getattr(processor, "controllers_dict", None) or {}
        for k, z in cdict.items():
            if z is None:
                continue
            sym = getattr(z, "symbol", None) or k
            for cand in (_norm_key(sym), _norm_key(k)):
                if cand:
                    self._ctrl_by_norm.setdefault(cand, z)

    def _ctrl(self, key):
        return self._ctrl_by_norm.get(_norm_key(key))

    def _norm(self, key, default=0.0):
        z = self._ctrl(key)
        return zctrl_norm(z) if z is not None else default

    def _val(self, key, default=0.0):
        z = self._ctrl(key)
        if z is None:
            return default
        try:
            return float(z.get_value())
        except Exception:
            return default

    def build_sections(self):
        self._index_controls(self.processor)
        sections = []
        for sec_title, sub_specs in self.SECTION_SPECS:
            subpages = []
            for sub_title, keys in sub_specs:
                ctrls = []
                for k in keys:
                    z = self._ctrl(k)
                    if z is not None:
                        ctrls.append(z)
                if ctrls:
                    subpages.append(TouchSubpage(sub_title, ctrls[:4]))
            if subpages:
                sections.append(
                    TouchSection(
                        sec_title,
                        SEC_ACCENTS.get(sec_title, self.pal["accent"]),
                        subpages,
                    )
                )
        return sections

    def state_snapshot(self):
        vals = tuple(
            (k, round(zctrl_norm(z), 4))
            for k, z in sorted(self._ctrl_by_norm.items())
        )
        return (
            self.active_section_idx,
            self.active_subpage_idx,
            self.width,
            self.height,
            vals,
        )

    def draw_custom_body(self, rx0, ry0, rx1, ry1):
        c = self.widget_canvas
        if not self._sections or self.active_section_idx >= len(self._sections):
            return
        section = self._sections[self.active_section_idx]
        if not section.subpages or self.active_subpage_idx >= len(section.subpages):
            return
        subpage = section.subpages[self.active_subpage_idx]
        w = rx1 - rx0
        h = ry1 - ry0
        if w < 80 or h < 60:
            return
        accent = section.accent or self.pal["accent"]
        pad = max(4, int(min(w, h) * 0.025))
        viz_h = max(48, int(h * 0.42))
        vx0, vy0, vx1, vy1 = rx0 + pad, ry0 + pad, rx1 - pad, ry0 + pad + viz_h

        # Top visualization card
        self.draw_rounded_rect(vx0, vy0, vx1, vy1, radius=8, fill="#0e141c", outline=self.pal["border"])
        sec_name = section.title
        if sec_name in ("EQ", "Tone"):
            self._draw_eq_viz(c, vx0 + 8, vy0 + 8, vx1 - 8, vy1 - 8, accent)
        elif sec_name == "Mod":
            self._draw_mod_viz(c, vx0 + 8, vy0 + 8, vx1 - 8, vy1 - 8, accent)
        elif sec_name == "Mix":
            self._draw_mix_viz(c, vx0 + 8, vy0 + 8, vx1 - 8, vy1 - 8, accent)
        else:
            self._draw_ir_viz(c, vx0 + 8, vy0 + 8, vx1 - 8, vy1 - 8, accent)

        # Bottom 4-control Active-Quad strip using ZynthianTouchWidget's native draw_control_grid
        cy0 = vy1 + pad
        cy1 = ry1 - pad
        if cy1 - cy0 >= 32 and subpage.controls:
            self.draw_control_grid(rx0 + pad, cy0, rx1 - pad, cy1, zctrls=subpage.controls, accent=accent)

    def _draw_ir_viz(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        if w < 40 or h < 24:
            return
        # Grid lines
        for f in (0.25, 0.5, 0.75):
            yy = y0 + h * f
            c.create_line(x0, yy, x1, yy, fill=self.pal["grid"], width=1)

        predelay = self._norm("predelay", self._norm("delay", 0.08))
        size = self._norm("size", 0.45)
        decay = self._norm("decay", 0.5)
        diffuse = self._norm("diffuse", 0.65)
        early = self._norm("early_level", 0.5)
        late = self._norm("late_level", 0.65 if self.VIZ_MODE != "early" else 0.0)

        # Predelay gap + Early taps
        px_pre = x0 + w * (0.04 + predelay * 0.22)
        c.create_line(x0, y1 - 2, x0, y0 + h * 0.15, fill="#eef3fa", width=2)
        n_taps = 7 if self.VIZ_MODE == "early" else 5
        for i in range(n_taps):
            frac = (i + 1) / (n_taps + 1)
            tx = px_pre + w * (0.04 + frac * (0.22 + size * 0.35))
            if tx > x1 - 4:
                break
            amp = max(0.12, (1.0 - frac * 0.65) * (0.35 + early * 0.65))
            ty = y1 - 2 - amp * (h - 8)
            c.create_line(tx, y1 - 2, tx, ty, fill="#51cf66", width=2)

        # Diffuse late tail envelope (Hall, Plate, Room)
        if self.VIZ_MODE != "early":
            pts = [px_pre, y1 - 2]
            steps = 36
            tau = 0.16 + decay * 0.72
            for i in range(steps + 1):
                t = i / steps
                xx = px_pre + t * (x1 - px_pre)
                attack = min(1.0, t / max(0.04, 0.18 * (1.0 - diffuse * 0.5)))
                env = attack * math.exp(-t / max(0.08, tau)) * (0.25 + late * 0.75)
                yy = y1 - 2 - env * (h - 10)
                pts.extend([xx, yy])
            pts.extend([x1, y1 - 2])
            c.create_polygon(*pts, fill=mix_hex("#0e141c", accent, 0.32), outline="")
            c.create_line(*pts[2:-2], fill=accent, width=2, smooth=True)

        # Badge label
        prog = self._ctrl("program") or self._ctrl("algorithm")
        label = f"{self.PLUGIN_TITLE}"
        if prog is not None:
            label += f" · {format_zctrl_value(prog)}"
        c.create_text(x0 + 4, y0 + 2, text=label, anchor="nw", fill=self.pal["dim"], font=self.font(10, bold=True))

    def _draw_mix_viz(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        if w < 40 or h < 24:
            return
        bars = [
            ("DRY", self._norm("dry_level", 0.8), "#e9ecef"),
            ("EARLY", self._norm("early_level", 0.3), "#51cf66"),
        ]
        if self._ctrl("late_level") is not None:
            bars.append(("LATE", self._norm("late_level", 0.5), "#4dabf7"))
        if self._ctrl("early_send") is not None:
            bars.append(("SEND", self._norm("early_send", 0.2), "#ff922b"))

        bw_area = w * 0.58
        gap = 8
        bw = max(14, (bw_area - gap * (len(bars) + 1)) / max(1, len(bars)))
        for idx, (lbl, val, col) in enumerate(bars):
            bx0 = x0 + gap + idx * (bw + gap)
            bx1 = bx0 + bw
            c.create_rectangle(bx0, y0 + 14, bx1, y1 - 14, fill="#1a2230", outline=self.pal["border"])
            bh = max(2, int((y1 - y0 - 28) * val))
            c.create_rectangle(bx0 + 2, y1 - 14 - bh, bx1 - 2, y1 - 14, fill=col, outline="")
            c.create_text((bx0 + bx1) * 0.5, y1 - 6, text=lbl, fill=self.pal["dim"], font=self.font(9, bold=True))

        # Stereo Width arc on right
        width_n = self._norm("width", 0.7)
        cx = x0 + bw_area + (w - bw_area) * 0.5
        cy = y1 - 14
        rad = max(14, min((w - bw_area) * 0.42, h * 0.72))
        span = 20 + width_n * 140
        c.create_arc(cx - rad, cy - rad, cx + rad, cy + rad, start=90 - span * 0.5, extent=span,
                     style="pieslice", fill=mix_hex("#0e141c", accent, 0.35), outline=accent, width=2)
        c.create_text(cx, y0 + 8, text=f"WIDTH {int(round(width_n * 100))}%", fill=self.pal["text"], font=self.font(10, bold=True))

    def _draw_eq_viz(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        if w < 40 or h < 24:
            return
        mid_y = y0 + h * 0.5
        c.create_line(x0, mid_y, x1, mid_y, fill=self.pal["grid"], width=1)
        lc = self._norm("low_cut", self._norm("in_low_cut", 0.05))
        hc = self._norm("high_cut", self._norm("in_high_cut", 0.85))
        damp = self._norm("early_damp", self._norm("late_damp", 0.7))
        boost = self._norm("low_boost", 0.0)

        pts = []
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            xx = x0 + t * w
            # Simple smooth bandpass + low boost visual response
            hp = 1.0 / (1.0 + math.exp(-(t - lc * 0.42) * 18.0))
            lp = 1.0 / (1.0 + math.exp((t - (0.45 + hc * 0.52)) * 14.0))
            dm = 1.0 - (1.0 - damp) * max(0.0, (t - 0.5) * 0.8)
            lb = boost * 0.32 * math.exp(-((t - 0.18) / 0.14) ** 2)
            gain = max(0.04, min(1.0, hp * lp * dm * 0.72 + lb))
            yy = y1 - 6 - gain * (h - 14)
            pts.extend([xx, yy])
        c.create_line(*pts, fill=accent, width=2, smooth=True)
        c.create_text(x0 + 4, y0 + 2, text="Spectral Response (Low/High Cut & Damping)",
                      anchor="nw", fill=self.pal["dim"], font=self.font(10, bold=True))

    def _draw_mod_viz(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        if w < 40 or h < 24:
            return
        mid_y = y0 + h * 0.5
        c.create_line(x0, mid_y, x1, mid_y, fill=self.pal["grid"], width=1)
        spin = self._norm("spin", 0.3)
        depth = self._norm("modulation", self._norm("wander", 0.35))
        cycles = 1.5 + spin * 5.0
        amp = (h * 0.38) * (0.15 + depth * 0.85)
        pts = []
        for i in range(49):
            t = i / 48.0
            xx = x0 + t * w
            yy = mid_y - math.sin(t * cycles * 2.0 * math.pi) * amp
            pts.extend([xx, yy])
        c.create_line(*pts, fill=accent, width=2, smooth=True)
        c.create_text(x0 + 4, y0 + 2, text="Tail Modulation (Spin × Wander / Depth)",
                      anchor="nw", fill=self.pal["dim"], font=self.font(10, bold=True))

    def _draw_quad_controls(self, c, x0, y0, x1, y1, ctrls, accent):
        if not ctrls:
            return
        n = min(4, len(ctrls))
        gap = 6
        cw = (x1 - x0 - gap * (n - 1)) / max(1, n)
        for i in range(n):
            z = ctrls[i]
            cx0 = x0 + i * (cw + gap)
            cx1 = cx0 + cw
            self.draw_card(c, cx0, y0, cx1, y1, fill=self.pal["panel"], border=self.pal["border"])
            name = getattr(z, "short_name", None) or getattr(z, "name", None) or getattr(z, "symbol", "")
            val_txt = format_zctrl_value(z)
            # Enum / picker controls
            labels = getattr(z, "labels", None)
            if labels and len(labels) > 2:
                c.create_text((cx0 + cx1) * 0.5, y0 + 14, text=name[:14], fill=self.pal["dim"], font=self.font(10, bold=True))
                bx0, by0, bx1, by1 = cx0 + 8, y0 + 28, cx1 - 8, y1 - 10
                c.create_rectangle(bx0, by0, bx1, by1, fill=self.pal["panel_alt"], outline=accent, width=1)
                c.create_text((bx0 + bx1) * 0.5, (by0 + by1) * 0.5, text=val_txt[:14], fill=self.pal["text"], font=self.font(11, bold=True))
                self.add_hitbox(cx0, y0, cx1, y1, "picker", z)
            else:
                self.draw_hslider(
                    c, cx0 + 8, y0 + 6, cx1 - 8, y1 - 6,
                    zctrl_norm(z),
                    label=name[:14],
                    value_text=val_txt,
                    accent=accent,
                    zctrl=z,
                )
