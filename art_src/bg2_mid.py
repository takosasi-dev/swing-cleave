# 区域 2「風の谷」の中景(透明の地): 3 m(300 px)おきの尖った岩の柱(速さの目安)と、手前を流れる風の筋。継ぎ目がつながる。
import random

from palette import PALETTE as P
from _bg import W, flat, info, wrap
from _parts import mix


def build(kit):
    rock, fog, wind = P["bg2_rock"], P["bg2_fog"], P["bg2_wind"]
    body, rim = mix(rock, P["bg2_sky"], 0.4), mix(rock, fog, 0.6)
    rnd = random.Random(22)
    for i in range(8):
        x = 1.5 + i * 3.0
        h = rnd.uniform(2.6, 4.6)
        w = rnd.uniform(0.7, 1.1)
        lean = rnd.uniform(-0.25, 0.25)
        pts = [(-w / 2, -0.5), (w / 2, -0.5), (w * 0.3, h * 0.55), (w * 0.12 + lean, h), (-w * 0.2 + lean * 0.6, h * 0.7), (-w * 0.4, h * 0.3)]
        ledge = rnd.uniform(0.3, 0.6) * h
        for k, xx in enumerate(wrap(x)):
            kit.shape("poly", f"spire{i}_{k}", (list(reversed(pts)), 0.2), (xx, 0.0, 0.0), body, line=rim, steps=(1, 1, 1))
            flat(kit, "block", f"ledge{i}_{k}", (w * 0.9, 0.2, 0.08), (xx, -0.12, ledge), rim)
    for i in range(14):  # 風の筋(前を流れる)
        x, z, ln = rnd.uniform(0, W), rnd.uniform(1.0, 6.5), rnd.uniform(1.2, 3.0)
        for k, xx in enumerate(wrap(x, ln)):
            flat(kit, "block", f"wind{i}_{k}", (ln, 0.1, 0.04), (xx, -0.4, z), mix(wind, fog, 0.3))
            flat(kit, "block", f"wind{i}_{k}b", (ln * 0.5, 0.1, 0.03), (xx + ln * 0.3, -0.4, z - 0.12), mix(wind, fog, 0.5))
    return info()
