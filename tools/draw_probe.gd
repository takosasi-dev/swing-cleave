# 窓なしで、絵を描く所を全部の状態で一度ずつ走らせる(テストの中では _draw が走らないため)。区域 1〜4 の背景、敵 6 種の全部の state と倒れる絵、
# ボス 4 体の全部の state(idle・tele・attack・stagger・down と攻撃の重ね描き 4 種)、白く光る物、動く壁を描かせ、シートで描けて SCRIPT ERROR が無ければ DRAW_OK。
# python tools/gd.py run res://tools/draw_probe.gd
extends SceneTree

const B := preload("res://core/balance.gd")
const Store := preload("res://core/course_store.gd")
const World := preload("res://core/world.gd")
const CourseView := preload("res://ui/course_view.gd")

const ENEMY_STATES := {"grunt": ["idle", "tele", "attack", "rest"], "flyer": ["idle"], "guard": ["idle"], "gunner": ["idle", "tele", "rest"],
	"brute": ["idle", "tele", "attack", "rest"], "spiker": ["idle", "tele", "attack"]}
const BOSS_STATES := ["idle", "tele", "attack", "stagger", "down"]

var v: Node2D
var frame := 0
var plan: Array = []  # 1 フレームごとの [区域, ボスの種類, state, 攻撃]


func _initialize() -> void:
	for a in range(1, B.AREAS + 1):  # ボスごとに、持っている攻撃の予兆と攻撃
		var kind := "boss_%d" % a
		var states: Array = [["idle", ""], ["stagger", ""], ["down", ""]]
		for atk: String in B.BOSS[kind]["attacks"]:
			states += [["tele", atk], ["attack", atk]]
		for st: Array in states:
			plan.append([a, kind, st[0], st[1]])
	preload("res://ui/input_setup.gd").setup()  # コースの画面が読む動作名を登録しておく
	v = CourseView.new()
	v.course_data = Store.load_course(3, 1)["course"]
	v.area = 3
	root.add_child(v)
	v.process_mode = Node.PROCESS_MODE_DISABLED  # core を進めず、こちらが入れた snapshot をそのまま描かせる


func _process(_delta: float) -> bool:
	if frame >= plan.size():
		return _finish()
	var p: Array = plan[frame]
	v.backdrop.area = p[0]
	var w := World.new(Store.load_course(p[0], 7)["course"], 1)
	var s: Dictionary = w.snapshot()
	var foes: Array = []
	var id := 1
	for kind: String in ENEMY_STATES:
		for state: String in ENEMY_STATES[kind]:
			foes.append({"id": id, "kind": kind, "pos": s["player"]["pos"] + Vector2(80 * id, -40), "hp": 1, "telegraph": 0, "state": state,
				"dir": -1 if id % 2 == 0 else 1, "aim": Vector2.RIGHT})
			id += 1
	s["enemies"] = foes
	var bs: Dictionary = s["boss"]
	bs["state"] = p[2]
	bs["attack"] = p[3]
	s["walls"] = [Rect2(s["player"]["pos"] + Vector2(-60, -400), Vector2(120, 300))]
	v.view.course = w.course
	v.view.snap = s
	v.view.flash_ids = range(1, id) + [B.BOSS_ID]
	if frame == 0:
		for kind: String in ENEMY_STATES:
			v.view.add_cut({"pos": s["player"]["pos"], "dir": Vector2.RIGHT, "enemy": 900 + ENEMY_STATES.keys().find(kind)}, kind, frame % 2 == 1)
		v.view.flash_ids += range(900, 906)
	v.view.queue_redraw()
	v.view.white.queue_redraw()
	v.backdrop.queue_redraw()
	frame += 1
	return false


func _finish() -> bool:
	var want: Array = []
	for kind: String in ENEMY_STATES:
		for state: String in ENEMY_STATES[kind]:
			want.append("%s:%s" % [kind, state])
	for a in range(1, B.AREAS + 1):
		for st: String in BOSS_STATES:
			want.append("boss_%d:%s" % [a, st])
	var missing := want.filter(func(k: String) -> bool: return not v.view.kinds_drawn.has(k))
	print("DRAW frames=%d draws=%d sprites=%d backdrop_layers=%d missing=%s" % [frame, v.view.draws, v.view.sprites_drawn,
		v.backdrop.layers_drawn, ",".join(missing)])
	var ok: bool = missing.is_empty() and v.view.draws >= plan.size() / 2 and v.view.sprites_drawn > 0 and v.backdrop.layers_drawn > 0
	if ok:
		print("DRAW_OK")
	v.free()
	quit(0 if ok else 1)
	return true
