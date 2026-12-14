# Reproducible Godot 4.7.2 2D-only stripped iOS export template build profile for Folkstitch.
# Mirrors tools/godot_android_2d_custom.py: explicit module allowlist (modules_enabled_by_default="no")
# and strips 3D, Vulkan, Metal/RD, SDL, 2D/3D Physics, Navigation, XR, Advanced GUI, ICU/HarfBuzz,
# Video, Networking, and unused decoders while keeping everything Folkstitch uses on iOS:
#   - 2D Control & CanvasItem rendering (GL Compatibility / GLES3)
#   - GDScript 2.0 + JSON + i18n CSV/Translation
#   - TextServerFallback + FreeType (variable fonts + embolden + all 7 Latin locales)
#   - OGG Vorbis (BGM) + core WAV (SFX) + WebP / core PNG textures
#
# Build command on macOS (from a Godot 4.7.2-stable checkout):
#   scons platform=ios target=template_release arch=arm64 \
#     profile=path/to/half_stitch/tools/godot_ios_2d_custom.py -j$(sysctl -n hw.ncpu)

target = "template_release"
debug_symbols = "no"
optimize = "size"
lto = "thin"
deprecated = "no"
brotli = "no"

# Pure 2D GL Compatibility game: strip 3D, Vulkan, Metal/RD, SDL, Physics, Navigation, XR & Editor GUI
disable_3d = "yes"
disable_advanced_gui = "yes"
disable_physics_2d = "yes"
disable_physics_3d = "yes"
disable_navigation_2d = "yes"
disable_navigation_3d = "yes"
disable_xr = "yes"
vulkan = "no"
metal = "no"
opengl3 = "yes"
sdl = "no"
minizip = "yes"

# Allowlist only the 6 modules Folkstitch actually uses at runtime
modules_enabled_by_default = "no"
module_gdscript_enabled = "yes"
module_freetype_enabled = "yes"
module_text_server_fb_enabled = "yes"
module_ogg_enabled = "yes"
module_vorbis_enabled = "yes"
module_webp_enabled = "yes"
