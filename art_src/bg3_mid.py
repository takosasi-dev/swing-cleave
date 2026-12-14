# 区域 3「歯車の工場」の中景(透明の地): 3 m(300 px)おきの縦の配管(継ぎ手つき、速さの目安)・上を渡る横の管・管に付いた歯車。継ぎ目がつながる。
import math

from palette import PALETTE as P
from _bg import W, flat, info, wrap
from _parts import mix


def build(kit):
    pipe, iron = P["bg3_pipe"], P["bg3_iron"]
    rim = mix(iron, P["bg3_light"], 0.5)
    for i in range(8):
        x = 1.5 + i * 3.0
        r = 0.2 + 0.06 * (i % 3)
        for k, xx in enumerate(wrap(x)):
            flat(kit, "cyl", f"pipe{i}_{k}", (r, 9.0), (xx, 0.0, 3.5), pipe, line=rim)
            for j, z in enumerate((1.0, 3.2, 5.4)):
                flat(kit, "cyl", f"flange{i}_{k}_{j}", (r + 0.07, 0.14), (xx, -0.05, z + 0.3 * (i % 2)), mix(pipe, iron, 0.6), line=rim)
    flat(kit, "cyl", "beam_pipe", (0.18, W + 6), (W / 2, 0.1, 6.9), pipe, line=rim, rot=(0, 90, 0))
    for i in range(12):  # 横の管の継ぎ手(2 m おき)
        for k, xx in enumerate(wrap(i * 2.0, 0.3)):
            flat(kit, "cyl", f"bflange{i}_{k}", (0.25, 0.12), (xx, 0.05, 6.9), mix(pipe, iron, 0.6), line=rim, rot=(0, 90, 0))
    for n, (x, z, r) in enumerate(((7.5, 4.3, 0.7), (16.5, 2.4, 0.9))):  # 管に付いた歯車
        for k, xx in enumerate(wrap(x, r + 0.3)):
            flat(kit, "ring", f"cog{n}_{k}", (r * 0.8, r * 0.16), (xx, -0.2, z), mix(pipe, iron, 0.5), line=rim)
            for t in range(10):
                a = 2 * math.pi * t / 10
                flat(kit, "block", f"cog{n}_{k}_t{t}", (r * 0.28, 0.1, r * 0.24), (xx + r * math.cos(a), -0.2, z + r * math.sin(a)),
                     mix(pipe, iron, 0.5), line=rim, rot=(0, -math.degrees(a), 0))
            flat(kit, "cyl", f"cog{n}_{k}_hub", (r * 0.25, 0.1), (xx, -0.25, z), rim, rot=(90, 0, 0))
    return info()
