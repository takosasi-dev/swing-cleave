# 区域 3「歯車の工場」の遠い層(不透明): 工場の奥の壁(板の継ぎ目・高窓の鈍い光)・大きな歯車 2 つの影・上の梁。継ぎ目がつながる(幅 24 m の周期)。
import math

from palette import PALETTE as P
from _bg import W, flat, info, sky, wrap
from _parts import mix


def gear(kit, name, x, z, r, col, y, teeth=12):
    flat(kit, "ring", f"{name}_rim", (r * 0.82, r * 0.14), (x, y, z), col)
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        flat(kit, "block", f"{name}_t{i}", (r * 0.26, 0.1, r * 0.24), (x + r * math.cos(a), y, z + r * math.sin(a)), col,
             rot=(0, -math.degrees(a), 0))
    for i in range(4):
        flat(kit, "block", f"{name}_s{i}", (r * 1.5, 0.1, r * 0.1), (x, y, z), col, rot=(0, 45 * i, 0))
    flat(kit, "cyl", f"{name}_hub", (r * 0.2, 0.1), (x, y - 0.05, z), col, rot=(90, 0, 0))


def build(kit):
    wall, light, iron = P["bg3_wall"], P["bg3_light"], P["bg3_iron"]
    sky(kit, [(-1, 1.6, mix(wall, iron, 0.5)), (1.6, 6.2, wall), (6.2, 9.5, mix(wall, P["bg3_pipe"], 0.5))])
    for i in range(12):  # 板の継ぎ目(2 m おき)
        for k, xx in enumerate(wrap(i * 2.0, 0.2)):
            flat(kit, "block", f"seam{i}_{k}", (0.05, 0.1, 4.6), (xx, 2.8, 3.9), mix(wall, P["bg3_pipe"], 0.6))
    for i in range(8):  # 高窓(3 m おき)
        for k, xx in enumerate(wrap(1.5 + i * 3.0)):
            flat(kit, "block", f"win{i}_{k}", (1.4, 0.1, 0.9), (xx, 2.7, 5.4), light)
            flat(kit, "block", f"winbar{i}_{k}", (0.06, 0.1, 0.9), (xx, 2.6, 5.4), wall)
            flat(kit, "block", f"winbar{i}_{k}h", (1.4, 0.1, 0.06), (xx, 2.6, 5.4), wall)
    for n, (x, z, r) in enumerate(((5.0, 3.0, 2.4), (15.5, 2.0, 1.6), (19.6, 4.2, 1.1))):
        for k, xx in enumerate(wrap(x, r + 0.5)):
            gear(kit, f"gear{n}_{k}", xx, z, r, mix(iron, wall, 0.2), 2.0 - 0.01 * n)
    flat(kit, "block", "girder", (W + 6, 0.1, 0.4), (W / 2, 1.8, 6.6), mix(iron, wall, 0.4))
    for i in range(24):  # 梁の筋交い
        flat(kit, "block", f"brace{i}", (0.06, 0.1, 0.5), (i * 1.0 + 0.5, 1.75, 6.6), mix(wall, P["bg3_pipe"], 0.4),
             rot=(0, 45 if i % 2 else -45, 0))
    return info()
