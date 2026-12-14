# 敵・ボス・背景の台本が共に使う小さな部品(色を暗くする・人型の骨・予兆の色の部品の出し入れ)。render.py の一覧からは外れる(_ で始まる)。
# 共通の決まり: 右(+X)向き、カメラは -Y から見る(y が小さいほど手前)。画面の px ÷ 50 = m、画面の y(下が +)は z = −y ÷ 50。
from palette import PALETTE as P

GLOW = (1, 1, 1)  # 影の無い光る色(toon の段を全部 1)


def dark(hexcol, k=0.78):
    h = hexcol.lstrip("#")
    return "#" + "".join(f"{min(255, round(int(h[i:i + 2], 16) * k)):02X}" for i in (0, 2, 4))


def mix(a, b, t):
    ha, hb = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{round(int(ha[i:i + 2], 16) * (1 - t) + int(hb[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def px(x, y):
    """画面の px(体の真ん中から、y は下が +)→ (x, z) m。"""
    return x / 50.0, -y / 50.0


def tele_pair(kit, name, kind, size, loc, base, tele_frames, line=P["line"], rot=(0, 0, 0), parent=None):
    """普段の色の部品と、予兆の色で光る同じ形の部品を重ねて置く。光る方は tele_frames の間だけ、普段の方はそれ以外で描く。"""
    a = kit.shape(kind, name, size, loc, base, line=line, rot=rot, parent=parent)
    b = kit.shape(kind, name + "_tele", size, loc, P["tele"], line=line, rot=rot, parent=parent, steps=GLOW)
    kit.show(b, tele_frames)
    kit.show(a, _invert(tele_frames))
    return a, b


# ---------- ボス(Phase 5)。動きのコマの範囲は 4 体で同じ ----------
B_IDLE, B_TELE, B_ATTACK, B_STAG, B_DOWN = (1, 8), (21, 24), (31, 34), (41, 44), (51, 51)
B_ANIMS = {
    "idle": {"start": 1, "end": 8, "step": 2, "loop": True},
    "tele": {"start": 21, "end": 24, "step": 2, "loop": True},
    "attack": {"start": 31, "end": 34, "step": 2, "loop": True},
    "stagger": {"start": 41, "end": 44, "step": 2, "loop": True},
    "down": {"start": 51, "end": 51, "step": 2, "loop": False},
}


def strut(kit, name, a, b, r, col, parent, y=0.1):
    """a から b((x, z) m)へ伸びる丸い柱。"""
    import math
    dx, dz = b[0] - a[0], b[1] - a[1]
    return kit.shape("cyl", name, (r, math.hypot(dx, dz)), ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), col, parent=parent,
                     rot=(0, math.degrees(math.atan2(dx, dz)), 0))


def mount(kit, name, at, parent, y=0.0):
    """杭を付ける台(杭そのものは画面が真ん中に描く)。輪の座と、裏の板。y は奥行き(手前が −)。"""
    kit.shape("cyl", name + "_plate", (0.3, 0.1), (at[0], y + 0.06, at[1]), P["mount_dark"], parent=parent, rot=(90, 0, 0))
    kit.shape("ring", name + "_ring", (0.27, 0.06), (at[0], y - 0.04, at[1]), P["mount"], parent=parent)


def socket(kit, name, at, core_r_px, parent, y=0.0):
    """核の受け口(核そのものは画面が描く)。内側の半径を core_r より少し大きくした輪と、奥の暗い座。y は奥行き(手前が −)。"""
    import math
    r = core_r_px / 50.0
    kit.shape("cyl", name + "_seat", (r + 0.1, 0.12), (at[0], y + 0.08, at[1]), P["socket"], parent=parent, rot=(90, 0, 0), line=None)
    kit.shape("ring", name + "_ring", (r + 0.14, 0.1), (at[0], y - 0.02, at[1]), P["mount"], parent=parent)
    for i in range(6):
        a = math.radians(60 * i + 30)
        kit.shape("ball", f"{name}_bolt{i}", (0.05, 0.05, 0.05), (at[0] + (r + 0.14) * math.cos(a), y - 0.12, at[1] + (r + 0.14) * math.sin(a)),
                  P["rivet"], parent=parent, line=None)


def smoke(kit, name, at, parent, frames):
    """ひるみ・壊れた姿の煙(玉を 3 つ寄せた雲)。返すのは大きさを打つための親。"""
    e = kit.empty(name, (at[0], -0.9, at[1]), parent)
    for i, (dx, dz, r) in enumerate(((0, 0, 0.26), (0.24, 0.1, 0.2), (-0.2, 0.12, 0.18))):
        kit.shape("ball", f"{name}_{i}", (r, r, r), (dx, -0.02 * i, dz), P["smoke"], parent=e, line=dark(P["smoke"], 0.6))
    kit.show(e, frames)
    return e


def lamp3(kit, name, kind, size, loc, parent, rot=(0, 0, 0), line=P["line"], base=None):
    """ボスの灯り: 普段は暗い窓、予兆の間は予兆の色、攻撃の間は攻撃の色で光る(同じ形を 3 つ重ねて出し入れする)。"""
    a = kit.shape(kind, name, size, loc, base or P["socket"], parent=parent, rot=rot, line=line)
    b = kit.shape(kind, name + "_tele", size, loc, P["tele"], parent=parent, rot=rot, line=line, steps=GLOW)
    c = kit.shape(kind, name + "_fire", size, loc, P["fire"], parent=parent, rot=rot, line=line, steps=GLOW)
    kit.show(a, [B_IDLE, B_STAG, B_DOWN])
    kit.show(b, [B_TELE])
    kit.show(c, [B_ATTACK])
    return a, b, c


def _invert(frames, last=999):
    out, at = [], 1
    for a, b in sorted(frames):
        if a > at:
            out.append((at, a - 1))
        at = b + 1
    out.append((at, last))
    return out
