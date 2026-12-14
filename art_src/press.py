# 動く壁 press(区域 3・4 で天井から下りてくる板)の形。画面でちょうど 120×300 px(描きは 240×600)、pivot は真ん中。idle 1 コマ。
# 工場の鉄の板に、上下の縁の黄と黒の注意の縞。板はキャンバスより大きく作り、当たりと同じ長方形を全部不透明で埋める。
# 上へ伸びる棒は画面が描く。
from palette import PALETTE as P
from _parts import dark

W, H = 2.4, 6.0
BAND = 0.42  # 縞の帯の高さ


def _stripes(kit, name, zc):
    s = kit.shape
    s("block", name, (W + 0.4, 0.1, BAND), (0, -0.26, zc), P["hazard"], line=None)
    zb, zt = zc - BAND / 2, zc + BAND / 2
    for i in range(-5, 6):
        x0 = i * 0.46
        pts = [(x0, zb), (x0 + 0.23, zb), (x0 + 0.23 + BAND, zt), (x0 + BAND, zt)]
        s("poly", f"{name}_s{i}", (pts, 0.06), (0, -0.33, 0), P["hazard_dark"], line=None)
    for z in (zb, zt):
        s("block", f"{name}_edge{z:.2f}", (W + 0.4, 0.12, 0.05), (0, -0.36, z), P["line"], line=None)


def build(kit):
    s = kit.shape
    s("block", "plate", (W + 0.6, 0.4, H + 0.6), (0, 0, 0), P["steel"], line=None)
    # 縁の暗い枠(キャンバスの内側)と、縦の補強・横の継ぎ目・鋲
    for x in (-W / 2 + 0.07, W / 2 - 0.07):
        s("block", f"rail{x:.2f}", (0.14, 0.1, H + 0.6), (x, -0.22, 0), P["steel_dark"], line=None)
    for x in (-0.6, 0.6):
        s("box", f"rib{x:.1f}", (0.22, 0.18, H - 1.5), (x, -0.22, 0), dark(P["steel"], 1.12))
    for z in (-1.0, 1.0):
        s("block", f"seam{z:.0f}", (W - 0.3, 0.1, 0.05), (0, -0.23, z), P["steel_dark"], line=None)
    for x in (-0.95, 0.0, 0.95):
        for z in (-2.2, -1.3, -0.7, 0.7, 1.3, 2.2):
            s("ball", f"rivet{x:.1f}_{z:.1f}", (0.05, 0.04, 0.05), (x, -0.25, z), P["rivet"], line=dark(P["steel"], 0.6))
    _stripes(kit, "band_lo", -H / 2 + BAND / 2 + 0.02)
    _stripes(kit, "band_hi", H / 2 - BAND / 2 - 0.02)
    return {
        "size_px": (240, 600),
        "center_m": (0.0, 0.0),
        "pivot_m": (0.0, 0.0),
        "animations": {"idle": {"start": 1, "end": 1, "step": 1, "loop": True}},
    }
