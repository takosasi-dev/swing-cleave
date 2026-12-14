# 区域 4「空の城」の中景(透明の地): 3 m(300 px)おきに浮かぶ折れた柱(速さの目安)と、下の雲のかたまり。継ぎ目がつながる。
import random

from palette import PALETTE as P
from _bg import W, flat, info, wrap
from _parts import mix


def build(kit):
    tower, cloud, gl = P["bg4_tower"], P["bg4_cloud"], P["bg4_glow"]
    rim = mix(tower, gl, 0.7)
    rnd = random.Random(42)
    for i in range(8):
        x = 1.5 + i * 3.0
        z = rnd.uniform(1.6, 3.4)
        h = rnd.uniform(1.6, 2.8)
        tilt = rnd.uniform(-8, 8)
        for k, xx in enumerate(wrap(x)):
            flat(kit, "block", f"col{i}_{k}", (0.46, 0.2, h), (xx, 0.0, z + h / 2), tower, line=rim, rot=(0, tilt, 0))
            flat(kit, "block", f"cap{i}_{k}", (0.7, 0.25, 0.18), (xx + 0.017 * tilt * h / 2, -0.03, z + h), tower, line=rim, rot=(0, tilt, 0))
            flat(kit, "block", f"foot{i}_{k}", (0.64, 0.25, 0.16), (xx - 0.017 * tilt * h / 2, -0.03, z), tower, line=rim, rot=(0, tilt, 0))
            bx = xx - 0.017 * tilt * h / 2
            for j, (dx, dz, r) in enumerate(((0, -0.2, 0.42), (0.25, -0.12, 0.26), (-0.22, -0.14, 0.24))):  # 柱の根の浮き岩
                flat(kit, "ball", f"rock{i}_{k}_{j}", (r, 0.2, r * 0.6), (bx + dx, 0.02 + 0.01 * j, z + dz), mix(tower, cloud, 0.3), line=rim)
    puffs = [(rnd.uniform(0, W), rnd.uniform(0.3, 1.0), rnd.uniform(0.4, 0.8)) for _ in range(26)]
    for i, (x, z, r) in enumerate(puffs):  # 雲のかたまり
        for k, xx in enumerate(wrap(x, r + 0.2)):
            kit.shape("ball", f"puff{i}_{k}", (r * 1.4, 0.3, r), (xx, -0.2 - 0.001 * i, z), mix(cloud, tower, 0.35), line=None, steps=(1, 1, 1))
    return info()
