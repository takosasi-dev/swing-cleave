# 敵 flyer(硬さ 1、宙を漂うだけ。攻撃なし)の形と動き。当たりの箱 44×36 px(0.88×0.72 m)、体の真ん中が原点で pivot (0, 0)。
# 丸い鳥の体に羽 2 枚(手前と奥)。動き: idle(羽ばたき、繰り返す)・down(羽をたたんで落ちる)。柔らかい体(羽と毛)。
from palette import PALETTE as P
from _parts import dark


def build(kit):
    s = kit.shape
    body = P["flyer"]
    root = kit.empty("flyer")
    wings = []
    for side, y, c in (("f", 0.2, 0.72), ("n", -0.2, 1.0)):
        piv = kit.empty(f"wing_{side}", (-0.04, y, 0.12), root)
        s("box", f"wing_{side}", (0.46, 0.05, 0.2), (-0.2, 0, 0.06), dark(body, c * 0.92), parent=piv, rot=(0, -10, 0))
        s("box", f"tip_{side}", (0.24, 0.04, 0.14), (-0.42, 0, 0.1), dark(P["foe_eye"], c * 0.9), parent=piv, rot=(0, -25, 0))
        wings.append(piv)
        if side == "f":  # 奥の羽の後に体を置く(手前の羽は体の前)
            s("ball", "body", (0.34, 0.3, 0.28), (0, 0, 0), body, parent=root)
            s("ball", "chest", (0.2, 0.2, 0.17), (0.14, -0.1, -0.06), dark(P["foe_eye"], 0.95), parent=root)
            s("box", "tail", (0.24, 0.12, 0.08), (-0.34, 0, 0.06), dark(body, 0.8), parent=root, rot=(0, -25, 0))
            s("cone", "beak", (0.07, 0.18, 12), (0.38, -0.04, -0.02), P["hilt"], parent=root, rot=(0, 100, 0))
            s("ball", "eye", (0.065, 0.04, 0.07), (0.2, -0.22, 0.08), P["foe_eye"], line=None, parent=root)
            s("ball", "pupil", (0.03, 0.02, 0.035), (0.235, -0.255, 0.075), P["line"], line=None, parent=root)
            s("box", "crest", (0.08, 0.08, 0.16), (0.04, 0, 0.3), dark(body, 0.8), parent=root, rot=(0, -20, 0))
            for i, x in enumerate((-0.06, 0.08)):
                s("box", f"foot{i}", (0.05, 0.06, 0.12), (x, 0.0, -0.3), P["hilt"], parent=root)

    # 羽ばたき(1〜12): 1 上・7 下・13 上。体は羽と逆に少し上下する
    for f, a, z in ((1, 26, -0.03), (4, 2, 0.0), (7, -30, 0.03), (10, 2, 0.0), (13, 26, -0.03)):
        for w in wings:
            kit.key(w, f, rot=(0, a, 0))
        kit.key(root, f, loc=(0, 0, z), rot=(0, 0, 0))
    # 落ちる(21・23): 羽をたたみ、体が前へ転がる
    for f, a, r, z in ((21, 70, 50, -0.04), (23, 80, 150, -0.12)):
        for w in wings:
            kit.key(w, f, rot=(0, a, 0))
        kit.key(root, f, loc=(0, 0, z), rot=(0, r, 0))

    return {
        "size_px": (192, 192),
        "center_m": (0.0, 0.0),
        "pivot_m": (0.0, 0.0),
        "animations": {
            "idle": {"start": 1, "end": 12, "step": 2, "loop": True},
            "down": {"start": 21, "end": 23, "step": 2, "loop": False},
        },
    }
