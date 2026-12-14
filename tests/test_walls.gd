# 動く壁の試験(§10「刺した杭と自分の間に、後から壁が入る(動く壁) → 糸を切る。動く壁は区域 3 から」・2026-12-09 の決定 4):
# 壁の位置は壁の時計だけで決まり止めの間は進まない・間に入ったら糸が切れる(snapped)・寄って来た壁は自分を押し出し、挟まれたらチェックポイントへ(体力は減らない)・
# 押されても INV-3 が保たれる・面の検査(区域 1・2 に壁なし、3・4 にあり、壊した壁は落ちる)・bot の走りは壁の位相をずらしても壁なしと同じ。
extends "res://tests/suite.gd"

const B := preload("res://core/balance.gd")
const World := preload("res://core/world.gd")
const Store := preload("res://core/course_store.gd")
const Bot := preload("res://tests/bot.gd")

const IDLE := {"move_x": 0.0, "move_y": 0.0, "aim_dir": Vector2.ZERO, "jump": false, "tether": false}


func _course(walls: Array, anchors: Array = []) -> Dictionary:
	return {"id": "w", "width": 3000.0, "height": 1440.0, "solids": [Rect2(0, 1320, 3000, 120)], "anchors": anchors,
		"start": Vector2(300, 1320), "checkpoints": [Vector2(300, 1320)], "walls": walls}


func test_wall_position_follows_its_own_clock() -> bool:
	var spec := {"pos": Vector2(1000, 20), "move": Vector2(0, 240), "period": 300, "phase": 0}
	eq(World.walls_at([spec], 0)[0], Rect2(Vector2(1000, 20), B.WALL_SIZE), "時計 0 は止まる上")
	ok(World.walls_at([spec], 150)[0].position.is_equal_approx(Vector2(1000, 260)), "半周で下まで")
	eq(World.walls_at([spec], 300)[0], World.walls_at([spec], 0)[0], "1 周で戻る")
	var w := World.new(_course([spec]), 1)
	w.hitstop_left = 5
	for i in 5:
		w.step(IDLE)
	eq(w.wall_clock, 0, "止めの間は壁も止まる(止めが明けても飛ばない)")
	w.step(IDLE)
	eq(w.wall_clock, 1, "止めが明けたら 1 つ進む")
	eq(w.snapshot()["walls"], [World.walls_at([spec], 1)[0]], "snapshot に今の壁")
	return true


func test_wall_between_rope_and_anchor_cuts_it() -> bool:
	# 杭(1000, 400)の真下にぶら下がって止まっている所へ、横から壁が来て糸の線(体より上)を塞ぐ → 糸が切れる(snapped)。体には当たらない
	var spec := {"pos": Vector2(600, 450), "move": Vector2(800, 0), "period": 600, "phase": 0}
	var w := World.new(_course([spec], [{"id": 1, "pos": Vector2(1000, 400)}]), 1)
	w.mover.reset_at(Vector2(1000, 842))
	w.step({"move_x": 0.0, "move_y": 0.0, "aim_dir": Vector2.UP, "jump": false, "tether": true})
	ok(w.mover.anchor_id == 1, "刺さった")
	var snapped := false
	for i in 400:
		w.step({"move_x": 0.0, "move_y": 0.0, "aim_dir": Vector2.ZERO, "jump": false, "tether": true})
		for e: Dictionary in w.events():
			snapped = snapped or (e["type"] == "detach" and e.get("snapped", false))
		if w.mover.anchor_id < 0:
			break
	ok(snapped, "壁が間に入って糸が切れた")
	return true


func test_wall_pushes_and_crush_returns_to_checkpoint() -> bool:
	# 床に立っている所へ横から壁が寄る → 押し出される(挟まれない)。床まで下りる壁の下 → 挟まれてチェックポイントへ、体力は減らない
	var side := {"pos": Vector2(500, 1020), "move": Vector2(400, 0), "period": 600, "phase": 0}
	var w := World.new(_course([side]), 1)
	w.mover.reset_at(Vector2(800, 1320))
	for i in 200:
		w.step(IDLE)
	ok(w.mover.box().end.x <= w.walls[0].position.x + 0.01 or w.mover.box().position.x >= w.walls[0].end.x - 0.01, "壁に重ならない")
	ok(w.mover.pos.x > 800.0, "横へ押された: %.1f" % w.mover.pos.x)
	var down := {"pos": Vector2(740, 700), "move": Vector2(0, 600), "period": 400, "phase": 0}
	var c := World.new(_course([down]), 1)
	c.mover.reset_at(Vector2(800, 1320))
	var crushed := false
	for i in 300:
		c.step(IDLE)
		for e: Dictionary in c.events():
			crushed = crushed or (e["type"] == "fall" and e.get("crushed", false))
	ok(crushed, "挟まれた")
	eq(c.hp, int(B.TUNING["PLAYER_HP"]), "体力は減らない")
	ok(c.mover.pos.distance_to(Vector2(300, 1320 - B.PLAYER_H / 2)) < 200.0, "チェックポイントの近く: %s" % c.mover.pos)
	return true


func test_pushed_on_rope_keeps_inv3() -> bool:
	# ぶら下がった真上から壁が下りて押し下げても、糸が張っている間は 距離 ≤ 糸の長さ + ROPE_SLACK_EPS(INV-3)
	var spec := {"pos": Vector2(820, 560), "move": Vector2(0, 320), "period": 500, "phase": 0}
	var w := World.new(_course([spec], [{"id": 1, "pos": Vector2(700, 600)}]), 1)
	w.mover.reset_at(Vector2(900, 1000))
	w.mover.vel = Vector2.ZERO
	w.step({"move_x": 0.0, "move_y": 0.0, "aim_dir": (Vector2(700, 600) - w.mover.pos).normalized(), "jump": false, "tether": true})
	var worst := 0.0
	for i in 500:
		w.step({"move_x": 0.0, "move_y": 0.0, "aim_dir": Vector2.ZERO, "jump": false, "tether": true})
		w.events()
		if w.mover.anchor_id >= 0:
			worst = maxf(worst, w.mover.pos.distance_to(Vector2(700, 600)) - w.mover.rope_length)
	ok(worst <= B.ROPE_SLACK_EPS, "張っている間の超え %.3f" % worst)
	return true


func test_real_course_wall_can_cut_a_high_swing() -> bool:
	# 実コース 4-1: 杭(5380, 760)に 440 px の長い糸でぶら下がり、速さの向きへ漕ぎ続けて杭より高く振り上がると、隣の動く壁に糸が切られる。
	# (総当たり 465 通りのうち壁に届いたのは 5 通り・切れたのは この 1 通り。人がどれくらい当たるかは §8.3 の観察で見る)
	var anchor := Vector2(5380, 760)
	var w := World.new(Store.load_course(4, 1)["course"], 1)
	for i in 75:
		w.step(IDLE)
		w.mover.reset_at(anchor + Vector2(0, 440 + B.PLAYER_H / 2))
		w.mover.vel = Vector2.ZERO
	w.events()
	var snapped := false
	for i in 1170 + 240:
		var v := w.mover.vel
		w.step({"move_x": signf(v.x) if absf(v.x) > 30.0 else 1.0, "move_y": 0.0, "aim_dir": Vector2.UP if i == 0 else Vector2.ZERO,
			"jump": false, "tether": i < 1170})
		for e: Dictionary in w.events():
			snapped = snapped or e.get("snapped", false)
	ok(snapped, "高く振り上がって壁に糸が切られた")
	return true


func test_walls_only_from_area3_and_validator() -> bool:
	for a in range(1, B.AREAS + 1):
		for n in range(1, Store.COURSES_PER_AREA + 1):
			var c: Dictionary = Store.load_course(a, n)["course"]
			if a < 3:
				eq(c["walls"], [], "%d-%d に動く壁は無い(区域 3 から)" % [a, n])
			else:
				ok(not c["walls"].is_empty(), "%d-%d に動く壁がある" % [a, n])
	var base: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Store.AREA_COURSES[2][0]))
	eq(Store.validate(base, true, B.TUNING["TETHER_RANGE"]), [], "3-1 は通る")
	var bad := {
		"杭に近い": func(d: Dictionary) -> void: d["walls"][0] = {"pos": [1640, 420], "move": [0, 0], "period": 300, "phase": 0},
		"下りすぎて杭の列を塞ぐ": func(d: Dictionary) -> void: d["walls"][0]["move"] = [0, 600],
		"杭と杭の間を塞ぐ": func(d: Dictionary) -> void: d["walls"][0] = {"pos": [1390, 600], "move": [0, 0], "period": 300, "phase": 0},
		"部屋の外へ出る": func(d: Dictionary) -> void: d["walls"][0]["move"] = [0, -200],
		"下の隙間が狭い": func(d: Dictionary) -> void: d["walls"][0] = {"pos": [700, 900], "move": [0, 200], "period": 300, "phase": 0},
		"周期が短い": func(d: Dictionary) -> void: d["walls"][0]["period"] = 10,
		"形が変": func(d: Dictionary) -> void: d["walls"][0] = {"pos": [700]},
		"チェックポイントに重なる": func(d: Dictionary) -> void: d["walls"][0] = {"pos": [240, 900], "move": [0, 0], "period": 300, "phase": 0},
	}
	for why: String in bad:
		var d: Dictionary = base.duplicate(true)
		bad[why].call(d)
		ok(not Store.validate(d, true, B.TUNING["TETHER_RANGE"]).is_empty(), "落ちる: %s" % why)
	return true


func test_walls_do_not_change_bot_runs_at_other_phases() -> bool:
	# bot の通し(面の検査)は壁の 1 つの位相しか見ないので、始めに 150 tick 立ち止まって壁の位相を半周ほどずらし、壁がある時と壁を外した時で
	# bot の走りが同じ(壁は杭をつなぐ道を塞がない)ことを見る。立ち止まると敵の時計もずれるので、最後まで行けるかは壁なしの走りに合わせて比べる
	for a in [3, 4]:
		for n in range(1, Store.COURSES_PER_AREA + 1):
			var got: Array = []
			for walls_on: bool in [true, false]:
				var c: Dictionary = Store.load_course(a, n)["course"]
				if not walls_on:
					c["walls"] = []
				var w := World.new(c, 1)
				var bot := Bot.new(w.course)
				for i in 150:
					w.step(IDLE)
				for i in 8000:
					if w.state() != "play":
						break
					w.step(bot.input_for(w.snapshot(), w.tuning))
					w.events()
				got.append([w.state(), w.tick, w.mover.pos])
			eq(got[0], got[1], "%d-%d: 150 tick 待ってからの bot の走りは壁があっても同じ" % [a, n])
	return true
