# 敵 gunner(硬さ 1、銃を構えて 1 発撃つ)の形・骨・動き。当たりの箱 40×72 px(0.8×1.44 m)、足元 z=0、pivot は箱の真ん中。
# 頭巾の細身の兵と長い銃。idle(銃を下げて立つ)・tele(銃を構え、銃口が予兆の色で光る)・rest(撃った後の反動)・down。
# 狙いの向きの線は画面が描く(絵の銃は前を向くだけ)。柔らかい体(布)。
from palette import PALETTE as P
from _parts import GLOW, dark, tele_pair

NEAR, FAR = -0.17, 0.17
BONES = [
    ("hips", None, (0, 0.66), (0, 0.76), 0),
    ("spine", "hips", (0, 0.76), (0, 1.08), 0),
    ("head", "spine", (0, 1.1), (0, 1.34), 0),
    ("arm_n", "spine", (0, 1.04), (0, 0.82), NEAR),
    ("fore_n", "arm_n", (0, 0.82), (0, 0.6), NEAR),
    ("arm_f", "spine", (0, 1.04), (0, 0.82), FAR),
    ("fore_f", "arm_f", (0, 0.82), (0, 0.6), FAR),
    ("gun", "spine", (0.06, 0.94), (0.16, 0.94), NEAR - 0.06),
    ("thigh_n", "hips", (0, 0.64), (0, 0.35), NEAR / 2),
    ("shin_n", "thigh_n", (0, 0.35), (0, 0.06), NEAR / 2),
    ("thigh_f", "hips", (0, 0.64), (0, 0.35), FAR / 2),
    ("shin_f", "thigh_f", (0, 0.35), (0, 0.06), FAR / 2),
]
TELE = [(21, 24)]


def build(kit):
    rig = kit.Rig(BONES)
    s = kit.shape
    body = P["gunner"]
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.78
        rig.attach(s("box", f"thigh_{side}", (0.14, 0.14, 0.31), (0, y / 2, 0.5), dark(P["foe_dark"], c)), f"thigh_{side}")
        rig.attach(s("box", f"shin_{side}", (0.13, 0.13, 0.28), (0, y / 2, 0.2), dark(P["foe_dark"], c * 0.9)), f"shin_{side}")
        rig.attach(s("box", f"boot_{side}", (0.22, 0.14, 0.11), (0.05, y / 2, 0.06), dark(body, c * 0.6)), f"shin_{side}")
    # 長い上着・頭巾・覆面と目
    rig.attach(s("box", "coat", (0.4, 0.34, 0.52), (-0.02, 0, 0.86), dark(body, 0.9)), "hips")
    rig.attach(s("box", "torso", (0.38, 0.34, 0.4), (0.0, 0, 0.98), body), "spine")
    rig.attach(s("box", "belt", (0.42, 0.36, 0.07), (0.0, 0, 0.78), P["foe_dark"]), "spine")
    rig.attach(s("ball", "hood", (0.19, 0.18, 0.2), (0.0, 0, 1.26), body), "head")
    rig.attach(s("ball", "face", (0.12, 0.14, 0.13), (0.09, -0.02, 1.24), P["foe_dark"]), "head")
    rig.attach(s("box", "visor", (0.08, 0.2, 0.04), (0.18, -0.04, 1.27), P["foe_eye"], line=None), "head")
    rig.attach(s("box", "hood_tail", (0.2, 0.08, 0.08), (-0.2, 0.04, 1.2), dark(body, 0.8), rot=(0, -40, 0)), "head")
    for side, y in (("f", FAR), ("n", NEAR)):
        c = 1.0 if side == "n" else 0.78
        rig.attach(s("box", f"uarm_{side}", (0.12, 0.12, 0.24), (0, y, 0.93), dark(body, c)), f"arm_{side}")
        rig.attach(s("box", f"farm_{side}", (0.11, 0.11, 0.2), (0, y, 0.71), dark(body, c * 0.9)), f"fore_{side}")
        rig.attach(s("ball", f"hand_{side}", (0.06, 0.06, 0.06), (0, y, 0.6), dark(P["foe_dark"], c)), f"fore_{side}")
    # 銃(手前)。銃口と、溜めの光る玉
    g = NEAR - 0.06
    rig.attach(s("box", "stock", (0.24, 0.08, 0.14), (-0.08, g, 0.92), P["sheath"]), "gun")
    rig.attach(s("box", "barrel", (0.56, 0.08, 0.1), (0.3, g, 0.95), dark(P["armor_dark"], 0.9)), "gun")
    rig.attach(s("box", "scope", (0.18, 0.06, 0.06), (0.2, g, 1.03), P["foe_dark"]), "gun")
    for o in tele_pair(kit, "muzzle", "cyl", (0.065, 0.12), (0.62, g, 0.95), P["armor"], TELE, rot=(0, 90, 0)):
        rig.attach(o, "gun")
    orb = s("ball", "orb", (0.1, 0.1, 0.1), (0.72, g - 0.02, 0.95), P["tele"], line=None, steps=GLOW)
    kit.show(orb, TELE)
    rig.attach(orb, "gun")

    # 銃を下げて立つ(1〜8)
    for f, up in ((1, 0.0), (5, -0.02), (9, 0.0)):
        rig.pose(f, {"spine": 4, "head": -4, "gun": 32, "arm_n": 18, "fore_n": 40, "arm_f": 30, "fore_f": 40,
                     "thigh_n": 6, "shin_n": -6, "thigh_f": -6, "shin_f": -4}, offset=(0, up))
    # 構える(21〜24): 銃を水平に、足を開く。光る玉が脈打つ
    for f in (21, 25):
        rig.pose(f, {"spine": 6, "head": -2, "gun": 0, "arm_n": 40, "fore_n": 55, "arm_f": 70, "fore_f": 30,
                     "thigh_n": 22, "shin_n": -16, "thigh_f": -20, "shin_f": -8}, offset=(0, -0.04))
    rig.pose(23, {"spine": 6, "head": -2, "gun": 0, "arm_n": 40, "fore_n": 55, "arm_f": 70, "fore_f": 30,
                  "thigh_n": 22, "shin_n": -16, "thigh_f": -20, "shin_f": -8}, offset=(-0.01, -0.045))
    kit.key(orb, 21, scale=(1, 1, 1))
    kit.key(orb, 23, scale=(1.5, 1.5, 1.5))
    kit.key(orb, 25, scale=(1, 1, 1))
    # 反動(31〜34): 銃口が上へ跳ね、体が反る
    for f, k in ((31, 1.0), (33, 0.6), (35, 0.6)):
        rig.pose(f, {"spine": -12 * k, "head": 8 * k, "gun": -28 * k, "arm_n": 30, "fore_n": 70, "arm_f": 60, "fore_f": 50,
                     "thigh_n": 20, "shin_n": -14, "thigh_f": -22, "shin_f": -10}, offset=(-0.06 * k, -0.03))
    # 倒れる(41・43)
    rig.pose(41, {"hips": -28, "spine": -10, "head": -16, "gun": 50, "arm_n": 40, "fore_n": 20, "arm_f": 60, "fore_f": 20,
                  "thigh_n": 46, "shin_n": -76, "thigh_f": 36, "shin_f": -66}, offset=(-0.06, -0.26))
    rig.pose(43, {"hips": -84, "spine": -6, "head": -10, "gun": 70, "arm_n": 140, "fore_n": 10, "arm_f": 160, "fore_f": 10,
                  "thigh_n": 18, "shin_n": -26, "thigh_f": 8, "shin_f": -18}, offset=(-0.12, -0.5))

    return {
        "size_px": (288, 224),
        "center_m": (-0.25, 0.72),
        "pivot_m": (0.0, 0.72),
        "animations": {
            "idle": {"start": 1, "end": 8, "step": 2, "loop": True},
            "tele": {"start": 21, "end": 24, "step": 2, "loop": True},
            "rest": {"start": 31, "end": 34, "step": 2, "loop": False, "marks": {"shot": 31}},
            "down": {"start": 41, "end": 43, "step": 2, "loop": False},
        },
    }
