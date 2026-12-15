# 区域 1「杭の原」の中景(透明の地): 手前の草の丘と、3 m(300 px)おきの古い杭の柱(速さの目安)・草の房。継ぎ目がつながる。
import math
import random

from palette import PALETTE as P
from _bg import W, flat, info, ridge, wrap
from _parts import mix

WAVES = [(1, 0.2, 0.3), (4, 0.15, 1.2), (6, 0.08, 2.0)]
BASE = 0.85
HAZE = 0.55  # 柱の色を地平の光へ寄せる割合(大きいほど遠景に溶ける。tests/test_art.gd が遠景との明るさの差を見る)


def _h(x):
    return BASE + sum(a * math.sin(2 * math.pi * k * x / W + p) for k, a, p in WAVES)


def build(kit):
    post, land, gl = P["bg1_post"], P["bg1_land"], P["bg1_glow"]
    rim = mix(post, gl, 0.55)
    haze = mix(post, gl, HAZE)
    rnd = random.Random(12)
    for i in range(8):  # 杭の柱(遠景に溶ける色で縁を描かない。本物の杭と見分けるため。0.5.2 で窓で見て変えた)
        x = 1.5 + i * 3.0
        h = 2.4 + 0.5 * ((i * 5) % 3)
        tilt = rnd.uniform(-6, 6)
        z0 = _h(x) - 0.3
        for k, xx in enumerate(wrap(x)):
            flat(kit, "block", f"post{i}_{k}", (0.22, 0.2, h), (xx, 0.0, z0 + h / 2), haze, rot=(0, tilt, 0))
            flat(kit, "ring", f"eye{i}_{k}", (0.18, 0.05), (xx + 0.017 * tilt * h / 2, -0.05, z0 + h + 0.15), haze)
            flat(kit, "block", f"band{i}_{k}", (0.28, 0.25, 0.1), (xx + 0.017 * tilt * h * 0.2, -0.03, z0 + h * 0.7), haze,
                 rot=(0, tilt, 0))
    ridge(kit, "mound", BASE, WAVES, mix(post, land, 0.4), -0.2, line=rim)
    for i in range(40):  # 草の房(丘の上に立てる)
        x = rnd.uniform(0, W)
        lens = [rnd.uniform(0.3, 0.5) for _ in range(3)]
        for k, xx in enumerate(wrap(x, 1.0)):
            for j, ln in enumerate(lens):
                flat(kit, "cone", f"grass{i}_{k}_{j}", (0.06, ln, 4), (xx + 0.08 * (j - 1), -0.3, _h(x) + ln / 2 - 0.08),
                     mix(post, land, 0.55), rot=(0, 18 * (j - 1), 0))
    return info()
