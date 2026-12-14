# 背景 8 枚が共に使う部品: 横につながる帯(幅 W m の周期)・空の帯・周期の稜線・端にかかる物の複製。render.py の一覧からは外れる。
# 背景は等倍(scale 1.0)で使う。2400×800 px = 24×8 m(描きの 1 m = 100 px)。光る色(影なし)で塗り、明るさを色の表で決める。
import math

from _parts import GLOW

W, H = 24.0, 8.0
SIZE = (2400, 800)


def wrap(x, margin=3.0):
    """端にかかる物は 1 周ずれた所にも置く(横に並べた時に継ぎ目がつながる)。"""
    return [x] + ([x + W] if x < margin else []) + ([x - W] if x > W - margin else [])


def flat(kit, kind, name, size, loc, col, line=None, rot=(0, 0, 0)):
    return kit.shape(kind, name, size, loc, col, line=line, rot=rot, steps=GLOW)


def sky(kit, bands, y=3.0):
    """bands: [(下の z, 上の z, 色), ...]。横いっぱいの帯を重ねる(キャンバスより広く作り、どこも不透明)。"""
    for i, (z0, z1, col) in enumerate(bands):
        flat(kit, "block", f"sky{i}", (W + 6, 0.1, z1 - z0), (W / 2, y + 0.01 * i, (z0 + z1) / 2), col)


def ridge(kit, name, base, waves, col, y, line=None, bottom=-1.0):
    """周期の稜線(高さ = base + Σ a·sin(2π k x / W + φ)、k は整数なので x と x+W で同じ高さ)の下を埋めた影絵。"""
    def h(x):
        return base + sum(a * math.sin(2 * math.pi * k * x / W + p) for k, a, p in waves)
    xs = [-1.0 + i * 0.25 for i in range(int((W + 2) / 0.25) + 1)]
    pts = [(-1.0, bottom)] + [(x, h(x)) for x in xs] + [(W + 1.0, bottom)]
    return kit.shape("poly", name, (list(reversed(pts)), 0.1), (0, y, 0), col, line=line, steps=GLOW)


def info():
    return {
        "size_px": SIZE,
        "center_m": (W / 2, H / 2),
        "pivot_m": (0.0, H),  # 左上(画面は左上を起点に並べる)
        "scale": 1.0,
        "animations": {"still": {"start": 1, "end": 1, "step": 1, "loop": False}},
    }
