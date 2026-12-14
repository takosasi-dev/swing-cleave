# 区域 4「空の城」の遠い層(不透明): 雲の上の夕闇の空・鈍い月・遠い城の塔の影・雲の海。横に並べて継ぎ目がつながる(幅 24 m の周期)。
import random

from palette import PALETTE as P
from _bg import W, flat, info, ridge, sky, wrap
from _parts import mix


def build(kit):
    sk, gl, cloud, tower = P["bg4_sky"], P["bg4_glow"], P["bg4_cloud"], P["bg4_tower"]
    sky(kit, [(-1, 2.6, gl), (2.6, 3.8, mix(gl, sk, 0.35)), (3.8, 5.2, mix(gl, sk, 0.7)), (5.2, 9.5, sk)])
    for k, xx in enumerate(wrap(17.0)):  # 月
        flat(kit, "cyl", f"moon{k}", (0.7, 0.1), (xx, 2.9, 6.2), mix(gl, cloud, 0.6), rot=(90, 0, 0))
    rnd = random.Random(41)
    col = mix(tower, gl, 0.45)
    for n, x in enumerate((3.0, 11.5, 20.0)):  # 遠い城(塔の群れ)
        towers = [(rnd.uniform(-1.2, 1.2), rnd.uniform(1.4, 3.0), rnd.uniform(0.35, 0.6)) for _ in range(4)]
        for k, xx in enumerate(wrap(x, 3.0)):
            flat(kit, "block", f"base{n}_{k}", (2.8, 0.1, 1.0), (xx, 2.5, 2.4), col)
            for j, (dx, h, w) in enumerate(towers):
                flat(kit, "block", f"t{n}_{k}_{j}", (w, 0.1, h), (xx + dx, 2.45, 2.4 + h / 2), col)
                flat(kit, "cone", f"r{n}_{k}_{j}", (w * 0.75, 0.7, 4), (xx + dx, 2.45, 2.4 + h + 0.3), col, rot=(0, 0, 45))
    ridge(kit, "clouds_far", 2.4, [(4, 0.2, 0.0), (9, 0.15, 1.0), (17, 0.1, 2.0)], mix(cloud, gl, 0.35), 2.0)
    ridge(kit, "clouds_near", 1.4, [(3, 0.25, 0.7), (11, 0.18, 1.7), (19, 0.1, 0.3)], mix(cloud, sk, 0.3), 1.8)
    return info()
