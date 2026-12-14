# ボス boss_3「歯車の番人」(区域 3)の形と動き。体 300×300 px の大歯車(半径 3.0 m、歯 12 枚)、体の真ん中が原点で pivot (0, 0)。
# 縁の歯の先 3 か所に杭の台、真ん中に核の受け口。杭と核そのもの・歯車の回転は画面が描く(絵では外周を回さない)。
# 動き: idle(中の小さな歯車が回る)・tele(輻の灯りが予兆の色)・attack(灯りが攻撃の色)・stagger(煙)・down(歯が欠けた姿)。
import math

from palette import PALETTE as P
from _parts import B_ANIMS, B_DOWN, B_STAG, dark, lamp3, mount, px, smoke, socket

R_BODY, R_TIP = 2.4, 3.0


def _small_gear(kit, name, at, r, parent):
    g = kit.empty(name, (at[0], -0.36, at[1]), parent)
    kit.shape("cyl", name + "_disc", (r, 0.12), (0, 0, 0), P["boss_trim"], parent=g, rot=(90, 0, 0))
    for i in range(8):
        a = math.radians(45 * i)
        kit.shape("block", f"{name}_t{i}", (0.16, 0.12, 0.16), ((r + 0.06) * math.cos(a), 0, (r + 0.06) * math.sin(a)),
                  P["boss_trim"], parent=g, rot=(0, -45 * i, 0))
    kit.shape("cyl", name + "_hub", (r * 0.35, 0.16), (0, -0.04, 0), P["mount_dark"], parent=g, rot=(90, 0, 0))
    return g


def build(kit):
    s = kit.shape
    root = kit.empty("boss_3")
    body = P["boss_gear"]
    s("cyl", "disc", (R_BODY, 0.7), (0, 0.15, 0), body, parent=root, rot=(90, 0, 0))
    for i in range(12):
        a = 30 * i
        r = (R_BODY + R_TIP) / 2 - 0.02
        tooth = s("block", f"tooth{i}", (0.66, 0.62, 0.74), (r * math.cos(math.radians(a)), 0.15, r * math.sin(math.radians(a))),
                  body, parent=root, rot=(0, -a, 0))
        if i == 4:  # 壊れた姿では 1 枚欠ける(杭の無い歯)
            kit.show(tooth, [(1, 50)])
    s("ring", "rim", (R_BODY - 0.2, 0.12), (0, -0.22, 0), dark(body, 0.75), parent=root)
    # 輻 6 本と、その間の灯り
    for i in range(6):
        a = 60 * i + 30
        c = (1.45 * math.cos(math.radians(a)), 1.45 * math.sin(math.radians(a)))
        s("block", f"spoke{i}", (1.5, 0.2, 0.36), (c[0], -0.24, c[1]), dark(body, 1.2), parent=root, rot=(0, -a, 0))
        b = (1.55 * math.cos(math.radians(a + 30)), 1.55 * math.sin(math.radians(a + 30)))
        lamp3(kit, f"lamp{i}", "ball", (0.27, 0.1, 0.27), (b[0], -0.28, b[1]), root)
    # 中の小さな歯車 2 つ(idle で回る)
    gears = [_small_gear(kit, "cog0", (-1.73, 1.0), 0.3, root), _small_gear(kit, "cog1", (1.73, -1.0), 0.26, root)]
    # 杭の台(歯の先)と核の受け口
    for i, (ax, ay) in enumerate(((0, -150), (130, 75), (-130, 75))):
        mount(kit, f"mount{i}", px(ax, ay), root, y=-0.3)
    s("cyl", "hub", (1.2, 0.3), (0, -0.2, 0), dark(body, 0.85), parent=root, rot=(90, 0, 0))
    socket(kit, "core", px(0, 0), 40, root, y=-0.45)

    for f, a in ((1, 0), (9, 45), (21, 0), (25, 45), (31, 0), (35, 90), (41, 0), (45, 45)):
        for k, g in enumerate(gears):
            kit.key(g, f, rot=(0, a if k else -a, 0))
    for g in gears:
        kit.linear(g)
    sms = [smoke(kit, f"smoke{i}", at, root, [B_STAG, B_DOWN]) for i, at in enumerate(((-1.6, -0.6), (0.9, 1.6)))]
    for f, k in ((41, 1.0), (43, 1.3), (45, 1.0), (51, 1.5)):
        for sm in sms:
            kit.key(sm, f, scale=(k, k, k))
    for i, (x, z, r) in enumerate(((0.6, 0.9, 30), (-0.9, -1.2, -20))):
        c = s("block", f"crack{i}", (0.07, 0.1, 1.0), (x, -0.35, z), P["line"], parent=root, line=None, rot=(0, r, 0))
        kit.show(c, [B_DOWN])

    return {"size_px": (688, 688), "center_m": (0.0, 0.0), "pivot_m": (0.0, 0.0), "animations": B_ANIMS}
