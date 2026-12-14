# Reproducible Godot 4.7.2 2D-only stripped Android export template build profile for Half-Stitch.
# Uses an explicit module allowlist (modules_enabled_by_default="no") and strips 3D, Vulkan,
# 2D/3D Physics, Navigation, XR, Advanced GUI, ICU/HarfBuzz, Video, Networking, and unused
# image/audio decoders while keeping everything Half-Stitch uses:
#   - 2D Control & CanvasItem rendering (GL Compatibility / GLES3)
#   - GDScript 2.0 + JSON + i18n CSV/Translation
#   - TextServerFallback + FreeType (variable fonts + embolden + all 7 Latin locales)
#   - OGG Vorbis (BGM) + core WAV (SFX) + WebP / core PNG textures
#
# Build command (from a Godot 4.7.2-stable checkout):
#   git apply path/to/half_stitch/tools/godot_android_jni_terminate_uaf.patch
#   ANDROID_HOME="$ANDROID_HOME" \
#   ANDROID_NDK_ROOT="$ANDROID_NDK_ROOT" \
#   JAVA_HOME="$JAVA_HOME" \
#   scons platform=android target=template_release arch=arm64 \
#     profile=path/to/half_stitch/tools/godot_android_2d_custom.py \
#     generate_apk=yes -j$(nproc)
#   python3 path/to/half_stitch/tools/patch_android_lifecycle.py

target = "template_release"
debug_symbols = "no"
optimize = "size"
lto = "full"
deprecated = "no"
brotli = "no"

# Pure 2D GL Compatibility game: strip 3D, Vulkan, Physics, Navigation, XR & unused Editor/Rich GUI
disable_3d = "yes"
disable_advanced_gui = "yes"
disable_physics_2d = "yes"
disable_physics_3d = "yes"
disable_navigation_2d = "yes"
disable_navigation_3d = "yes"
disable_xr = "yes"
vulkan = "no"
opengl3 = "yes"
minizip = "yes"  # required by Android APK asset reader

# Allowlist only the 6 modules Half-Stitch actually uses at runtime
# (PNG, WAV, JSON, Translation, and core 2D/Control nodes are built into core/scene)
modules_enabled_by_default = "no"
module_gdscript_enabled = "yes"
module_freetype_enabled = "yes"
module_text_server_fb_enabled = "yes"
module_ogg_enabled = "yes"
module_vorbis_enabled = "yes"
module_webp_enabled = "yes"
