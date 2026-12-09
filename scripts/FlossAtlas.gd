class_name FlossAtlas
extends RefCounted

## Studio-photographed craft texture registry for Half-Stitch.
## Loads crisp high-DPI photographed textures for the pale oak desk, beechwood embroidery hoop
## (with real 14-count woven Aida cloth & machined brass screw), 7-dye notched maple bobbins,
## 7-dye macro 6-strand twisted embroidery floss stitches, and pre-baked silhouette/aura masks.

const OAK_TABLE := preload("res://assets/textures/oak_table.jpg")
const EMBROIDERY_HOOP := preload("res://assets/textures/embroidery_hoop.png")
const BRASS_NEEDLE := preload("res://assets/textures/brass_needle.png")
const SIL_HOOP := preload("res://assets/textures/sil_hoop.png")
const SIL_BOBBIN := preload("res://assets/textures/sil_bobbin.png")
const SIL_STITCH := preload("res://assets/textures/sil_stitch.png")
const BOBBIN_GLOW := preload("res://assets/textures/bobbin_glow.png")

## Exact normalized interior Aida cloth rectangle inside slim-rim native-transparent embroidery_hoop.png
const HOOP_CLOTH_RECT_NORM := Rect2(0.057, 0.085, 0.882, 0.872)

const STITCH_TEXTURES := {
	"R": preload("res://assets/textures/stitch_R.png"),
	"B": preload("res://assets/textures/stitch_B.png"),
	"G": preload("res://assets/textures/stitch_G.png"),
	"Y": preload("res://assets/textures/stitch_Y.png"),
	"K": preload("res://assets/textures/stitch_K.png"),
	"T": preload("res://assets/textures/stitch_T.png"),
	"W": preload("res://assets/textures/stitch_W.png"),
}

const BOBBIN_TEXTURES := {
	"R": preload("res://assets/textures/bobbin_R.png"),
	"B": preload("res://assets/textures/bobbin_B.png"),
	"G": preload("res://assets/textures/bobbin_G.png"),
	"Y": preload("res://assets/textures/bobbin_Y.png"),
	"K": preload("res://assets/textures/bobbin_K.png"),
	"T": preload("res://assets/textures/bobbin_T.png"),
	"W": preload("res://assets/textures/bobbin_W.png"),
}

static func get_oak_table() -> Texture2D:
	return OAK_TABLE

static func get_hoop_texture() -> Texture2D:
	return EMBROIDERY_HOOP

static func get_floss_texture(color_code: String) -> Texture2D:
	return STITCH_TEXTURES.get(color_code, STITCH_TEXTURES["R"])

static func get_bobbin_texture(color_code: String) -> Texture2D:
	return BOBBIN_TEXTURES.get(color_code, BOBBIN_TEXTURES["R"])

## Pre-baked pure-white silhouette masks & golden selection aura (zero runtime CPU loops,
## safe under mobile VRAM compression, and single-pass rendering in _draw).
static func get_bobbin_silhouette() -> Texture2D:
	return SIL_BOBBIN

static func get_bobbin_glow() -> Texture2D:
	return BOBBIN_GLOW

static func get_hoop_silhouette() -> Texture2D:
	return SIL_HOOP

static func get_stitch_silhouette() -> Texture2D:
	return SIL_STITCH

static func get_brass_needle() -> Texture2D:
	return BRASS_NEEDLE
