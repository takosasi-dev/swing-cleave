# ボス boss_4「空の城主」(区域 4)の形と動き。体 340×170 px(6.8×3.4 m)の空に浮く城、体の真ん中が原点で pivot (0, 0)。
# 左右の塔と真ん中の尖塔の先に杭 3 本の台、下の浮き岩に核の受け口。杭と核そのもの・傾きは画面が描く。城の体は動かさない。
# 動き: idle(旗と雲が揺れる)・tele(窓が予兆の色)・attack(窓が攻撃の色)・stagger(煙)・down(塔が折れた姿)。
from palette import PALETTE as P
from _parts import B_ANIMS, B_DOWN, B_STAG, dark, lamp3, mount, px, smoke, socket, strut

HW, HH = 3.4, 1.7


def build(kit):
    s = kit.shape
    root = kit.empty("boss_4")
    body = P["boss"]
    # 浮き岩(下)と城壁
    rock = [(-2.8, -1.4), (2.8, -1.4), (1.8, -2.2), (0.9, -3.15), (-0.9, -3.15), (-1.9, -2.3)]
    s("poly", "rock", (list(reversed(rock)), 1.4), (0, 0.4, 0), P["boss_stone"], parent=root)
    s("box", "wall", (HW * 2 - 1.2, 1.0, 2.0), (0, 0.2, -0.5), body, parent=root)
    for i in range(9):
        x = -2.5 + i * 0.625
        s("box", f"merlon{i}", (0.36, 0.8, 0.36), (x, 0.2, 0.6), P["boss_trim"], parent=root)
    s("block", "gate", (0.9, 0.2, 1.0), (0, -0.32, -1.0), P["socket"], parent=root)
    # 塔 2 本(左右)と真ん中の館・尖塔
    towers = {}
    for i, x in enumerate((-2.9, 2.9)):
        t = kit.empty(f"tower{i}", (x, 0, 0), root)
        s("box", f"tower{i}", (1.0, 1.0, 3.3), (0, 0.1, -0.15), dark(body, 1.08), parent=t)
        s("cone", f"roof{i}", (0.74, 1.0, 24), (0, 0.1, 1.85), P["boss_roof"], parent=t)
        lamp3(kit, f"twin{i}", "box", (0.3, 0.2, 0.46), (0, -0.46, 0.6), t)
        lamp3(kit, f"twin{i}b", "box", (0.3, 0.2, 0.46), (0, -0.46, -0.5), t)
        towers[i] = t
    s("box", "keep", (2.0, 1.0, 2.0), (0, 0.25, 0.7), dark(body, 1.15), parent=root)
    s("cone", "keep_roof", (1.2, 1.0, 4), (0, 0.25, 2.1), P["boss_roof"], parent=root, rot=(0, 0, 45))
    for i, x in enumerate((-0.5, 0.5)):
        lamp3(kit, f"kwin{i}", "box", (0.34, 0.2, 0.56), (x, -0.32, 0.7), root)
    for i, x in enumerate((-1.6, 1.6)):
        lamp3(kit, f"wwin{i}", "box", (0.32, 0.2, 0.4), (x, -0.36, -0.4), root)
    # 杭の台: 左右は塔の屋根の先から外へ、真ん中は尖塔の先
    for i, (ax, ay) in enumerate(((-170, -110), (0, -130), (170, -110))):
        at = px(ax, ay)
        base = (at[0] * 0.85, 2.0) if ax else (0, 2.2)
        strut(kit, f"arm{i}", base, at, 0.09, P["boss_trim"], root, y=0.0)
        mount(kit, f"mount{i}", at, root, y=-0.1)
    # 旗(左右の塔)
    flags = []
    for i, x in enumerate((-2.9, 2.9)):
        f = kit.empty(f"flag{i}", (x, 0.3, 2.3), root)
        s("box", f"flag{i}", (0.55, 0.04, 0.26), (0.3 if x < 0 else -0.3, 0, 0), P["banner"], parent=f)
        flags.append(f)
    # 岩に埋めた核の受け口
    socket(kit, "core", px(0, 120), 36, root, y=-0.6)
    # 雲(岩のまわり、idle で少し流れる)
    clouds = []
    for i, (x, z) in enumerate(((-2.6, -1.9), (2.4, -2.1))):
        c = kit.empty(f"cloud{i}", (x, -0.9, z), root)
        for j, (dx, dz, r) in enumerate(((0, 0, 0.36), (0.36, 0.06, 0.28), (-0.34, 0.04, 0.26))):
            s("ball", f"cloud{i}_{j}", (r, r * 0.8, r * 0.8), (dx, -0.02 * j, dz), P["mount"], parent=c, line=dark(P["mount"], 0.7))
        clouds.append(c)

    for f, r, dx in ((1, 0, 0), (3, 10, 0.06), (5, 0, 0.1), (7, -10, 0.06), (9, 0, 0)):
        for k, fl in enumerate(flags):
            kit.key(fl, f, rot=(0, r if k else -r, 0))
        for k, c in enumerate(clouds):
            base = c.location.copy()
            kit.key(c, f, loc=((-2.6 if k == 0 else 2.4) + (dx if k else -dx), -0.9, base[2]))
    # ひるみ・壊れた姿: 煙、右の塔が傾いて折れる
    sms = [smoke(kit, f"smoke{i}", at, root, [B_STAG, B_DOWN]) for i, at in enumerate(((-1.4, 1.2), (1.5, 0.2)))]
    for f, k in ((41, 1.0), (43, 1.3), (45, 1.0), (51, 1.5)):
        for sm in sms:
            kit.key(sm, f, scale=(k, k, k))
    kit.key(towers[1], 45, loc=(2.9, 0, 0), rot=(0, 0, 0))
    kit.key(towers[1], 51, loc=(2.8, 0, -0.45), rot=(0, -16, 0))
    for i, (x, z, r) in enumerate(((-0.8, -0.5, 25), (1.2, -1.0, -20))):
        c = s("block", f"crack{i}", (0.07, 0.1, 0.9), (x, -0.36, z), P["line"], parent=root, line=None, rot=(0, r, 0))
        kit.show(c, [B_DOWN])

    return {"size_px": (768, 688), "center_m": (0.0, 0.0), "pivot_m": (0.0, 0.0), "animations": B_ANIMS}
