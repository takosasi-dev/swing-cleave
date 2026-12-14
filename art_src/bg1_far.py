# 区域 1「杭の原」の遠い層(不透明): 夕暮れの空の帯・遠い丘 2 重・丘の上の杭の列の影。横に並べて継ぎ目がつながる(幅 24 m の周期)。
import random

from palette import PALETTE as P
from _bg import W, flat, info, ridge, sky, wrap
from _parts import mix


def build(kit):
    sk, gl, land = P["bg1_sky"], P["bg1_glow"], P["bg1_land"]
    sky(kit, [(-1, 2.4, gl), (2.4, 3.4, mix(gl, sk, 0.3)), (3.4, 4.6, mix(gl, sk, 0.6)), (4.6, 6.0, mix(gl, sk, 0.85)), (6.0, 9.5, sk)])
    ridge(kit, "hill_far", 2.5, [(1, 0.35, 0.4), (3, 0.25, 1.9), (5, 0.12, 0.2)], mix(land, gl, 0.45), 2.0)
    rnd = random.Random(11)
    for i in range(16):  # 丘の上の杭の列(細い柱と輪)
        x = i * 1.5 + rnd.uniform(-0.2, 0.2)
        h = rnd.uniform(0.5, 0.8)
        for k, xx in enumerate(wrap(x)):
            flat(kit, "block", f"pole{i}_{k}", (0.06, 0.1, h), (xx, 1.9, 2.3 + h / 2), mix(land, gl, 0.25))
            flat(kit, "ring", f"ring{i}_{k}", (0.07, 0.02), (xx, 1.85, 2.3 + h + 0.05), mix(land, gl, 0.25))
    ridge(kit, "hill_near", 1.5, [(2, 0.3, 1.1), (3, 0.2, 2.6), (7, 0.08, 0.5)], mix(land, gl, 0.15), 1.5)
    return info()
