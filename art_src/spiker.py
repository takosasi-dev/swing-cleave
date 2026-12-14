# 敵 spiker(硬さ 2、杭のそばに浮いて棘を出す)の形と動き。当たりの箱 40×40 px(0.8×0.8 m)、体の真ん中が原点で pivot (0, 0)。
# 金属の帯を巻いた丸い体に 12 本の棘。idle(棘を引っ込める)・tele(棘の先が少し出て予兆の色)・attack(全部出す。先は半径 1.28 m)・down。
# 上下の揺れは画面が足す(絵では揺らさない)。
import math

from palette import PALETTE as P
from _parts import GLOW, dark

R0 = 0.26  # 棘の根元(体の中)
TIP = 1.28  # 出し切った棘の先(画面の 64 px)
TELE_TIP = 0.62
IDLE, TELE, ATTACK, DOWN = (1, 8), (21, 24), (31, 34), (41, 43)


def build(kit):
    s = kit.shape
    body = P["spiker"]
    root = kit.empty("spiker")
    slides = []
    for i in range(12):
        a = 30 * i
        turn = kit.empty(f"turn{i}", (0, 0.02, 0), root)
        turn.rotation_euler = (0, math.radians(-a), 0)
        slide = kit.empty(f"slide{i}", (R0, 0, 0), turn)
        L = TIP - R0
        sp = s("cone", f"spike{i}", (0.085, L, 12), (L / 2, 0, 0), dark(P["armor"], 1.05), rot=(0, 90, 0), parent=slide)
        gl = s("cone", f"spike{i}_tele", (0.085, L, 12), (L / 2, 0, 0), P["tele"], rot=(0, 90, 0), parent=slide, steps=GLOW)
        kit.show(sp, [ATTACK, DOWN])
        kit.show(gl, [TELE])
        slides.append(slide)
    s("ball", "body", (0.36, 0.36, 0.36), (0, 0, 0), body, parent=root)
    # 硬さ 2: 金属の帯を十字に巻き、鋲を打つ
    s("ring", "band_h", (0.37, 0.05), (0, 0, 0), P["armor_dark"], parent=root, rot=(90, 0, 0))
    s("ring", "band_v", (0.37, 0.05), (0, 0, 0), P["armor_dark"], parent=root, rot=(0, 0, 90))
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        s("ball", f"rivet{i}", (0.03, 0.03, 0.03), (0.3 * math.cos(a), -0.2, 0.3 * math.sin(a)), P["rivet"], line=None, parent=root)
    s("ball", "eye", (0.1, 0.06, 0.1), (0.19, -0.28, 0.13), P["foe_eye"], parent=root)
    pupil = s("ball", "pupil", (0.045, 0.03, 0.05), (0.22, -0.34, 0.13), P["line"], line=None, parent=root)

    L = TIP - R0
    sx = {"in": 0.0001, "tele": (TELE_TIP - R0) / L, "out": 1.0}
    for f, st, sc in ((1, "in", 1.0), (5, "in", 1.04), (9, "in", 1.0), (21, "tele", 1.0), (23, "tele", 1.06), (25, "tele", 1.0),
                      (31, "out", 1.0), (35, "out", 1.0), (41, "out", 1.0), (43, "out", 1.0)):
        for sl in slides:
            kit.key(sl, f, scale=(sx[st], 1, 1))
        kit.key(root, f, scale=(sc, sc, sc), rot=(0, 0, 0), loc=(0, 0, 0))
    # 倒れる: 棘が垂れ、体が傾いて沈む
    kit.key(root, 41, rot=(0, 25, 0), loc=(0, 0, -0.05))
    kit.key(root, 43, rot=(0, 60, 0), loc=(0, 0, -0.15))
    for sl in slides:
        kit.key(sl, 41, scale=(0.5, 1, 1))
        kit.key(sl, 43, scale=(0.3, 1, 1))
    kit.key(pupil, 1, scale=(1, 1, 1))
    kit.key(pupil, 41, scale=(1, 1, 1))
    kit.key(pupil, 43, scale=(1.4, 1, 0.25))

    return {
        "size_px": (288, 288),
        "center_m": (0.0, 0.0),
        "pivot_m": (0.0, 0.0),
        "animations": {
            "idle": {"start": 1, "end": 8, "step": 2, "loop": True},
            "tele": {"start": 21, "end": 24, "step": 2, "loop": True},
            "attack": {"start": 31, "end": 34, "step": 2, "loop": True},
            "down": {"start": 41, "end": 43, "step": 2, "loop": False},
        },
    }
