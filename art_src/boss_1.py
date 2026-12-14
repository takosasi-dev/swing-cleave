# ボス boss_1「浮き砦」(区域 1)の形と動き。体 280×150 px(5.6×3.0 m)の箱型の砦、体の真ん中が原点で pivot (0, 0)。
# 杭 2 本の台(上の左右)と、核の受け口(下)を描く。杭と核そのもの・傾きは画面が描く。体は動かさない(受け口と台の位置がずれない)。
# 動き: idle(旗と噴射の炎が揺れる)・tele(窓が予兆の色)・attack(窓と砲口が攻撃の色)・stagger(板が外れ煙)・down(壊れた姿)。
from palette import PALETTE as P
from _parts import B_ANIMS, B_DOWN, B_STAG, dark, lamp3, mount, px, socket, strut

HW, HH = 2.8, 1.5


def build(kit):
    s = kit.shape
    root = kit.empty("boss_1")
    # 体: 石の箱・上の胸壁・帯
    s("box", "body", (HW * 2, 0.9, HH * 2 - 0.3), (0, 0.2, -0.1), P["boss"], parent=root)
    s("block", "band", (HW * 2 - 0.2, 0.2, 0.26), (0, -0.3, 0.55), P["boss_trim"], parent=root)
    s("block", "band2", (HW * 2 - 0.2, 0.2, 0.2), (0, -0.3, -1.05), dark(P["boss_trim"], 0.8), parent=root)
    for i in range(7):
        x = -HW + 0.4 + i * (HW * 2 - 0.8) / 6
        s("box", f"merlon{i}", (0.5, 0.8, 0.42), (x, 0.2, HH - 0.05), P["boss_stone"], parent=root)
    for i in range(10):  # 石の継ぎ目
        x = -HW + 0.5 + i * 0.52
        s("block", f"brick{i}", (0.04, 0.1, 0.5), (x, -0.27, -0.55 + 0.3 * (i % 2)), dark(P["boss"], 0.7), parent=root, line=None)
    # 窓(灯り)3 つと、下の砲口 2 つ
    for i, x in enumerate((-1.6, 0.0, 1.6)):
        lamp3(kit, f"win{i}", "box", (0.6, 0.2, 0.62), (x, -0.32, 0.0), root)
    for i, x in enumerate((-1.1, 1.1)):
        s("cyl", f"gun{i}", (0.22, 0.4), (x, -0.1, -1.45), dark(P["boss_trim"], 0.7), parent=root)
        lamp3(kit, f"muzzle{i}", "ball", (0.15, 0.1, 0.12), (x, -0.3, -1.62), root)
    # 下の噴射口と炎(idle で揺れる)
    flames = []
    for i, x in enumerate((-2.3, 2.3)):
        s("cyl", f"jet{i}", (0.28, 0.4), (x, 0.0, -1.6), P["boss_stone"], parent=root)
        f = s("cone", f"flame{i}", (0.22, 0.6, 16), (x, 0.05, -2.05), P["hilt"], parent=root, rot=(180, 0, 0), steps=(1, 1, 1), line=None)
        flames.append(f)
    # 旗
    flag = kit.empty("flag", (-0.2, 0.25, HH + 0.2), root)
    s("cyl", "pole", (0.04, 1.0), (0, 0, 0.5), P["mount_dark"], parent=flag)
    s("box", "banner", (0.6, 0.05, 0.34), (0.32, 0, 0.82), P["banner"], parent=flag)
    # 杭の台と柱・核の受け口
    for i, (ax, ay) in enumerate(((-150, -100), (150, -100))):
        at = px(ax, ay)
        strut(kit, f"arm{i}", (at[0] * 0.75, 1.1), at, 0.12, P["boss_trim"], root)
        mount(kit, f"mount{i}", at, root)
    cz = px(0, 110)
    s("box", "pod", (1.4, 0.7, 0.6), (0, 0.25, -1.55), P["boss_stone"], parent=root)
    socket(kit, "core", cz, 34, root)

    # 揺れ: 炎の長さ・旗
    for f, sc, r in ((1, 1.0, 0), (3, 1.25, 6), (5, 0.9, 0), (7, 1.2, -6), (9, 1.0, 0)):
        for fl in flames:
            kit.key(fl, f, scale=(1, 1, sc))
        kit.key(flag, f, rot=(0, r, 0))
    # 予兆・攻撃: 炎が強く
    for f, sc in ((21, 1.3), (23, 1.5), (31, 1.6), (33, 1.4)):
        for fl in flames:
            kit.key(fl, f, scale=(1, 1, sc))
    # ひるみ: 炎が弱く、煙、外れた板
    smoke = []
    for i, (x, z) in enumerate(((-1.8, 0.9), (1.2, 1.0), (0.4, -0.6))):
        sm = s("ball", f"smoke{i}", (0.34, 0.3, 0.3), (x, -0.6, z), P["smoke"], parent=root)
        kit.show(sm, [B_STAG, B_DOWN])
        smoke.append(sm)
    plate = s("block", "loose", (0.9, 0.12, 0.5), (1.6, -0.45, -0.6), dark(P["boss_trim"], 0.8), parent=root, rot=(0, 25, 0))
    kit.show(plate, [B_STAG, B_DOWN])
    for f, sc, k in ((41, 0.4, 1.0), (43, 0.2, 1.25), (45, 0.4, 1.0), (51, 0.001, 1.4)):
        for fl in flames:
            kit.key(fl, f, scale=(1, 1, sc))
        for sm in smoke:
            kit.key(sm, f, scale=(k, k, k))
    kit.key(flag, 41, rot=(0, -20, 0))
    kit.key(flag, 51, rot=(0, -70, 0))
    # 壊れた姿: 胸壁が落ち、ひび
    for i in (1, 4):
        crack = s("block", f"crack{i}", (0.08, 0.1, 1.2), (-1.0 + i * 0.6, -0.3, 0.1), P["line"], parent=root, line=None, rot=(0, 25 - 12 * i, 0))
        kit.show(crack, [B_DOWN])

    return {"size_px": (720, 640), "center_m": (0.0, 0.0), "pivot_m": (0.0, 0.0), "animations": B_ANIMS}
