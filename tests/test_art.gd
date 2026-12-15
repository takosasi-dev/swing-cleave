# 絵の通り道のテスト: シートの表が共通 §5.3 の形で読め、動きとコマの数・印・足元の点が合う。色の表が palette.py と同じ。
# 写し元: knock-chain の tests/test_art.gd(コミット 242bcba)。見る動きを 走る・振る にした。
extends "res://tests/suite.gd"

const Sprites := preload("res://ui/sprites.gd")
const Actor := preload("res://ui/actor.gd")
const Kit := preload("res://ui/kit.gd")


func test_player_sheet_loads() -> bool:
	var s := Sprites.load_sheet("player")
	ok(not s.is_empty(), "player のシートを読めない")
	if s.is_empty():
		return true
	var f: SpriteFrames = s["frames"]
	for anim: String in ["run", "swing"]:
		ok(f.has_animation(anim), "動き %s が無い" % anim)
		ok(f.get_frame_count(anim) >= 2, "動き %s のコマが少ない" % anim)
		eq(f.get_animation_loop(anim), true, "%s は繰り返す" % anim)
	eq(float(s["scale"]), 0.5, "2 倍で描いて半分で出す(共通 §5.2)")
	# Phase 1 で足した: 立つ(1 コマ)と跳ぶ(上り・下りの 2 コマ、画面が速さの向きでコマを選ぶ)
	eq(f.get_frame_count("stand"), 1, "立つは 1 コマ")
	eq(f.get_frame_count("jump"), 2, "跳ぶは上り・下りの 2 コマ")
	eq(f.get_animation_loop("jump"), false, "跳ぶは繰り返さない")
	return true


func test_sheet_counts_match_json() -> bool:
	var doc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/player.json"))
	var s := Sprites.load_sheet("player")
	for anim: String in doc["animations"]:
		eq(s["frames"].get_frame_count(anim), doc["animations"][anim]["frames"].size(), "%s のコマの数" % anim)
	return true


func test_run_has_step_marks() -> bool:
	var s := Sprites.load_sheet("player")
	var found := 0
	for m: Array in s["marks"]["run"]:
		if "step" in m:
			found += 1
	eq(found, 2, "走るの印 step は 2 歩で 2 コマ")
	return true


func test_actor_stands_on_pivot() -> bool:
	var s := Sprites.load_sheet("player")
	var right: AnimatedSprite2D = Actor.new()
	var left: AnimatedSprite2D = Actor.new()
	right.setup(s, "run", 1)
	left.setup(s, "run", -1)
	var p: Vector2 = s["pivots"]["run"][0]
	var w: float = s["size"]["run"][0].x
	eq(right.offset, -p, "右向きの足元")
	eq(left.offset, Vector2(-(w - p.x), -p.y), "左向きは足元の点も左右を返す")
	right.free()
	left.free()
	return true


const B := preload("res://core/balance.gd")
const ENEMY_ANIMS := {"grunt": ["idle", "tele", "attack", "rest", "down"], "flyer": ["idle", "down"], "guard": ["idle", "down"],
	"gunner": ["idle", "tele", "rest", "down"], "brute": ["idle", "tele", "attack", "rest", "down"], "spiker": ["idle", "tele", "attack", "down"]}


## Phase 5: 敵 6 種・ボス 4 体・杭・動く壁・背景 8 枚のシートがあり、core の state ごとの動きがそろう。自分に斬る・跳ね返されるがある。
func test_phase5_sheets_have_every_state() -> bool:
	for kind: String in ENEMY_ANIMS:
		var s := Sprites.load_sheet(kind)
		ok(not s.is_empty(), "%s のシート" % kind)
		for anim: String in ENEMY_ANIMS[kind]:
			ok(not s.is_empty() and s["frames"].has_animation(anim), "%s に %s" % [kind, anim])
	for a in range(1, B.AREAS + 1):
		var s := Sprites.load_sheet("boss_%d" % a)
		for anim: String in ["idle", "tele", "attack", "stagger", "down"]:
			ok(not s.is_empty() and s["frames"].has_animation(anim), "boss_%d に %s" % [a, anim])
		for layer: String in ["far", "mid"]:
			var bg := Sprites.load_sheet("bg%d_%s" % [a, layer])
			ok(not bg.is_empty() and float(bg["scale"]) == 1.0, "bg%d_%s は等倍" % [a, layer])
	for thing: String in ["anchor", "press"]:
		ok(not Sprites.load_sheet(thing).is_empty(), "%s のシート" % thing)
	var p := Sprites.load_sheet("player")
	for anim: String in ["slash", "bounce"]:
		ok(p["frames"].has_animation(anim) and not p["frames"].get_animation_loop(anim), "自分の %s(繰り返さない)" % anim)
	return true


## 絵の大きさは当たりに合わせる: 敵の待つコマの不透明な範囲が、当たりの箱 × 描きの倍率(2)の 0.75〜1.5 倍。動く壁の板は当たりの箱ちょうど。
func test_sprites_fit_hitboxes() -> bool:
	for kind: String in ENEMY_ANIMS:
		var s := Sprites.load_sheet(kind)
		var used := _used(s, "idle")
		var box := Vector2(B.ENEMY[kind]["w"], B.ENEMY[kind]["h"]) / float(s["scale"])
		var k := used / box
		ok(k.x >= 0.75 and k.x <= 1.5 and k.y >= 0.75 and k.y <= 1.5, "%s の絵 %s と当たり %s(倍率 %.2f × %.2f)" % [kind, used, box, k.x, k.y])
	var press := Sprites.load_sheet("press")
	eq(_used(press, "idle") * float(press["scale"]), B.WALL_SIZE, "動く壁の板は当たりの箱ちょうど")
	return true


func _used(s: Dictionary, anim: String) -> Vector2:
	var at: AtlasTexture = s["frames"].get_frame_texture(anim, 0)
	return Vector2(at.atlas.get_image().get_region(Rect2i(at.region)).get_used_rect().size)


func _image(thing: String) -> Image:
	var img := (load("res://assets/sprites/%s.png" % thing) as Texture2D).get_image()
	if img.is_compressed():
		img.decompress()
	return img


func test_bg1_posts_blend_and_anchor_stands_out() -> bool:
	# 区域 1 の中景の柱は遠景に溶け、本物の杭は遠景よりずっと明るい(0.5.2: 窓で見て柱の方が杭らしく見えたので柱を遠景の色へ寄せた)。
	# 柱だけが描かれている行(300〜599)で、中景の不透明な画素と同じ所の遠景の明るさの差の平均を見る
	var mid := _image("bg1_mid")
	var far := _image("bg1_far")
	var diff := 0.0
	var far_sum := 0.0
	var n := 0
	for y in range(300, 600, 3):
		for x in range(0, mid.get_width(), 3):
			var c := mid.get_pixel(x, y)
			if c.a > 0.5:
				diff += absf(c.get_luminance() - far.get_pixel(x, y).get_luminance())
				far_sum += far.get_pixel(x, y).get_luminance()
				n += 1
	ok(n > 1000, "柱の画素 %d" % n)
	ok(diff / n < 0.025, "中景の柱と遠景の明るさの差 %.3f(0.5.1 は 0.047)" % (diff / n))
	var anchor := _image("anchor")
	var top := 0.0
	for y in anchor.get_height():
		for x in anchor.get_width():
			var c := anchor.get_pixel(x, y)
			if c.a > 0.5:
				top = maxf(top, c.get_luminance())
	ok(top - far_sum / n > 0.5, "杭は遠景より明るい: 杭 %.2f・遠景 %.2f" % [top, far_sum / n])
	return true


func test_palette_matches_art_src() -> bool:
	var text := FileAccess.get_file_as_string("res://art_src/palette.py")
	ok(not text.is_empty(), "art_src/palette.py を読めない")
	var re := RegEx.create_from_string("\"(\\w+)\":\\s*\"(#[0-9A-Fa-f]{6})\"")
	var py := {}
	for m in re.search_all(text):
		py[m.get_string(1)] = m.get_string(2).to_upper()
	eq(py, Kit.PALETTE, "palette.py と ui/kit.gd の色")
	return true
