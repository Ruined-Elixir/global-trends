import json, os
import numpy as np
from manim import *

SPEC = json.load(open(os.environ.get("MAP_SPEC", "maps/sample_xia_shang.json"), encoding="utf-8"))
PAPER, INK = "#e2d0aa", "#2a1c0e"
RT = 0.8

def fmt_year(y):
    y = int(y)
    return f"{-y} BCE" if y < 0 else f"{y} CE"

class MapScene(Scene):
    def construct(self):
        spec = SPEC
        self.camera.background_color = PAPER

        # Header title
        title = Text(spec.get("title", ""), font_size=32, color=INK, weight=BOLD).move_to(UP * 3.6)
        self.add(title)

        # Base map frame or background image
        bg = spec.get("background")
        if bg and os.path.exists(bg):
            base = ImageMobject(bg)
            base.scale_to_fit_height(5.5)
        else:
            base = Rectangle(width=11.2, height=5.5, fill_color="#d6c096",
                             fill_opacity=1, stroke_color=INK, stroke_width=3)
        base.move_to(UP * 0.45)
        self.add(base)

        L, R = base.get_left()[0], base.get_right()[0]
        T, B = base.get_top()[1], base.get_bottom()[1]

        def P(pt):
            return np.array([L + (R - L) * pt[0], T - (T - B) * pt[1], 0.0])

        actions = []

        # 1. Regions
        for r in spec.get("regions", []):
            pts = [P(p) for p in r["points"]]
            poly = Polygon(*pts, color=r.get("color", "#c0392b"),
                           fill_opacity=0.40, stroke_width=2.5)
            lp = P(r["label_pos"]) if "label_pos" in r else poly.get_center()
            lab = Text(r.get("label", r.get("name", "")), font_size=24,
                       color=INK, weight=BOLD).move_to(lp)
            actions.append((r.get("start", 0),
                            lambda poly=poly, lab=lab: AnimationGroup(FadeIn(poly), FadeIn(lab))))

        # 2. Arrows
        for a in spec.get("arrows", []):
            arr = Arrow(P(a["from"]), P(a["to"]), buff=0.1, stroke_width=5,
                        max_tip_length_to_length_ratio=0.25, color=a.get("color", "#8e44ad"))
            parts = [arr]
            if a.get("label"):
                mid = (P(a["from"]) + P(a["to"])) / 2 + UP * 0.28
                parts.append(Text(a["label"], font_size=18, color=INK).move_to(mid))
            actions.append((a.get("start", 0),
                            lambda arr=arr, parts=parts: AnimationGroup(
                                GrowArrow(arr), *[FadeIn(p) for p in parts[1:]])))

        # 3. Cities / Points
        for c in spec.get("points", []):
            dot = Dot(P(c["pos"]), radius=0.08, color=c.get("color", "#962d22"))
            lab = Text(c["label"], font_size=18, color=INK, weight=BOLD).next_to(dot, UR, buff=0.08)
            actions.append((c.get("start", 0),
                            lambda dot=dot, lab=lab: AnimationGroup(FadeIn(dot), FadeIn(lab))))

        # 4. Timeline
        tl = spec.get("timeline")
        if tl:
            y0, y1 = tl["start_year"], tl["end_year"]
            xl, xr, ty = -5.6, 5.6, -3.1

            def X(year):
                return xl + (xr - xl) * (year - y0) / (y1 - y0)

            line = Line([xl, ty, 0], [xr, ty, 0], color=INK, stroke_width=3)
            self.add(line)
            step = tl.get("tick_step", (y1 - y0) / 4)
            yr = y0
            while yr <= y1 + 1e-6:
                self.add(Line([X(yr), ty - 0.08, 0], [X(yr), ty + 0.08, 0],
                              color=INK, stroke_width=2))
                self.add(Text(fmt_year(yr), font_size=16, color=INK).move_to([X(yr), ty - 0.35, 0]))
                yr += step

            marker = Dot([X(y0), ty, 0], radius=0.13, color="#c0392b")
            self.add(marker)

            sorted_events = sorted(tl.get("events", []), key=lambda e: e["at"])
            for idx, ev in enumerate(sorted_events):
                target_x = max(-4.2, min(4.2, X(ev["year"])))
                cap = Text(f'{fmt_year(ev["year"])}: {ev["label"]}', font_size=20,
                           color=INK, weight=BOLD).move_to([target_x, ty + 0.45, 0])

                def make_anim(ev=ev, cap=cap, idx=idx, ev_list=sorted_events):
                    anims = [marker.animate.move_to([X(ev["year"]), ty, 0]), FadeIn(cap)]
                    if hasattr(self, "_active_cap") and self._active_cap is not None:
                        anims.append(FadeOut(self._active_cap))
                    self._active_cap = cap
                    return AnimationGroup(*anims)

                actions.append((ev["at"], make_anim))

        actions.sort(key=lambda a: a[0])
        now = 0.0
        for t, fn in actions:
            if t > now:
                self.wait(t - now)
                now = t
            self.play(fn(), run_time=RT)
            now += RT

        total = spec.get("duration", now)
        if total > now:
            self.wait(total - now)
