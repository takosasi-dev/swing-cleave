# 自分(ワイヤーと刀を持つ人)の形・骨・動き(走る・振る・立つ・跳ぶ。Phase 5 で斬る・弾かれるを足した)。render.py が build(kit) を呼ぶ。右(+X)を向く。左向きは Godot の flip_h。
# 振るは「糸が真上の向きでぶら下がり、脚で漕ぐ」姿勢。糸そのものと糸の角度への傾きは絵に焼かず、画面のコードが絵を回して足す。
# 写し元: knock-chain の art_src/player.py(コミット 242bcba)の骨と組み方。形と動きはこのゲームの物。
import math

from palette import PALETTE as P

NEAR, FAR = -0.2, 0.2  # 手前と奥の手足の奥行き(m)

BONES = [
    ("hips", None, (0, 0.92), (0, 1.02), 0),
    ("spine", "hips", (0, 1.02), (0, 1.42), 0),
    ("head", "spine", (0, 1.46), (0, 1.72), 0),
    ("arm_n", "spine", (0, 1.38), (0, 1.09), NEAR),
    ("fore_n", "arm_n", (0, 1.09), (0, 0.82), NEAR),
    ("arm_f", "spine", (0, 1.38), (0, 1.09), FAR),
    ("fore_f", "arm_f", (0, 1.09), (0, 0.82), FAR),
    ("thigh_n", "hips", (0, 0.92), (0, 0.5), NEAR / 2),
    ("shin_n", "thigh_n", (0, 0.5), (0, 0.1), NEAR / 2),
    ("thigh_f", "hips", (0, 0.92), (0, 0.5), FAR / 2),
    ("shin_f", "thigh_f", (0, 0.5), (0, 0.1), FAR / 2),
]

SLASH = (71, 77)  # 斬る(Phase 5)のコマの範囲。この間だけ刀を手に持つ
SWORD_DEG = -30  # 背中の刀の傾き(柄が後ろ上)
SWORD_AXIS = (-0.5, 0.866)  # 上の向き(sin, cos)


def _dark(hexcol, k=0.78):
    h = hexcol.lstrip("#")
    return "#" + "".join(f"{round(int(h[i:i + 2], 16) * k):02X}" for i in (0, 2, 4))


def _along(center, d):
    return (center[0] + SWORD_AXIS[0] * d, center[1] + SWORD_AXIS[1] * d)


def _grip(spine_deg):
    """背の傾き spine_deg(度)の時、伸ばした奥の腕の手が体の真ん中の真上に来る腕の角度(度)。"""
    s = math.radians(spine_deg)
    return spine_deg + 180 - math.degrees(math.asin(-0.36 / 0.58 * math.sin(s)))


def build(kit):
    rig = kit.Rig(BONES)
    s = kit.shape
    # 背中の刀(体の奥)。鞘・鍔・柄
    c = (-0.2, 1.18)
    rot = (0, SWORD_DEG, 0)
    rig.attach(s("box", "sheath", (0.08, 0.06, 0.86), (c[0], 0.24, c[1]), P["sheath"], rot=rot), "spine")
    g = _along(c, 0.45)
    rig.attach(s("box", "guard", (0.17, 0.08, 0.05), (g[0], 0.24, g[1]), P["hilt"], rot=rot), "spine")
    h = _along(c, 0.6)
    rig.attach(s("cyl", "hilt", (0.035, 0.26), (h[0], 0.24, h[1]), P["sheath"], rot=rot), "spine")
    # 胴と頭(コートの裾は腰に付けて脚と一緒に動かない)
    rig.attach(s("box", "pelvis", (0.36, 0.34, 0.2), (0, 0, 0.95), P["pants"]), "hips")
    rig.attach(s("box", "skirt", (0.4, 0.37, 0.24), (-0.03, 0, 0.9), P["coat"]), "hips")
    rig.attach(s("box", "torso", (0.4, 0.38, 0.48), (0.01, 0, 1.22), P["coat"]), "spine")
    rig.attach(s("ball", "head", (0.19, 0.18, 0.19), (0.02, 0, 1.6), P["skin"]), "head")
    rig.attach(s("ball", "hair", (0.21, 0.19, 0.13), (-0.03, 0, 1.71), P["hair"]), "head")
    rig.attach(s("ball", "eye", (0.025, 0.02, 0.045), (0.17, -0.07, 1.62), P["eye"], line=None), "head")
    # 首の襟巻きと、後ろへなびく端
    rig.attach(s("cyl", "scarf", (0.15, 0.1), (0.0, 0, 1.45), P["scarf"]), "spine")
    rig.attach(s("box", "scarf_tail", (0.44, 0.05, 0.1), (-0.3, 0.06, 1.4), P["scarf"], rot=(0, -20, 0)), "spine")
    # 手足(奥を先に。手前ほど明るい)。奥の前腕にワイヤーの射出器(振る時に奥の手で糸をつかみ、顔を隠さない)
    for side, y in (("f", FAR), ("n", NEAR)):
        coat = P["coat"] if side == "n" else _dark(P["coat"])
        pants = P["pants"] if side == "n" else _dark(P["pants"])
        skin = P["skin"] if side == "n" else _dark(P["skin"])
        rig.attach(s("box", f"uarm_{side}", (0.13, 0.13, 0.31), (0, y, 1.235), coat), f"arm_{side}")
        rig.attach(s("box", f"farm_{side}", (0.11, 0.11, 0.23), (0, y, 0.96), skin), f"fore_{side}")
        rig.attach(s("ball", f"hand_{side}", (0.075, 0.07, 0.08), (0.01, y, 0.80), skin), f"fore_{side}")
        rig.attach(s("box", f"thigh_{side}", (0.17, 0.16, 0.4), (0, y / 2, 0.72), pants), f"thigh_{side}")
        rig.attach(s("box", f"shin_{side}", (0.14, 0.14, 0.36), (0, y / 2, 0.3), pants), f"shin_{side}")
        rig.attach(s("box", f"shoe_{side}", (0.26, 0.16, 0.13), (0.06, y / 2, 0.06), P["shoe"]), f"shin_{side}")
    rig.attach(s("box", "gear", (0.15, 0.14, 0.15), (0.0, FAR - 0.02, 0.97), _dark(P["gear"], 0.9)), "fore_f")
    # Phase 5: 斬る間だけ手前の手に刀を持たせ、背中の柄と鍔を隠す(出し入れは hide_render のキー。既存の動きのコマは変えない)
    held = [s("cyl", "held_hilt", (0.035, 0.2), (0.01, NEAR - 0.06, 0.8), P["sheath"]),
            s("box", "held_guard", (0.16, 0.08, 0.05), (0.01, NEAR - 0.06, 0.68), P["hilt"]),
            s("box", "held_blade", (0.07, 0.03, 0.6), (0.01, NEAR - 0.06, 0.36), P["blade"])]
    for o in held:
        rig.attach(o, "fore_n")
        kit.show(o, [SLASH])
    for name in ("guard", "hilt"):
        kit.show(kit.bpy.data.objects[name], [(1, SLASH[0] - 1), (SLASH[1] + 1, 999)])

    # 走る(1〜16): 2 歩で 1 周。前のめりで速い。足が着く 1・9 に印 step
    stride = [
        (1, 32, -40, -30, -10, 0.0, -50, 55),
        (5, 5, -95, -5, -40, 0.05, -10, 10),
        (9, -30, -10, 32, -40, 0.0, 55, -50),
        (13, -5, -40, 5, -95, 0.05, 10, -10),
        (17, 32, -40, -30, -10, 0.0, -50, 55),
    ]
    for f, tn, sn, tf, sf, up, an, af in stride:
        rig.pose(f, {"spine": 20, "head": -14, "thigh_n": tn, "shin_n": sn, "thigh_f": tf, "shin_f": sf,
                     "arm_n": an, "fore_n": 85, "arm_f": af, "fore_f": 85}, offset=(0, up - 0.03))
    # 振る(21〜44): 奥の手を伸ばし切って真上の糸をつかみ、体はその下にぶら下がって脚を前後に漕ぐ。21 と 45 が同じ姿勢で繰り返す。
    # Phase 1 で直した: 糸をつかむ手を、画面が絵を回す中心(体の真ん中、足元から 0.84 m)の真上 1.1 m 前後に置く。腕も少し長くした(手が頭の上に出るように)。
    # 手の x = 0.36 sin(背) + 0.58 sin(腕 − 背) = 0 になるよう、背の傾きごとに腕の角度を合わせる(_grip)。
    fwd = {"spine": -6, "head": -8, "arm_n": -40, "fore_n": 45,
           "thigh_n": 55, "shin_n": -15, "thigh_f": 40, "shin_f": -35}
    back = {"spine": 8, "head": -16, "arm_n": 30, "fore_n": 55,
            "thigh_n": -18, "shin_n": -65, "thigh_f": -28, "shin_f": -50}
    mid = {k: (fwd[k] + back[k]) / 2 for k in fwd}
    for f, pose in ((21, fwd), (27, mid), (33, back), (39, mid), (45, fwd)):
        rig.pose(f, {**pose, "arm_f": _grip(pose["spine"]), "fore_f": 0})
    # 立つ(51、1 コマ)と跳ぶ(61 上り・63 下り、繰り返さない)。Phase 1 で足した
    rig.pose(51, {"spine": 4, "head": -4, "arm_n": -8, "fore_n": 20, "arm_f": 6, "fore_f": 25,
                  "thigh_n": 4, "shin_n": -6, "thigh_f": -4, "shin_f": -4})
    rig.pose(61, {"spine": 8, "head": -6, "arm_n": -50, "fore_n": 60, "arm_f": 60, "fore_f": 50,
                  "thigh_n": 75, "shin_n": -100, "thigh_f": 30, "shin_f": -70})
    rig.pose(63, {"spine": -4, "head": -10, "arm_n": 100, "fore_n": 30, "arm_f": 140, "fore_f": 20,
                  "thigh_n": 25, "shin_n": -30, "thigh_f": -15, "shin_f": -40})
    # Phase 5: 斬る(71〜77、繰り返さない): 背の柄を抜き(71)、頭の上から前へ弧を描いて(73・75)振り抜く(77)。印 hit は 75
    legs = {"thigh_n": 30, "shin_n": -20, "thigh_f": -22, "shin_f": -14}
    rig.pose(71, {"spine": -6, "head": -4, "arm_n": 150, "fore_n": 90, "arm_f": 20, "fore_f": 40, **legs}, offset=(0, -0.03))
    rig.pose(73, {"spine": 4, "head": -8, "arm_n": 135, "fore_n": 0, "arm_f": -20, "fore_f": 50, **legs}, offset=(0.02, -0.04))
    rig.pose(75, {"spine": 10, "head": -10, "arm_n": 72, "fore_n": -28, "arm_f": -40, "fore_f": 50, **legs}, offset=(0.0, -0.06))
    rig.pose(77, {"spine": 18, "head": -12, "arm_n": 30, "fore_n": 10, "arm_f": -40, "fore_f": 40, **legs}, offset=(0.05, -0.07))
    # 弾かれる(81・83、繰り返さない): 硬い敵に当たってのけぞり、後ろへ下がる
    rig.pose(81, {"spine": -22, "head": 14, "arm_n": 70, "fore_n": 40, "arm_f": 100, "fore_f": 30,
                  "thigh_n": 35, "shin_n": -15, "thigh_f": -10, "shin_f": -30}, offset=(-0.06, 0))
    rig.pose(83, {"spine": -30, "head": 18, "arm_n": 120, "fore_n": 30, "arm_f": 150, "fore_f": 20,
                  "thigh_n": 50, "shin_n": -40, "thigh_f": 5, "shin_f": -50}, offset=(-0.12, 0.04))

    return {
        "size_px": (256, 256),
        "center_m": (0.0, 1.12),  # 画の中心。足元(0, 0)は下から 16 px ほど
        "pivot_m": (0.0, 0.0),
        "animations": {
            "run": {"start": 1, "end": 16, "step": 2, "loop": True, "marks": {"step": [1, 9]}},
            "swing": {"start": 21, "end": 44, "step": 2, "loop": True},
            "stand": {"start": 51, "end": 51, "step": 2, "loop": True},
            "jump": {"start": 61, "end": 63, "step": 2, "loop": False},
            "slash": {"start": SLASH[0], "end": SLASH[1], "step": 2, "loop": False, "marks": {"hit": 75}},
            "bounce": {"start": 81, "end": 83, "step": 2, "loop": False},
        },
    }
