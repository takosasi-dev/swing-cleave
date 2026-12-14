# 曲の試験(FR-26・2026-12-09 の決定): 区域ごとに 1 曲とメニューの曲(Phase 5)があり、メニューの曲は画面を移っても鳴り直さない。WAV の形(16bit・モノラル・44100 Hz)・長さ・繰り返しの継ぎ目
# (頭と尻の振幅が 0 近く)・読んだ曲が頭から尻まで繰り返す形になる・コースの画面が区域の曲を鳴らす(開発の部屋は鳴らさない)。
# 曲は tools/gen_bgm.py が作る(git に入れない。gd.py が test の前に無ければ作る)。音は鳴らして確かめない。
extends "res://tests/suite.gd"

const B := preload("res://core/balance.gd")
const CourseView := preload("res://ui/course_view.gd")
const Store := preload("res://core/course_store.gd")
const InputSetup := preload("res://ui/input_setup.gd")
const MainScript := preload("res://ui/main.gd")

const MIN_SECONDS := 20.0
const MAX_SECONDS := 40.0
const SEAM_MAX := 100  # 16bit の値で、頭の最初と尻の最後のサンプルの絶対値の上限


func test_one_song_per_area_with_clean_seam() -> bool:
	var paths: Array = range(1, B.AREAS + 1).map(func(a: int) -> String: return B.BGM_PATH % a) + [B.MENU_BGM_PATH]
	for path: String in paths:
		var raw := FileAccess.get_file_as_bytes(path)
		ok(raw.size() > 44, "%s がある" % path)
		if raw.size() <= 44:
			continue
		eq(raw.slice(0, 4).get_string_from_ascii() + raw.slice(8, 12).get_string_from_ascii(), "RIFFWAVE", "%s は WAV" % path)
		eq([raw.decode_u16(22), raw.decode_u32(24), raw.decode_u16(34)], [1, 44100, 16], "%s: モノラル・44100 Hz・16bit" % path)
		var data := raw.slice(44)
		var frames := data.size() / 2
		var seconds := frames / 44100.0
		ok(seconds >= MIN_SECONDS and seconds <= MAX_SECONDS, "%s の長さ %.2f 秒" % [path, seconds])
		var head := data.decode_s16(0)
		var tail := data.decode_s16(data.size() - 2)
		ok(absi(head) <= SEAM_MAX and absi(tail) <= SEAM_MAX, "%s の継ぎ目: 頭 %d・尻 %d" % [path, head, tail])
		var s := CourseView.load_song(path)
		ok(s != null, "%s を読めた" % path)
		if s != null:
			eq(s.loop_mode, AudioStreamWAV.LOOP_FORWARD, "%s は繰り返す" % path)
			ok(absi(s.loop_end - frames) <= 1, "%s は尻まで繰り返す: %d / %d" % [path, s.loop_end, frames])
	return true


func test_course_plays_area_song() -> bool:
	InputSetup.setup()
	for a in [1, Store.AREA_COURSES.size()]:
		var v := CourseView.new()
		v.course_data = Store.load_course(a, 1)["course"]
		v.area = a
		Engine.get_main_loop().root.add_child(v)
		ok(v.bgm.stream != null and v.bgm.stream.resource_path == B.BGM_PATH % a, "区域 %d のコースは区域 %d の曲" % [a, a])
		v.free()
	var dev := CourseView.new()
	Engine.get_main_loop().root.add_child(dev)
	ok(dev.bgm.stream == null, "開発の部屋は曲なし")
	dev.free()
	return true


## 効果音と曲の全部の WAV(16bit)で、波形の最大が天井に届かない(割れない)。最大は -0.5 dBFS 未満。
func test_no_wav_clips() -> bool:
	const SFX := preload("res://ui/sfx.gd")
	var paths: Array = SFX.NAMES.map(func(n: String) -> String: return "res://audio/%s.wav" % n)
	paths += range(1, B.AREAS + 1).map(func(a: int) -> String: return B.BGM_PATH % a) + [B.MENU_BGM_PATH]
	var ceiling := int(32767.0 * pow(10.0, -0.5 / 20.0))
	for path: String in paths:
		var raw := FileAccess.get_file_as_bytes(path)
		ok(raw.size() > 44, "%s がある(効果音の名前ごとに 1 つ)" % path)
		var peak := 0
		var i := 44
		while i + 1 < raw.size():
			peak = maxi(peak, absi(raw.decode_s16(i)))
			i += 2
		ok(peak > 0 and peak < ceiling, "%s の最大 %d(天井 %d 未満)" % [path, peak, ceiling])
	return true


func test_menu_song_continues_across_menus() -> bool:
	# タイトル → 区域選択 → 設定 → 戻る → タイトルの間は、メニューの曲を 1 回鳴らしたまま(頭から鳴り直さない)。
	# コースに入ると止まり(区域の曲)、一時停止と設定を開いてもメニューの曲は鳴らない。結果の画面でまた鳴らす。
	var path := "user://test_bgm_save.json"
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	var m: Node2D = MainScript.new()
	m.save_path = path
	Engine.get_main_loop().root.add_child(m)
	ok(m.menu_bgm.stream != null and m.menu_bgm.stream.resource_path == B.MENU_BGM_PATH, "メニューの曲を読めた")
	eq(m.menu_bgm.bus, StringName(B.BGM_BUS), "曲の母線")
	ok(m.menu_bgm.playing, "タイトルで鳴る")
	m.show_area(1)
	m.open_settings()
	m.pop()
	m.show_title()
	eq(m.menu_plays, 1, "メニューの画面を移っても頭から鳴り直さない")
	ok(m.menu_bgm.playing, "鳴り続ける")
	m.start_course(1, 1)
	ok(not m.menu_bgm.playing, "コースでは止まる")
	ok(m.course_view.bgm.playing, "コースは区域の曲")
	m.open_pause("")
	m.open_settings()
	ok(not m.menu_bgm.playing, "一時停止と設定はコースの上なので区域の曲のまま")
	m._on_course_finished({"grade": "B", "ticks": 9000, "cuts": 0, "ground_ticks": 10})
	ok(m.menu_bgm.playing and m.menu_plays == 2, "結果の画面でまた鳴る")
	m.free()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	return true
