# 敵 grunt(硬さ 1、歩いて寄って殴る)の形・骨・動き。当たりの箱 40×80 px(0.8×1.6 m)、足元 z=0、pivot は箱の真ん中。
# 動き: idle(歩く)・tele(拳を後ろへ引いて溜める。手前の拳が予兆の色)・attack(拳を突き出す)・rest(息をつく)・down(倒れる)。
# 柔らかい体(布と肌だけ、金属の板なし)。右(+X)向き。
from palette import PALETTE as P
from _parts import dark, tele_pair

NEAR, FAR = -0.2, 0.2
BONES = [
    ("hips", None, (0, 0.74), (0, 0.84), 0),
    ("spine", "hips", (0, 0.84), (0, 1.22), 0),
    ("head", "spine", (0, 1.24), (0, 1.5), 0),
    ("arm_n", "spine", (0, 1.16), (0, 0.9), NEAR),
    ("fore_n", "arm_n", (0, 0.9), (0, 0.64), NEAR),
    ("arm_f", "spine", (0, 1.16), (0, 0.9), FAR),
    ("fore_f", "arm_f", (0, 0.9), (0, 0.64), FAR),
    ("thigh_n", "hips", (0, 0.72), (0, 0.4), NEAR / 2),
    ("shin_n", "thigh_n", (0, 0.4), (0, 0.08), NEAR / 2),
    ("thigh_f", "hips", (0, 0.72), (0, 0.4), FAR / 2),
    ("shin_f", "thigh_f", (0, 0.4), (0, 0.08), FAR / 2),
]
TELE = [(21, 24)]


def build(kit):
    rig = kit.Rig(BONES)
    s = kit.shape
    body = P["grunt"]
    # 脚と腰
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.78
        rig.attach(s("box", f"thigh_{side}", (0.17, 0.16, 0.34), (0, y / 2, 0.56), dark(P["foe_dark"], c)), f"thigh_{side}")
        rig.attach(s("box", f"shin_{side}", (0.15, 0.15, 0.3), (0, y / 2, 0.24), dark(body, c * 0.9)), f"shin_{side}")
        rig.attach(s("box", f"foot_{side}", (0.26, 0.17, 0.12), (0.06, y / 2, 0.07), dark(P["foe_dark"], c * 0.8)), f"shin_{side}")
    rig.attach(s("box", "belt", (0.52, 0.38, 0.18), (0, 0, 0.78), P["foe_dark"]), "hips")
    # 胴(丸く前かがみ)と頭(小さな角・怒った目)
    rig.attach(s("ball", "torso", (0.31, 0.27, 0.34), (0.03, 0, 1.03), body), "spine")
    rig.attach(s("ball", "belly", (0.2, 0.2, 0.18), (0.12, -0.06, 0.92), dark(body, 1.12)), "spine")
    rig.attach(s("ball", "head", (0.2, 0.19, 0.19), (0.08, 0, 1.38), body), "head")
    rig.attach(s("box", "jaw", (0.18, 0.2, 0.1), (0.16, -0.02, 1.27), dark(body, 0.85)), "head")
    for i, x in enumerate((-0.04, 0.12)):
        rig.attach(s("cone", f"horn{i}", (0.05, 0.14, 12), (x, 0.0, 1.6), dark(P["foe_eye"], 0.85), rot=(0, 15 + 10 * i, 0)), "head")
    rig.attach(s("ball", "eye", (0.05, 0.03, 0.045), (0.22, -0.13, 1.42), P["foe_eye"], line=None), "head")
    rig.attach(s("ball", "pupil", (0.022, 0.02, 0.025), (0.255, -0.155, 1.415), P["line"], line=None), "head")
    rig.attach(s("box", "brow", (0.14, 0.06, 0.04), (0.2, -0.13, 1.49), P["line"], line=None, rot=(0, 18, 0)), "head")
    # 腕(奥を先に)。手前の拳が予兆の色で光る
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.78
        rig.attach(s("box", f"uarm_{side}", (0.15, 0.15, 0.28), (0, y, 1.03), dark(body, c)), f"arm_{side}")
        if side == "n":
            for o in tele_pair(kit, "farm_n", "box", (0.16, 0.16, 0.22), (0, y, 0.77), body, TELE):
                rig.attach(o, "fore_n")
            for o in tele_pair(kit, "fist_n", "ball", (0.15, 0.13, 0.15), (0.01, y - 0.02, 0.6), dark(P["foe_eye"], 0.9), TELE):
                rig.attach(o, "fore_n")
        else:
            rig.attach(s("box", f"farm_{side}", (0.16, 0.16, 0.22), (0, y, 0.77), dark(body, c * 0.92)), f"fore_{side}")
            rig.attach(s("ball", "fist_f", (0.12, 0.11, 0.12), (0.01, y, 0.6), dark(P["foe_eye"], 0.7)), "fore_f")

    # 歩く(1〜12): 2 歩で 1 周
    walk = [(1, 26, -8, -22, -30, 0.0, -22, 22), (4, 4, -6, 4, -48, 0.04, 0, 0),
            (7, -22, -30, 26, -8, 0.0, 22, -22), (10, 4, -48, 4, -6, 0.04, 0, 0), (13, 26, -8, -22, -30, 0.0, -22, 22)]
    for f, tn, sn, tf, sf, up, an, af in walk:
        rig.pose(f, {"spine": 12, "head": -10, "thigh_n": tn, "shin_n": sn, "thigh_f": tf, "shin_f": sf,
                     "arm_n": an, "fore_n": 35, "arm_f": af, "fore_f": 35}, offset=(0, up))
    # 溜める(21〜24): 手前の拳を後ろ上へ引き、体を反らす。小さく震える
    for f, sp in ((21, -12), (23, -16), (25, -12)):
        rig.pose(f, {"spine": sp, "head": 6, "arm_n": -80, "fore_n": -45, "arm_f": 45, "fore_f": 70,
                     "thigh_n": 28, "shin_n": -20, "thigh_f": -24, "shin_f": -12}, offset=(-0.04, -0.03))
    # 突き出す(31〜35)
    rig.pose(31, {"spine": 14, "head": -10, "arm_n": 55, "fore_n": 30, "arm_f": -30, "fore_f": 40,
                  "thigh_n": 32, "shin_n": -24, "thigh_f": -30, "shin_f": -10}, offset=(0.06, -0.04))
    for f in (33, 35):
        rig.pose(f, {"spine": 22, "head": -18, "arm_n": 92, "fore_n": 0, "arm_f": -40, "fore_f": 30,
                     "thigh_n": 36, "shin_n": -30, "thigh_f": -34, "shin_f": -6}, offset=(0.12, -0.06))
    # 息をつく(41〜44): 前かがみで腕をだらり
    for f, up in ((41, 0.0), (43, -0.04), (45, 0.0)):
        rig.pose(f, {"spine": 26, "head": 8, "arm_n": 10, "fore_n": 10, "arm_f": 14, "fore_f": 10,
                     "thigh_n": 14, "shin_n": -24, "thigh_f": -8, "shin_f": -20}, offset=(0, up - 0.05))
    # 倒れる(51 膝が折れる・53 仰向け)
    rig.pose(51, {"hips": -30, "spine": -10, "head": -20, "arm_n": 40, "fore_n": 20, "arm_f": 60, "fore_f": 20,
                  "thigh_n": 50, "shin_n": -80, "thigh_f": 40, "shin_f": -70}, offset=(-0.08, -0.3))
    rig.pose(53, {"hips": -84, "spine": -6, "head": -10, "arm_n": 150, "fore_n": 10, "arm_f": 170, "fore_f": 10,
                  "thigh_n": 20, "shin_n": -30, "thigh_f": 10, "shin_f": -20}, offset=(-0.15, -0.56))

    return {
        "size_px": (320, 256),
        "center_m": (-0.1, 0.8),
        "pivot_m": (0.0, 0.8),
        "animations": {
            "idle": {"start": 1, "end": 12, "step": 2, "loop": True, "marks": {"step": [1, 7]}},
            "tele": {"start": 21, "end": 24, "step": 2, "loop": True},
            "attack": {"start": 31, "end": 35, "step": 2, "loop": False, "marks": {"hit": 33}},
            "rest": {"start": 41, "end": 44, "step": 2, "loop": True},
            "down": {"start": 51, "end": 53, "step": 2, "loop": False},
        },
    }
