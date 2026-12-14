# 区域 2「風の谷」の遠い層(不透明): 灰青の空・切り立つ谷の峰 2 重・間に溜まる霧の帯・風の筋。横に並べて継ぎ目がつながる(幅 24 m の周期)。
import random

from palette import PALETTE as P
from _bg import W, flat, info, ridge, sky, wrap
from _parts import mix


def build(kit):
    sk, fog, rock, wind = P["bg2_sky"], P["bg2_fog"], P["bg2_rock"], P["bg2_wind"]
    sky(kit, [(-1, 3.0, mix(fog, sk, 0.2)), (3.0, 4.2, mix(fog, sk, 0.5)), (4.2, 5.6, mix(fog, sk, 0.75)), (5.6, 9.5, sk)])
    rnd = random.Random(21)
    for i in range(10):  # 空の風の筋
        x, z, ln = rnd.uniform(0, W), rnd.uniform(5.0, 7.6), rnd.uniform(1.5, 3.5)
        for k, xx in enumerate(wrap(x, ln)):
            flat(kit, "block", f"streak{i}_{k}", (ln, 0.1, 0.035), (xx, 2.9, z), mix(fog, sk, 0.45))
    ridge(kit, "peaks_far", 4.4, [(2, 1.2, 0.3), (5, 0.6, 1.4), (9, 0.3, 2.2), (13, 0.15, 0.7)], mix(rock, fog, 0.55), 2.5)
    flat(kit, "block", "fog", (W + 6, 0.1, 0.9), (W / 2, 2.2, 2.7), mix(fog, sk, 0.1))
    ridge(kit, "peaks_near", 2.6, [(3, 0.9, 1.0), (4, 0.5, 2.8), (11, 0.22, 0.4)], mix(rock, fog, 0.25), 2.0)
    flat(kit, "block", "fog_low", (W + 6, 0.1, 0.6), (W / 2, 1.8, 1.1), mix(fog, rock, 0.35))
    ridge(kit, "floor", 0.9, [(2, 0.3, 0.6), (7, 0.15, 1.6)], mix(rock, sk, 0.3), 1.6)
    return info()
