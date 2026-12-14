# 敵 brute(硬さ 3、重い突進役)の形・骨・動き。当たりの箱 72×100 px(1.44×2.0 m)、足元 z=0、pivot は箱の真ん中。
# 厚い鉄の鎧を着た角のある大男。idle(重く歩く)・tele(頭を下げて足を掻く。角が予兆の色)・attack(突進の走り)・rest(肩で息)・down。
from palette import PALETTE as P
from _parts import dark, tele_pair

NEAR, FAR = -0.32, 0.32
BONES = [
    ("hips", None, (0, 0.9), (0, 1.02), 0),
    ("spine", "hips", (0, 1.02), (0, 1.55), 0),
    ("head", "spine", (0.4, 1.42), (0.4, 1.66), 0),
    ("arm_n", "spine", (0, 1.56), (0, 1.12), NEAR),
    ("fore_n", "arm_n", (0, 1.12), (0, 0.74), NEAR),
    ("arm_f", "spine", (0, 1.56), (0, 1.12), FAR),
    ("fore_f", "arm_f", (0, 1.12), (0, 0.74), FAR),
    ("thigh_n", "hips", (0, 0.9), (0, 0.48), NEAR / 2),
    ("shin_n", "thigh_n", (0, 0.48), (0, 0.08), NEAR / 2),
    ("thigh_f", "hips", (0, 0.9), (0, 0.48), FAR / 2),
    ("shin_f", "thigh_f", (0, 0.48), (0, 0.08), FAR / 2),
]
TELE = [(21, 24)]


def build(kit):
    rig = kit.Rig(BONES)
    s = kit.shape
    body = P["brute"]
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.76
        rig.attach(s("box", f"thigh_{side}", (0.28, 0.26, 0.44), (0, y / 2, 0.7), dark(body, c * 0.8)), f"thigh_{side}")
        rig.attach(s("box", f"shin_{side}", (0.26, 0.26, 0.4), (0, y / 2, 0.3), dark(body, c * 0.9)), f"shin_{side}")
        rig.attach(s("box", f"greave_{side}", (0.3, 0.27, 0.3), (0.03, y / 2 - 0.02, 0.3), dark(P["armor"], c * 0.9)), f"shin_{side}")
        rig.attach(s("box", f"hoof_{side}", (0.34, 0.26, 0.14), (0.06, y / 2, 0.07), dark(P["armor_dark"], c)), f"shin_{side}")
    rig.attach(s("box", "belt", (0.8, 0.6, 0.24), (0, 0, 0.98), P["armor_dark"]), "hips")
    # 大きな胴と、厚い胸当て・背の板(硬さ 3: 板を重ね、鋲を多く)
    rig.attach(s("ball", "torso", (0.5, 0.44, 0.48), (-0.02, 0, 1.32), body), "spine")
    rig.attach(s("box", "chest", (0.46, 0.2, 0.56), (0.2, -0.36, 1.28), P["armor"], rot=(0, 10, 0)), "spine")
    rig.attach(s("box", "chest2", (0.36, 0.2, 0.2), (0.26, -0.38, 1.0), dark(P["armor"], 0.85)), "spine")
    rig.attach(s("box", "back", (0.36, 0.5, 0.7), (-0.34, 0, 1.48), dark(P["armor"], 0.8), rot=(0, -14, 0)), "spine")
    for i, (x, z) in enumerate(((0.36, 1.46), (0.4, 1.3), (0.42, 1.14), (0.06, 1.5), (0.1, 1.1))):
        rig.attach(s("ball", f"rivet{i}", (0.03, 0.03, 0.03), (x, -0.48, z), P["rivet"], line=None), "spine")
    # 頭(低く前)・兜の板・角(予兆の色で光る)・鼻輪・目
    rig.attach(s("ball", "head", (0.21, 0.22, 0.2), (0.58, -0.08, 1.5), dark(body, 0.92)), "head")
    rig.attach(s("box", "helm", (0.32, 0.46, 0.13), (0.56, -0.08, 1.66), P["armor"]), "head")
    rig.attach(s("box", "snout", (0.16, 0.26, 0.16), (0.76, -0.1, 1.44), dark(body, 1.1)), "head")
    rig.attach(s("ring", "nose_ring", (0.05, 0.015), (0.82, -0.24, 1.36), P["hilt"], line=None), "head")
    rig.attach(s("ball", "eye", (0.04, 0.03, 0.035), (0.7, -0.28, 1.55), P["foe_eye"], line=None), "head")
    rig.attach(s("box", "brow", (0.14, 0.05, 0.04), (0.69, -0.28, 1.6), P["line"], line=None, rot=(0, 20, 0)), "head")
    for side, y in (("f", 0.06), ("n", -0.26)):
        c = 1.0 if side == "n" else 0.8
        for o in tele_pair(kit, f"horn_{side}", "cone", (0.12, 0.54, 16), (0.86, y, 1.76), dark(P["foe_eye"], 0.92 * c), TELE,
                           rot=(0, 62, 0)):
            rig.attach(o, "head")
    # 太い腕と籠手
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.76
        rig.attach(s("ball", f"pauldron_{side}", (0.26, 0.22, 0.2), (0.0, y, 1.6), dark(P["armor"], c)), f"arm_{side}")
        rig.attach(s("box", f"uarm_{side}", (0.24, 0.22, 0.4), (0, y, 1.32), dark(body, c)), f"arm_{side}")
        rig.attach(s("box", f"gaunt_{side}", (0.27, 0.25, 0.36), (0, y, 0.93), dark(P["armor"], c * 0.85)), f"fore_{side}")
        rig.attach(s("ball", f"fist_{side}", (0.15, 0.14, 0.14), (0.02, y, 0.74), dark(P["armor_dark"], c)), f"fore_{side}")

    # 重く歩く(1〜12)
    walk = [(1, 20, -8, -16, -22, 0.0, -14, 14), (4, 3, -5, 3, -34, 0.03, 0, 0),
            (7, -16, -22, 20, -8, 0.0, 14, -14), (10, 3, -34, 3, -5, 0.03, 0, 0), (13, 20, -8, -16, -22, 0.0, -14, 14)]
    for f, tn, sn, tf, sf, up, an, af in walk:
        rig.pose(f, {"spine": 10, "head": -4, "thigh_n": tn, "shin_n": sn, "thigh_f": tf, "shin_f": sf,
                     "arm_n": an, "fore_n": 20, "arm_f": af, "fore_f": 20}, offset=(0, up))
    # 頭を下げて足を掻く(21〜24): 手前の足を後ろへ掻く
    for f, tn, sn in ((21, -10, -50), (23, -34, -30), (25, -10, -50)):
        rig.pose(f, {"spine": 26, "head": 22, "thigh_n": tn, "shin_n": sn, "thigh_f": 24, "shin_f": -26,
                     "arm_n": 24, "fore_n": 34, "arm_f": 30, "fore_f": 30}, offset=(0, -0.08))
    # 突進(31〜38): 前へ倒れて走る。足が着く 31・35 に印 step
    run = [(31, 36, -30, -30, -20, 0.0), (33, 4, -86, -4, -40, 0.06), (35, -30, -20, 36, -30, 0.0), (37, -4, -40, 4, -86, 0.06),
           (39, 36, -30, -30, -20, 0.0)]
    for f, tn, sn, tf, sf, up in run:
        rig.pose(f, {"spine": 34, "head": 26, "thigh_n": tn, "shin_n": sn, "thigh_f": tf, "shin_f": sf,
                     "arm_n": -40, "fore_n": 50, "arm_f": -30, "fore_f": 50}, offset=(0.05, up - 0.08))
    # 肩で息(41〜44)
    for f, sp, up in ((41, 18, 0.0), (43, 26, -0.05), (45, 18, 0.0)):
        rig.pose(f, {"spine": sp, "head": 6, "arm_n": 6, "fore_n": 8, "arm_f": 10, "fore_f": 8,
                     "thigh_n": 12, "shin_n": -20, "thigh_f": -8, "shin_f": -16}, offset=(0, up - 0.04))
    # 倒れる(51・53)
    rig.pose(51, {"hips": -24, "spine": -8, "head": -16, "arm_n": 40, "fore_n": 20, "arm_f": 50, "fore_f": 20,
                  "thigh_n": 46, "shin_n": -76, "thigh_f": 36, "shin_f": -66}, offset=(-0.08, -0.32))
    rig.pose(53, {"hips": -82, "spine": -6, "head": -6, "arm_n": 140, "fore_n": 10, "arm_f": 160, "fore_f": 10,
                  "thigh_n": 18, "shin_n": -26, "thigh_f": 8, "shin_f": -18}, offset=(-0.2, -0.56))

    return {
        "size_px": (448, 320),
        "center_m": (-0.5, 1.0),
        "pivot_m": (0.0, 1.0),
        "animations": {
            "idle": {"start": 1, "end": 12, "step": 2, "loop": True, "marks": {"step": [1, 7]}},
            "tele": {"start": 21, "end": 24, "step": 2, "loop": True},
            "attack": {"start": 31, "end": 38, "step": 2, "loop": True, "marks": {"step": [31, 35]}},
            "rest": {"start": 41, "end": 44, "step": 2, "loop": True},
            "down": {"start": 51, "end": 53, "step": 2, "loop": False},
        },
    }
