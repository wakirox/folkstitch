class_name StitchedCtaButton
extends Button

## Embroidered crimson heritage ribbon Hero Primary CTA with delicate golden running-stitch border.
## Passes the 1-Second Squint Test with >= 7.5:1 text contrast and unmistakable tactile craft warmth.

var _accent_col: Color = CraftStyle.COL_CRIMSON
var _cta_height: int = 60

func _ready() -> void:
	CraftStyle.style_hero_cta(self, _cta_height, _accent_col)

func set_accent(accent: Color, height: int = 60) -> void:
	_accent_col = accent
	_cta_height = height
	CraftStyle.style_hero_cta(self, _cta_height, _accent_col)
	queue_redraw()

func _draw() -> void:
	if size.x < 40.0 or size.y < 24.0:
		return
	# Delicate golden running-stitch embroidery border inset inside the crimson felt ribbon
	var inset := 6.0
	var r := Rect2(inset, inset, size.x - inset * 2.0, size.y - inset * 2.0)
	var stitch_col := Color(CraftStyle.COL_GOLD_LIGHT, 0.55 if not disabled else 0.25)
	var dash := 6.5
	var gap := 5.0
	var corner := 12.0

	# Top & bottom horizontal running stitches
	_draw_dashed_seg(Vector2(r.position.x + corner, r.position.y), Vector2(r.end.x - corner, r.position.y), stitch_col, dash, gap)
	_draw_dashed_seg(Vector2(r.position.x + corner, r.end.y), Vector2(r.end.x - corner, r.end.y), stitch_col, dash, gap)
	# Left & right vertical running stitches
	_draw_dashed_seg(Vector2(r.position.x, r.position.y + corner), Vector2(r.position.x, r.end.y - corner), stitch_col, dash, gap)
	_draw_dashed_seg(Vector2(r.end.x, r.position.y + corner), Vector2(r.end.x, r.end.y - corner), stitch_col, dash, gap)

func _draw_dashed_seg(a: Vector2, b: Vector2, col: Color, dash: float, gap: float) -> void:
	var total := a.distance_to(b)
	if total <= 1.0:
		return
	var dir := (b - a) / total
	var d := 0.0
	while d < total:
		var seg_end := minf(d + dash, total)
		draw_line(a + dir * d, a + dir * seg_end, col, 1.6, true)
		d += dash + gap
