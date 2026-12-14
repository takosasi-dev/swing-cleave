# 部屋の絵: 奥の薄い格子・床と壁・動く壁(板と吊る棒)・穴・チェックポイント・ゴール・杭(シート)・選んでいる杭の印・糸・空振りの線、
# 敵 6 種とボス(Blender のシート。state ごとの動き)・予兆と攻撃の重ね描き(拳の枠・狙いの線・矢印・棘の輪・柱と帯の枠)・弾・斬るボタンの弧・斬り線(FR-9)・
# 倒れる敵・白く光る物(白塗りの材質の子に描く)。snapshot を描くだけで、何も決めない。シートが読めない物は Phase 4 までの図形で描く。
extends Node2D

const B := preload("res://core/balance.gd")
const Kit := preload("res://ui/kit.gd")
const Kinds := preload("res://core/enemy_kinds.gd")
const Sprites := preload("res://ui/sprites.gd")

# 白く光る 1 コマ(共通 §4): 絵の形のまま白で塗る
const WHITE_SHADER := "shader_type canvas_item;\nvoid fragment() {\n\tCOLOR.rgb = vec3(1.0);\n}\n"

var course: Dictionary = {}
var snap: Dictionary = {}
var tuning: Dictionary = B.TUNING
var whiffs: Array = []  # [{from, dir, left}] left は残りの秒
var cut_lines: Array = []  # [{pos, dir, left}]
var dying: Array = []  # 斬った敵 [{id, kind, pos, flip, t0}](倒れる絵を DOWN_SECONDS だけ描く)
var flash_ids: Array = []  # いま白く光らせる敵の id(fx が決める。光を切っていれば空)
var _clock := 0.0  # 点滅と動きのコマに使う秒
var _since := {}  # 敵の id → [state, その state になった _clock](繰り返さない動きのコマを選ぶ)
var draws := 0  # 描いた回数(--smoke で、敵の部屋の絵が実際に描かれたことを見る)
var kinds_drawn := {}  # 描いた敵の種類と state("brute:attack" など。--smoke が見る)
var sprites_drawn := 0  # シートで描いた回数(tools/draw_probe.gd が見る)
var white: Node2D  # 白く光る物だけを描く子(白塗りの材質)

static var _sheets := {}


## シートを 1 度だけ読む(読めなければ空の辞書)。
static func sheet(thing: String) -> Dictionary:
	if not _sheets.has(thing):
		_sheets[thing] = Sprites.load_sheet(thing) if ResourceLoader.exists(Sprites.DIR.path_join(thing + ".png")) else {}
	return _sheets[thing]


func _ready() -> void:
	white = Node2D.new()
	var mat := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = WHITE_SHADER
	mat.shader = sh
	white.material = mat
	white.draw.connect(_draw_white)
	add_child(white)


func add_whiff(from: Vector2, dir: Vector2) -> void:
	whiffs.append({"from": from, "dir": dir, "left": B.WHIFF_SECONDS})


func add_cut(e: Dictionary, kind: String, flip := false) -> void:
	var dir: Vector2 = e["dir"]
	cut_lines.append({"pos": e["pos"], "dir": dir if dir.length() > 0.5 else Vector2.RIGHT, "left": B.CUT_LINE_SECONDS})
	if kind != "":  # ボスを削った時は斬り線だけ
		dying.append({"id": e["enemy"], "kind": kind, "pos": e["pos"], "flip": flip, "t0": _clock})


func advance(dt: float) -> void:
	_clock += dt
	for list: Array in [whiffs, cut_lines]:
		for w: Dictionary in list:
			w["left"] -= dt
	whiffs = whiffs.filter(func(w: Dictionary) -> bool: return w["left"] > 0.0)
	cut_lines = cut_lines.filter(func(w: Dictionary) -> bool: return w["left"] > 0.0)
	dying = dying.filter(func(d: Dictionary) -> bool: return _clock - d["t0"] < B.DOWN_SECONDS or d["id"] in flash_ids)
	queue_redraw()
	if white != null:
		white.queue_redraw()


static func hand_point(pos: Vector2, anchor: Vector2) -> Vector2:
	var d := anchor - pos
	return pos + d.limit_length(B.HAND_OFFSET)


## シートの動き anim の、t 秒目のコマを pos(足元の点)に描く。繰り返さない動きは最後のコマで止まる。flip は左右反転、rot は回す角度。
## シートが無ければ偽(呼んだ側が図形で描く)。
func put_sprite(ci: CanvasItem, thing: String, anim: String, t: float, pos: Vector2, flip := false, rot := 0.0, mod := Color.WHITE) -> bool:
	var s := sheet(thing)
	if s.is_empty():
		return false
	var f: SpriteFrames = s["frames"]
	if not f.has_animation(anim):
		anim = "idle"
	var n := f.get_frame_count(anim)
	var i := int(maxf(t, 0.0) * f.get_animation_speed(anim))
	i = i % n if f.get_animation_loop(anim) else mini(i, n - 1)
	var sc: float = s["scale"]
	ci.draw_set_transform(pos, rot, Vector2(-sc if flip else sc, sc))
	ci.draw_texture(f.get_frame_texture(anim, i), -s["pivots"][anim][i], mod)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	sprites_drawn += 1
	return true


## 敵の今の state になってからの秒(繰り返さない動き用)。
func _state_time(id: int, state: String) -> float:
	var s: Variant = _since.get(id)
	if s == null or s[0] != state:
		_since[id] = [state, _clock]
		return 0.0
	return _clock - s[1]


func _draw() -> void:
	if course.is_empty() or snap.is_empty():
		return
	draws += 1
	var w: float = course["width"]
	var h: float = course["height"]
	var grid := Color(Kit.GRID)
	var x := 0.0
	while x <= w:
		draw_line(Vector2(x, 0), Vector2(x, h), grid, 2.0)
		x += B.GRID_PX
	var y := 0.0
	while y <= h:
		draw_line(Vector2(0, y), Vector2(w, y), grid, 2.0)
		y += B.GRID_PX
	for r: Rect2 in course["solids"]:
		draw_rect(r, Color(Kit.SOLID))
		draw_rect(Rect2(r.position, Vector2(r.size.x, minf(6.0, r.size.y))), Color(Kit.SOLID_TOP))
	for r: Rect2 in snap.get("walls", []):
		_draw_wall(r)
	for r: Rect2 in course.get("pits", []):
		draw_rect(r, Color(Kit.PIT))
	var cps: Array = course.get("checkpoints", [])
	for i in range(1, cps.size()):
		var p: Vector2 = cps[i]
		var c := Color(Kit.CHECKPOINT_ON if i <= int(snap["checkpoint"]) else Kit.CHECKPOINT)
		draw_line(p, p - Vector2(0, 110), c, 4.0)
		draw_colored_polygon(PackedVector2Array([p - Vector2(0, 110), p - Vector2(-36, 96), p - Vector2(0, 82)]), c)
	if course.has("goal"):
		var g: Vector2 = course["goal"]
		var gc := Color(Kit.GOAL)
		draw_rect(Rect2(g.x - B.GOAL_W / 2, g.y - B.GOAL_H, B.GOAL_W, B.GOAL_H), Color(gc, 0.25))
		draw_rect(Rect2(g.x - B.GOAL_W / 2, g.y - B.GOAL_H, B.GOAL_W, B.GOAL_H), gc, false, 4.0)
	var pos: Vector2 = snap["player"]["pos"]
	if snap.get("boss") != null:
		_draw_boss(snap["boss"])
	for a: Dictionary in snap["anchors"]:
		if not put_sprite(self, "anchor", "idle", 0.0, a["pos"]):
			draw_circle(a["pos"], B.ANCHOR_PX, Color(Kit.ANCHOR))
		if snap["aim_target"] != null and a["id"] == snap["aim_target"] and not snap["rope"]["attached"]:
			draw_arc(a["pos"], B.AIM_RING_PX, 0.0, TAU, 32, Color(Kit.ANCHOR_RING), 3.0)
		if a["id"] == snap["rope"]["anchor_id"]:
			draw_line(a["pos"], hand_point(pos, a["pos"]), Color(Kit.ROPE), 3.0)
	for e: Dictionary in snap.get("enemies", []):
		_draw_enemy(e, pos)
	for d: Dictionary in dying:
		var age: float = _clock - d["t0"]
		var fade := clampf(2.0 - 2.0 * age / B.DOWN_SECONDS, 0.0, 1.0)  # 後ろの半分で消える
		if not put_sprite(self, d["kind"], "down", age, d["pos"], d["flip"], 0.0, Color(1, 1, 1, fade)):
			_draw_body(d["kind"], d["pos"], Color(Kit.ENEMY[d["kind"]], fade))
	for b: Vector2 in snap.get("bullets", []):
		draw_circle(b, tuning["GUNNER_BULLET_R"], Color(Kit.BULLET))
	if int(snap["player"].get("slash", 0)) > 0:
		var facing: int = snap["player"]["facing"]
		var mid := 0.0 if facing > 0 else PI
		var half := deg_to_rad(B.SLASH_ARC_DEG) / 2
		draw_arc(pos, B.PLAYER_W / 2 + tuning["SLASH_REACH"], mid - half, mid + half, 16, Color(Kit.SLASH), 5.0)
	for cl: Dictionary in cut_lines:
		var c := Color(Kit.CUT_LINE)
		c.a = cl["left"] / B.CUT_LINE_SECONDS
		var half_line: Vector2 = cl["dir"].rotated(-0.35) * B.CUT_LINE_PX / 2
		draw_line(cl["pos"] - half_line, cl["pos"] + half_line, c, 4.0)
	for wf: Dictionary in whiffs:
		var c := Color(Kit.WHIFF)
		c.a = wf["left"] / B.WHIFF_SECONDS
		draw_line(wf["from"], wf["from"] + wf["dir"] * B.WHIFF_LINE_PX, c, 3.0)


## 動く壁(区域 3 から): 板の絵を当たりの箱に合わせて描き、上の端から部屋の上まで吊る棒を描く。
func _draw_wall(r: Rect2) -> void:
	var rod := Color(Kit.SOLID_TOP)
	for dx: float in [r.size.x * 0.3, r.size.x * 0.7]:
		draw_line(Vector2(r.position.x + dx, 0.0), Vector2(r.position.x + dx, r.position.y), rod, 8.0)
	var s := sheet("press")
	if s.is_empty():
		draw_rect(r, Color(Kit.SOLID))
		draw_rect(r, Color(Kit.TELEGRAPH), false, 4.0)
		return
	draw_texture_rect(s["frames"].get_frame_texture("idle", 0), r, false)
	sprites_drawn += 1


## 敵の向き: 盾と漂う物は自分の方、ほかは core の dir。
static func _flip(e: Dictionary, me: Vector2) -> bool:
	match str(e["kind"]):
		"guard", "flyer":
			return me.x < e["pos"].x
		"spiker":
			return false
	return int(e["dir"]) < 0


func _draw_enemy(e: Dictionary, me: Vector2) -> void:
	var kind: String = e["kind"]
	var s := Kinds.params(kind, tuning)
	var state: String = e["state"]
	kinds_drawn["%s:%s" % [kind, state]] = true
	var p: Vector2 = e["pos"]
	var blink := sin(_clock * 30.0) > 0.0
	var tele := Color(Kit.TELEGRAPH)
	var hit := Color(Kit.ATTACK)
	var dir: int = e["dir"]
	var flip := _flip(e, me)
	var t := _state_time(e["id"], state)
	var looped := _clock + float(e["id"]) * 0.37  # 繰り返す動きは敵ごとにずらす
	var mod := Color.WHITE.lerp(tele, 0.35) if state == "tele" and blink else Color.WHITE
	var drawn := put_sprite(self, kind, state, t if state in ["tele", "attack", "rest"] else looped, p, flip, 0.0, mod)
	if not drawn:
		var body := Color(Kit.ENEMY[kind])
		if state == "tele" and blink:
			body = body.lerp(tele, 0.6)
		_draw_body(kind, p, body)
	# 硬さの印: 頭の上に点を硬さの数だけ
	var hard: int = s["hard"]
	for i in hard:
		draw_circle(p + Vector2((i - (hard - 1) / 2.0) * 10.0, -s["h"] / 2 - 14.0), 3.5, Color(Kit.HARD_MARK))
	match kind:
		"grunt":
			var b := Rect2(p - Vector2(s["w"], s["h"]) / 2, Vector2(s["w"], s["h"]))
			var punch := Rect2(b.end.x if dir > 0 else b.position.x - s["punch"], b.position.y, s["punch"], b.size.y)
			if state == "tele":
				draw_rect(punch, tele, false, 3.0)
			elif state == "attack":
				draw_rect(punch, Color(hit, 0.45))
		"guard":
			if not drawn:
				var side := 1.0 if me.x >= p.x else -1.0
				draw_rect(Rect2(p.x + side * s["w"] / 2 - (0.0 if side > 0 else 10.0), p.y - s["h"] / 2 - 6.0, 10.0, s["h"] + 6.0),
					Color(Kit.SHIELD))
		"gunner":
			var aim: Vector2 = e["aim"]
			if state == "tele":
				draw_line(p, p + aim * s["range"], Color(tele, 0.8 if blink else 0.35), 2.0)
			if not drawn:
				draw_line(p, p + (aim if state != "idle" else Vector2(dir, 0)) * 34.0, Color(Kit.ENEMY_LINE), 6.0)
		"brute":
			if state == "tele":
				var tip := p + Vector2(dir * (s["w"] / 2 + 40.0), 0)
				draw_line(p + Vector2(dir * s["w"] / 2, 0), tip, tele, 6.0)
				draw_colored_polygon(PackedVector2Array([tip + Vector2(dir * 18.0, 0), tip + Vector2(0, -14), tip + Vector2(0, 14)]), tele)
			elif state == "attack":
				draw_rect(Rect2(p - Vector2(s["w"], s["h"]) / 2, Vector2(s["w"], s["h"])), hit, false, 4.0)
		"spiker":
			if state == "tele":
				draw_arc(p, s["spike_r"], 0.0, TAU, 32, Color(tele, 0.9 if blink else 0.3), 3.0)
			elif state == "attack" and not drawn:
				for i in 12:
					var d := Vector2.RIGHT.rotated(TAU * i / 12.0)
					draw_line(p + d * s["w"] / 2, p + d * s["spike_r"], hit, 4.0)


## ボス: 体の絵(state ごと。傾きごと回す)・弱点(開いている間は光る)・予兆(扇の線・全方向の線・柱の枠・帯の枠)・柱と帯。
## 体の杭は杭として描く(_draw の杭の輪)。倒れたら壊れた姿を描く。
func _draw_boss(bs: Dictionary) -> void:
	var c: Dictionary = B.BOSS[bs["kind"]]
	kinds_drawn["%s:%s" % [bs["kind"], bs["state"]]] = true
	var p: Vector2 = bs["pos"]
	var rot: float = bs.get("rot", 0.0)
	var blink := sin(_clock * 30.0) > 0.0
	var tele := Color(Kit.TELEGRAPH)
	var state: String = bs["state"]
	var mod := Color.WHITE
	if state == "tele" and blink:
		mod = Color.WHITE.lerp(tele, 0.3)
	if not put_sprite(self, bs["kind"], state, _clock, p, false, rot, mod):
		_draw_boss_shape(bs, c, state, blink)
	if state == "down":
		return
	var line := Color(Kit.BOSS_LINE)
	var core: Vector2 = bs["core"]
	draw_circle(core, c["core_r"], Color(Kit.CORE_OPEN) if bs["core_open"] else Color(Kit.CORE_SHUT))
	draw_arc(core, c["core_r"], 0.0, TAU, 32, line, 3.0)
	var tele_on: bool = state == "tele"
	var tc := Color(tele, 0.8 if blink else 0.35)
	match str(bs["attack"]):
		"fan":
			if tele_on:
				var n: int = c["fan_count"]
				for i in n:
					var a := deg_to_rad(c["fan_spread_deg"]) * (i - (n - 1) / 2.0) / maxf(1.0, (n - 1) / 2.0)
					draw_line(core, core + bs["aim"].rotated(a) * 220.0, tc, 2.0)
		"ring":
			if tele_on:
				var n: int = c["ring_count"]
				for i in n:
					var d := Vector2.RIGHT.rotated(TAU * i / n)
					draw_line(core + d * c["core_r"], core + d * 160.0, tc, 2.0)
		"beam":
			var beam := Rect2(core.x - c["beam_w"] / 2.0, core.y, c["beam_w"], float(course["height"]) - core.y)
			if tele_on:
				draw_rect(beam, Color(tele, 0.9 if blink else 0.3), false, 4.0)
			elif state == "attack":
				draw_rect(beam, Color(Kit.ATTACK, 0.7))
		"sweep":
			var band := Rect2(0.0, core.y - c["sweep_h"] / 2.0, float(course["width"]), c["sweep_h"])
			if tele_on:
				draw_rect(band, Color(tele, 0.9 if blink else 0.3), false, 4.0)
			elif state == "attack":
				draw_rect(band, Color(Kit.ATTACK, 0.7))


## シートが無い時のボスの形(Phase 4 までの図形)。
func _draw_boss_shape(bs: Dictionary, c: Dictionary, state: String, blink: bool) -> void:
	var col := Color(Kit.BOSS_BODY)
	if state == "tele" and blink:
		col = col.lerp(Color(Kit.TELEGRAPH), 0.5)
	var line := Color(Kit.BOSS_LINE)
	var hw: float = c["w"] / 2.0
	var hh: float = c["h"] / 2.0
	draw_set_transform(bs["pos"], bs.get("rot", 0.0))
	match str(c.get("shape", "box")):
		"bell":
			var bell := PackedVector2Array([Vector2(-hw * 0.45, -hh), Vector2(hw * 0.45, -hh), Vector2(hw, hh), Vector2(-hw, hh)])
			draw_colored_polygon(bell, col)
		"gear":
			draw_circle(Vector2.ZERO, hw * 0.8, col)
		_:
			draw_rect(Rect2(-hw, -hh, c["w"], c["h"]), col)
	for off: Array in c["anchors"]:
		draw_line(Vector2(off[0], off[1]) * 0.5, Vector2(off[0], off[1]), line, 6.0)
	draw_set_transform(Vector2.ZERO, 0.0)


## 白く光る物(fx が選んだ id): 敵・ボス・倒れていく敵を、絵の形のまま白で(子の白塗りの材質で描く)。
func _draw_white() -> void:
	if flash_ids.is_empty() or snap.is_empty():
		return
	var me: Vector2 = snap["player"]["pos"]
	for e: Dictionary in snap.get("enemies", []):
		if e["id"] in flash_ids:
			var st: String = e["state"]
			if not put_sprite(white, e["kind"], st, _clock - _since.get(e["id"], [st, _clock])[1], e["pos"], _flip(e, me)):
				_draw_body(e["kind"], e["pos"], Color(Kit.FLASH), white)
	for d: Dictionary in dying:
		if d["id"] in flash_ids and not put_sprite(white, d["kind"], "down", _clock - d["t0"], d["pos"], d["flip"]):
			_draw_body(d["kind"], d["pos"], Color(Kit.FLASH), white)
	var bs: Variant = snap.get("boss")
	if bs != null and B.BOSS_ID in flash_ids:
		put_sprite(white, bs["kind"], bs["state"], _clock, bs["pos"], false, bs.get("rot", 0.0))


func _draw_body(kind: String, p: Vector2, c: Color, ci: CanvasItem = null) -> void:
	if ci == null:
		ci = self
	var s: Dictionary = B.ENEMY[kind]
	var line := Color(Kit.ENEMY_LINE, c.a)
	match kind:
		"flyer", "spiker":
			ci.draw_circle(p, s["w"] / 2, c)
			ci.draw_arc(p, s["w"] / 2, 0.0, TAU, 24, line, 2.0)
		_:
			var r := Rect2(p - Vector2(s["w"], s["h"]) / 2, Vector2(s["w"], s["h"]))
			ci.draw_rect(r, c)
			ci.draw_rect(r, line, false, 2.0)
