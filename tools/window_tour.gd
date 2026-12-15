# 窓を出す台本(gd.py からは呼ばない。gd.py は窓を出さない): 本物の GPU の描画で画面を撮る(Movie Maker の連番 PNG)・重さを測る。
# 手元の保存に触らないよう、APPDATA を build\appdata などへ向けて起動する。止まらない時に備えて --quit-after か外の timeout を付ける。
#   godot --path . --resolution 1280x720 --write-movie <dir>/f.png --fixed-fps 60 --script res://tools/window_tour.gd -- course 3 1 40
#   godot --path . --disable-vsync --script res://tools/window_tour.gd -- bench 4 6
# 計画: menus(タイトル・設定・キー・区域選択・コース・一時停止・結果)/ course <区域> <番号> <秒>(bot が等速で遊ぶ。番号 7 はボス)/
#       rooms(敵の部屋 6〜11 を data/smoke.json の入力の列で等速)/ flash <区域>(敵とボスを全部白く光らせた止め絵)/ bench <区域> <番号>(窓の 1 フレームの時間)
# 印字: TOUR <コマ> <印 ...>(flash = 白く光る物がある・wall = 動く壁が映る・tele:<種類> = 予兆が映る・atk:<種類>・pose:<動き>)。終わりに TOUR_DONE。
extends SceneTree

const B := preload("res://core/balance.gd")
const Store := preload("res://core/course_store.gd")
const World := preload("res://core/world.gd")
const Bot := preload("res://tests/bot.gd")
const BossBot := preload("res://tests/boss_bot.gd")
const SmokePlay := preload("res://ui/smoke_play.gd")
const CourseView := preload("res://ui/course_view.gd")
const Pause := preload("res://ui/pause.gd")
const Result := preload("res://ui/result.gd")

const SAVE := "user://tour_save.json"

var main: Node2D
var frame := 0
var allow_pause := false  # 偽の間は、窓から離れて出た一時停止をすぐ外す(ほかの窓が前に出ても撮り続ける)
var times: Array = []  # bench: フレームの間(µs)
var _last_us := 0
var _still: Dictionary = {}  # flash・zoom の止めた場面


func _initialize() -> void:
	if FileAccess.file_exists(SAVE):
		DirAccess.remove_absolute(SAVE)
	main = load("res://ui/main.tscn").instantiate()
	main.save_path = SAVE
	root.add_child(main)
	_run.call_deferred(OS.get_cmdline_user_args())


func _process(_delta: float) -> bool:
	frame += 1
	var now := Time.get_ticks_usec()
	if _last_us > 0:
		times.append(now - _last_us)
	_last_us = now
	if not allow_pause and main.top() is Pause:
		main.pop()
	return false


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _run(args: Array) -> void:
	await _frames(2)
	match args[0] if not args.is_empty() else "":
		"menus":
			await _menus()
		"course":
			await _course(int(args[1]), int(args[2]), float(args[3]))
		"rooms":
			await _rooms()
		"flash":
			await _flash(int(args[1]))
		"shots":
			await _shots(args[1])
		"zoom":
			await _zoom(int(args[1]))
		"walls":
			await _walls(int(args[1]), int(args[2]), Vector2(float(args[3]), float(args[4])), float(args[5]))
		"bench":
			await _bench(int(args[1]), int(args[2]))
		_:
			print("TOUR 計画が無い: %s" % [args])
	print("TOUR_DONE frames=%d" % frame)
	quit()


func _menus() -> void:
	print("TOUR %d title" % frame)
	await _frames(90)
	main.open_settings()
	print("TOUR %d settings" % frame)
	await _frames(60)
	main.open_keys()
	print("TOUR %d keys" % frame)
	await _frames(60)
	main.pop()
	main.pop()
	main.show_area(1)
	print("TOUR %d area" % frame)
	await _frames(60)
	main.start_course(1, 1)
	print("TOUR %d course" % frame)
	await _frames(60)
	allow_pause = true
	main.open_pause("")
	print("TOUR %d pause" % frame)
	await _frames(60)
	main.pop()
	root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)  # 本物の窓から離れた時と同じ道
	print("TOUR %d focus_out pause=%s in_tree=%s" % [frame, main.top() is Pause, main.top().is_inside_tree()])
	await _frames(30)
	main.pop()
	allow_pause = false
	main.course_view.bot = Bot.new(main.course_view.world.course)
	main.course_view.steps_per_frame = B.SMOKE_STEPS_PER_FRAME
	while not main.screen is Result:
		await process_frame
	print("TOUR %d result" % frame)
	await _frames(90)


func _course(area: int, number: int, seconds: float) -> void:
	main.start_course(area, number)
	var v: Node2D = main.course_view
	var c: Dictionary = v.world.course
	v.bot = BossBot.new(c) if c["boss"] != null else Bot.new(c)
	v.steps_per_frame = int(B.TICK_HZ / 60)  # --fixed-fps 60 で等速
	print("TOUR %d course %s walls=%d" % [frame, c["id"], c.get("walls", []).size()])
	var end := frame + int(seconds * 60.0)
	while frame < end and main.screen == v:
		_marks(v)
		await process_frame
	if main.screen is Result:
		print("TOUR %d result" % frame)
		await _frames(90)


func _rooms() -> void:
	var script := SmokePlay.load_script()
	for run: Dictionary in script["runs"]:
		if int(run["room"]) < 6:
			continue
		var v: Node2D = CourseView.new()
		main._set_screen(v)
		v.load_room(run["room"])
		v.steps_per_frame = int(B.TICK_HZ / 60)
		v.feed = run["inputs"]
		print("TOUR %d room %d" % [frame, run["room"]])
		while not v.feed.is_empty() and v.world.state() == "play":
			_marks(v)
			await process_frame
		await _frames(20)


## 区域の背景の上に敵 6 種の全部の state とボスを並べ、全部を白く光らせた止め絵(draw_probe と同じ置き方)と、光らせない止め絵。
func _flash(area: int) -> void:
	main.start_course(area, 7)
	var v: Node2D = main.course_view
	v.process_mode = Node.PROCESS_MODE_DISABLED
	var w := World.new(v.world.course, 1)
	var s: Dictionary = w.snapshot()
	var foes: Array = []
	var id := 1
	for kind: String in ["grunt", "flyer", "guard", "gunner", "brute", "spiker"]:
		foes.append({"id": id, "kind": kind, "pos": s["player"]["pos"] + Vector2(40 + 110 * id, 0), "hp": 1, "telegraph": 0, "state": "idle",
			"dir": 1, "aim": Vector2.RIGHT})
		id += 1
	s["enemies"] = foes
	v.view.snap = s
	_still = s
	for on: bool in [false, true]:
		v.view.flash_ids = range(1, id) + [B.BOSS_ID] if on else []
		v.view.queue_redraw()
		v.view.white.queue_redraw()
		print("TOUR %d flash_still %s" % [frame, on])
		await _frames(10)


## 窓の大きさのままの画像を画面ごとに保存する(--write-movie は窓の大きさを変えても 1280×720 で書くため、--resolution を変えた時はこちら)。
func _shots(dir: String) -> void:
	for name: String in ["title", "settings", "keys", "area", "course", "pause", "result"]:
		match name:
			"settings":
				main.open_settings()
			"keys":
				main.open_keys()
			"area":
				main.pop()
				main.pop()
				main.show_area(1)
			"course":
				main.start_course(1, 1)
			"pause":
				allow_pause = true
				main.open_pause("")
			"result":
				main.pop()
				allow_pause = false
				main.course_view.bot = Bot.new(main.course_view.world.course)
				main.course_view.steps_per_frame = B.SMOKE_STEPS_PER_FRAME
				while not main.screen is Result:
					await process_frame
		await _frames(40)
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image()
		img.save_png(dir.path_join(name + ".png"))
		print("TOUR shot %s image=%s window=%s" % [name, img.get_size(), DisplayServer.window_get_size()])


## 止めた場面(敵 6 種とボス)を、カメラの倍率を 1.0 から 0.6 へゆっくり下げながら横にも動かして撮る(絵の縮小のちらつきを見る)。
func _zoom(area: int) -> void:
	await _flash(area)
	var v: Node2D = main.course_view
	v.view.flash_ids = []
	v.view.queue_redraw()
	var start: Vector2 = v.camera.position
	var n := 600
	for i in n:
		var t := float(i) / n
		v.process_mode = Node.PROCESS_MODE_DISABLED  # 窓から離れて出た一時停止を外すと動き出すので、毎コマ止め直す
		v.view.snap = _still
		v.view.flash_ids = []
		v.view.white.queue_redraw()
		v.view.queue_redraw()
		v.camera.zoom = Vector2.ONE * lerpf(1.0, 0.6, t)
		v.camera.position = start + Vector2(120.0 * t, 0)
		await process_frame
	print("TOUR %d zoom_done" % frame)


## 動く壁を、カメラを壁の所に止めて撮る(自分は始めの所で立ったまま。壁は壁の時計で上下する)。
func _walls(area: int, number: int, at: Vector2, seconds: float) -> void:
	main.start_course(area, number)
	var cam := Camera2D.new()
	cam.position = at
	main.course_view.add_child(cam)
	cam.make_current()
	main.course_view.backdrop.cam = at
	print("TOUR %d walls %d-%d at %s" % [frame, area, number, at])
	await _frames(int(seconds * 60.0))


func _bench(area: int, number: int) -> void:
	main.start_course(area, number)
	var v: Node2D = main.course_view
	var c: Dictionary = v.world.course
	v.bot = BossBot.new(c) if c["boss"] != null else Bot.new(c)
	v.steps_per_frame = int(B.TICK_HZ / 60)
	var vp := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	await _frames(30)
	times.clear()
	var gpu: Array = []
	var cpu: Array = []
	while main.screen == v and times.size() < 20000:
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
		await process_frame
	var t := times.duplicate()
	t.sort()
	gpu.sort()
	cpu.sort()
	print("TOUR bench %s frames=%d frame_ms median=%.2f p99=%.2f max=%.2f render_cpu_ms median=%.2f p99=%.2f render_gpu_ms median=%.2f p99=%.2f" % [
		c["id"], t.size(), t[t.size() / 2] / 1000.0, t[int(t.size() * 0.99)] / 1000.0, t[-1] / 1000.0,
		cpu[cpu.size() / 2], cpu[int(cpu.size() * 0.99)], gpu[gpu.size() / 2], gpu[int(gpu.size() * 0.99)]])


## このコマに映っている物の印(白い光・動く壁・予兆と攻撃・自分の出来事の動き)。
func _marks(v: Node2D) -> void:
	var tags: Array = []
	if not v.view.flash_ids.is_empty():
		tags.append("flash")
	var half: Vector2 = v.get_viewport_rect().size / (2.0 * maxf(v.rig.zoom, 0.01))
	var cam := Rect2(v.rig.center - half, half * 2.0)
	for r: Rect2 in v.world.walls:
		if cam.intersects(r):
			tags.append("wall")
			break
	var s: Dictionary = v.world.snapshot()
	for e: Dictionary in s["enemies"]:
		if e["state"] in ["tele", "attack"] and cam.has_point(e["pos"]):
			tags.append("%s:%s" % ["tele" if e["state"] == "tele" else "atk", e["kind"]])
	if s["boss"] != null and s["boss"]["state"] in ["tele", "attack", "stagger", "down"]:
		tags.append("boss:%s:%s" % [s["boss"]["state"], s["boss"]["attack"]])
	if v._pose_left > 0.0:
		tags.append("pose:" + v.pose)
	if not tags.is_empty():
		print("TOUR %d %s" % [frame, " ".join(tags)])
