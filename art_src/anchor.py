# 杭(糸を掛ける金具)の形。画面で直径 約 18 px(0.36 m)の環と、裏の座金。pivot は真ん中。idle 1 コマ。
# 前景で一番目立つよう、明るい色で影を浅くする(遊びの物の中で一番明るい)。
from palette import PALETTE as P

LIGHT = (0.82, 0.93, 1.0)  # 影を浅く


def build(kit):
    s = kit.shape
    s("cyl", "washer", (0.15, 0.06), (0, 0.08, 0), P["mount_dark"], rot=(90, 0, 0), steps=LIGHT)
    s("ring", "eye", (0.13, 0.045), (0, -0.02, 0), P["anchor"], steps=LIGHT)
    s("ball", "pin", (0.05, 0.05, 0.05), (0, -0.04, 0), P["hilt"], steps=LIGHT)
    return {
        "size_px": (48, 48),
        "center_m": (0.0, 0.0),
        "pivot_m": (0.0, 0.0),
        "animations": {"idle": {"start": 1, "end": 1, "step": 1, "loop": True}},
    }
