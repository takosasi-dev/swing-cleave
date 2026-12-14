# ボス boss_2「吊り鐘」(区域 2)の形と動き。体 220×200 px(4.4×4.0 m)の鐘(上が細く下が広い)、体の真ん中が原点で pivot (0, 0)。
# 上の横木の両端に杭 2 本の台、鐘の口に核の受け口。杭と核そのもの・振り子の傾きは画面が描く。鐘の体は動かさない。
# 動き: idle(房が揺れる)・tele(帯の紋が予兆の色)・attack(紋が攻撃の色)・stagger(煙とひび)・down(横木が折れた姿)。
from palette import PALETTE as P
from _parts import B_ANIMS, B_DOWN, B_STAG, dark, lamp3, mount, px, smoke, socket, strut

# 鐘の右半分の輪郭 (半幅, z)。左は鏡に写す
PROFILE = [(0.78, 2.0), (1.0, 1.7), (1.12, 1.1), (1.3, 0.3), (1.58, -0.6), (1.92, -1.4), (2.2, -1.85), (2.2, -2.0)]


def build(kit):
    s = kit.shape
    root = kit.empty("boss_2")
    pts = [(x, z) for x, z in PROFILE] + [(-x, z) for x, z in reversed(PROFILE)]
    pts = list(reversed(pts))  # 左回り
    s("poly", "bell", (pts, 1.2), (0, 0.1, 0), P["boss_bell"], parent=root)
    s("poly", "bell_shade", ([(x * 0.55, z) for x, z in pts if z < 1.95], 0.1), (-0.5, -0.52, 0), dark(P["boss_bell"], 0.86),
      parent=root, line=None)
    # 帯(上・中・口の縁)
    for i, (z, hw, h) in enumerate(((1.55, 1.04, 0.18), (-1.9, 2.24, 0.24))):
        s("block", f"band{i}", (hw * 2, 0.2, h), (0, -0.52, z), P["boss_trim"], parent=root)
    # 中の帯の紋(灯り)5 つ
    for i, x in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0)):
        lamp3(kit, f"rune{i}", "ball", (0.18, 0.08, 0.18), (x, -0.7, -0.2), root)
    lamp3(kit, "band_mid", "block", (3.0, 0.2, 0.3), (0, -0.54, -0.2), root, base=P["boss_trim"])  # 中の帯ごと光る
    # 上の冠(輪)と横木。横木の両端に杭の台
    s("ring", "crown", (0.42, 0.12), (0, 0.0, 2.3), P["boss_trim"], parent=root)
    s("box", "crown_base", (1.4, 0.8, 0.3), (0, 0.1, 2.0), dark(P["boss_bell"], 0.8), parent=root)
    anchors = [px(-110, -100), px(110, -100)]
    s("block", "yoke", (abs(anchors[0][0]) * 2 - 0.4, 0.3, 0.24), (0, 0.25, 1.8), P["mount_dark"], parent=root)
    tassels = []
    for i, at in enumerate(anchors):
        strut(kit, f"arm{i}", (at[0] * 0.55, 1.8), at, 0.1, P["boss_trim"], root, y=0.15)
        mount(kit, f"mount{i}", at, root)
        t = kit.empty(f"tassel{i}", (at[0] * 0.8, -0.3, 1.76), root)
        s("cyl", f"cord{i}", (0.025, 0.5), (0, 0, -0.25), P["hilt"], parent=t, line=None)
        s("ball", f"knot{i}", (0.1, 0.1, 0.16), (0, 0, -0.56), P["banner"], parent=t)
        tassels.append(t)
    # 口の中(暗い)と核の受け口
    s("block", "mouth", (3.6, 0.2, 0.3), (0, -0.4, -2.0), P["socket"], parent=root, line=None)
    socket(kit, "core", px(0, 110), 36, root, y=-0.7)

    for f, r in ((1, 10), (3, 0), (5, -10), (7, 0), (9, 10), (21, 18), (23, -18), (25, 18), (31, 22), (33, -22), (35, 22)):
        for i, t in enumerate(tassels):
            kit.key(t, f, rot=(0, r * (1 if i else 0.8), 0))
    # ひるみ・壊れた姿: 煙とひび
    sms = [smoke(kit, f"smoke{i}", at, root, [B_STAG, B_DOWN]) for i, at in enumerate(((-0.9, 0.9), (1.1, -0.9)))]
    for f, k in ((41, 1.0), (43, 1.3), (45, 1.0), (51, 1.5)):
        for sm in sms:
            kit.key(sm, f, scale=(k, k, k))
    for i, (x, z, r) in enumerate(((-0.4, 0.8, 20), (0.6, -1.0, -30), (-1.2, -1.2, 10))):
        c = s("block", f"crack{i}", (0.06, 0.1, 0.9), (x, -0.7, z), P["line"], parent=root, line=None, rot=(0, r, 0))
        kit.show(c, [B_STAG, B_DOWN] if i == 0 else [B_DOWN])
    for t in tassels:
        kit.key(t, 41, rot=(0, 30, 0))
        kit.key(t, 51, rot=(0, 0, 0))

    return {"size_px": (560, 640), "center_m": (0.0, 0.0), "pivot_m": (0.0, 0.0), "animations": B_ANIMS}
