# 敵 guard(硬さ 2、大きな盾を前に構えて立つだけ)の形と動き。当たりの箱 48×88 px(0.96×1.76 m)、足元 z=0、pivot は箱の真ん中。
# 鎧の兵と、体の前(+X)の大盾(面が少しこちらを向く)。idle(ゆっくり息)・down(後ろへ倒れる)。盾を自分の方へ向けるのは画面(左右反転)。
from palette import PALETTE as P
from _parts import dark


def build(kit):
    s = kit.shape
    body = P["guard"]
    root = kit.empty("guard")  # 足元。倒れる時はここを回す
    upper = kit.empty("upper", (0, 0, 0), root)  # 息で上下する上半身
    # 脚(鉄の脛当て)と腰
    for side, y, c in (("f", 0.12, 0.78), ("n", -0.12, 1.0)):
        s("box", f"leg_{side}", (0.2, 0.18, 0.5), (0, y, 0.42), dark(body, c * 0.8), parent=root)
        s("box", f"greave_{side}", (0.23, 0.2, 0.34), (0.02, y - 0.02, 0.26), dark(P["armor"], c), parent=root)
        s("box", f"boot_{side}", (0.32, 0.2, 0.14), (0.06, y, 0.07), dark(P["armor_dark"], c), parent=root)
    s("box", "skirt", (0.56, 0.42, 0.3), (-0.02, 0, 0.78), dark(body, 0.85), parent=upper)
    # 胴(胸当て)・肩当て・兜(目の細い隙間と飾り)
    s("box", "torso", (0.54, 0.44, 0.62), (-0.02, 0, 1.18), body, parent=upper)
    s("box", "chest", (0.4, 0.46, 0.44), (0.06, -0.02, 1.24), P["armor"], parent=upper)
    for i, z in enumerate((1.1, 1.24, 1.38)):
        s("ball", f"rivet{i}", (0.025, 0.025, 0.025), (0.24, -0.2, z), P["rivet"], line=None, parent=upper)
    s("ball", "helm", (0.22, 0.22, 0.24), (0.02, 0, 1.66), P["armor"], parent=upper)
    s("box", "visor", (0.1, 0.38, 0.05), (0.21, -0.02, 1.66), P["line"], line=None, parent=upper)
    s("box", "plume", (0.3, 0.08, 0.1), (-0.12, 0, 1.9), body, parent=upper, rot=(0, -20, 0))
    s("ball", "pauldron_f", (0.18, 0.16, 0.15), (-0.04, 0.22, 1.44), dark(P["armor"], 0.78), parent=upper)
    s("box", "arm_f", (0.14, 0.14, 0.44), (0.1, 0.22, 1.12), dark(body, 0.78), parent=upper, rot=(0, 40, 0))
    # 大盾(体の前、面を 35 度こちらへ)と、それを持つ手前の腕
    s("ball", "pauldron_n", (0.19, 0.17, 0.16), (-0.04, -0.24, 1.44), P["armor"], parent=upper)
    s("box", "arm_n", (0.15, 0.15, 0.4), (0.12, -0.26, 1.16), body, parent=upper, rot=(0, 50, 0))
    shield = kit.empty("shield", (0.44, -0.3, 0.92), upper)
    shield.rotation_euler = (0, 0, -0.61)
    s("box", "shield", (0.1, 0.84, 1.52), (0, 0, 0), P["shield"], parent=shield)
    s("block", "shield_rim", (0.07, 0.9, 0.12), (0.04, 0, 0.72), P["armor_dark"], parent=shield, line=None)
    s("block", "shield_rim2", (0.07, 0.9, 0.12), (0.04, 0, -0.72), P["armor_dark"], parent=shield, line=None)
    s("box", "shield_band", (0.07, 0.12, 1.4), (0.05, 0, 0), body, parent=shield)
    s("ball", "shield_boss", (0.08, 0.16, 0.16), (0.08, 0, 0.12), P["armor"], parent=shield)

    # ゆっくり息(1〜16、4 コマ)
    for f, z in ((1, 0.0), (5, -0.015), (9, -0.03), (13, -0.015), (17, 0.0)):
        kit.key(upper, f, loc=(0, 0, z))
        kit.key(root, f, loc=(0, 0, 0), rot=(0, 0, 0))
    # 倒れる(21 よろける・23 仰向け)
    kit.key(upper, 21, loc=(0, 0, -0.04))
    kit.key(root, 21, loc=(0, 0, 0.0), rot=(0, -30, 0))
    kit.key(root, 23, loc=(0, 0, 0.26), rot=(0, -86, 0))

    return {
        "size_px": (320, 256),
        "center_m": (-0.55, 0.88),
        "pivot_m": (0.0, 0.88),
        "animations": {
            "idle": {"start": 1, "end": 16, "step": 4, "loop": True},
            "down": {"start": 21, "end": 23, "step": 2, "loop": False},
        },
    }
