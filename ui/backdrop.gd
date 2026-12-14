# 区域ごとの背景(FR-25): 遠景(far・不透明)と中景(mid・透明の地に影絵)の 2 層を、画面の後ろに横へ繰り返して並べ、
# カメラより遅く動かす(視差)。上下はカメラの高さに合わせて少しだけ動かす。絵は assets/sprites/bg<区域>_far・_mid(等倍、横の継ぎ目がつながる帯)。
# 遊びの物は描かない(何も決めない)。シートが無い層は描かない(地の色のまま)。
extends Node2D

const B := preload("res://core/balance.gd")
const RoomView := preload("res://ui/room_view.gd")

var area := 1  # 1〜4(開発の部屋は 1)
var cam := Vector2.ZERO  # カメラの真ん中(部屋の座標)
var room_h := 1440.0
var layers_drawn := 0  # 描いた層の数(draw_probe が見る)


func _draw() -> void:
	var view := get_viewport_rect().size
	var t := clampf((cam.y - view.y / 2.0) / maxf(room_h - view.y, 1.0), 0.0, 1.0)  # 部屋の上 0 〜 下 1
	for layer: Array in [["far", B.BG_PARALLAX_FAR], ["mid", B.BG_PARALLAX_MID]]:
		var s := RoomView.sheet("bg%d_%s" % [area, layer[0]])
		if s.is_empty():
			continue
		var tex: Texture2D = s["frames"].get_frame_texture("still", 0)
		var size: Vector2 = s["size"]["still"][0] * float(s["scale"])
		var y := -(size.y - view.y) * t
		var x := -fposmod(cam.x * float(layer[1]), size.x)
		while x < view.x:
			draw_texture_rect(tex, Rect2(Vector2(x, y), size), false)
			x += size.x
		layers_drawn += 1
