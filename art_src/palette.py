# TetherBlade の色の表(Blender の台本が使う)。ui/kit.gd の PALETTE と同じ値を持つ(共通 §5.2)。変えたら両方を直す。
# 写し元: knock-chain の art_src/palette.py(コミット 242bcba)の形。色はこのゲームの物。
PALETTE = {
    "skin": "#F2C29B",
    "hair": "#2B2238",
    "coat": "#1F9E98",  # 自分の主の色
    "scarf": "#E8433A",  # 後ろへなびく。進む向きが見える
    "pants": "#2A3550",
    "gear": "#B8C0CC",  # 腕のワイヤーの射出器
    "sheath": "#3A2E2A",
    "hilt": "#D9A441",
    "shoe": "#262230",
    "line": "#1A1420",  # 輪郭
    "eye": "#1A1420",
    # Phase 5: 刀(振る時に手に持つ)
    "blade": "#DDE6F0",
    # Phase 5: 敵 6 種の主の色(ui/kit.gd の ENEMY と同じ)と、敵の共通の色
    "grunt": "#C9824A",
    "flyer": "#8FD16A",
    "guard": "#7A8CC4",
    "gunner": "#C46AB6",
    "brute": "#B5483C",
    "spiker": "#D8C24A",
    "tele": "#FFE27A",  # 予兆(ui/kit.gd の TELEGRAPH と同じ)。攻撃する部分が光る
    "foe_dark": "#3B3042",  # 敵の帯・ズボン・口
    "foe_eye": "#FFF2D6",
    "armor": "#AEB6C6",  # 硬い敵の金属の板
    "armor_dark": "#5C6476",
    "rivet": "#E2E6EE",
    "shield": "#C9D3F0",  # guard の大盾(ui/kit.gd の SHIELD と同じ)
    # Phase 5: ボス 4 体(主の色は ui/kit.gd の BOSS_BODY の系統)・受け口・杭の台・攻撃の光
    "boss": "#6C5A86",
    "boss_stone": "#58496E",
    "boss_trim": "#A99CC2",
    "boss_bell": "#80648A",
    "boss_gear": "#5E5F8C",
    "boss_roof": "#45385F",
    "socket": "#2A2236",
    "mount": "#C8C0DA",
    "mount_dark": "#4E4462",
    "fire": "#FF6A3D",  # 攻撃の最中に光る(予兆の色と見分ける)
    "smoke": "#6E6878",
    "banner": "#C8465A",
    # Phase 5: 杭(ui/kit.gd の ANCHOR と同じ)と動く壁
    "anchor": "#E8E0F0",
    "steel": "#6E7486",
    "steel_dark": "#454A5A",
    "hazard": "#E8B830",
    "hazard_dark": "#1E1A22",
    # Phase 5: 背景(区域ごと 4 色。床 #3A3346(V 0.27)より暗く、彩度を下げる。HSV の V で 0.24 以下)
    "bg1_sky": "#141A28",  # 区域 1「杭の原」
    "bg1_glow": "#252C3C",
    "bg1_land": "#1C2A2A",
    "bg1_post": "#121A1E",
    "bg2_sky": "#151C24",  # 区域 2「風の谷」
    "bg2_fog": "#2A353A",
    "bg2_rock": "#1E2428",
    "bg2_wind": "#2C363C",
    "bg3_wall": "#1E1A1C",  # 区域 3「歯車の工場」
    "bg3_light": "#33292A",
    "bg3_iron": "#28232A",
    "bg3_pipe": "#18161A",
    "bg4_sky": "#171428",  # 区域 4「空の城」
    "bg4_glow": "#282239",
    "bg4_cloud": "#2A2A3C",
    "bg4_tower": "#1A1828",
}
