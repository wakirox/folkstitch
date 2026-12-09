# Half-Stitch Engineering & Quality Rules

## Targets & Engine
- **Engine**: Godot `4.7.2.stable` (GDScript 2.0, GL Compatibility renderer).
- **Platforms**: Android & iOS (including slim-cover & near-square unfolded foldables), plus Web preview.
- **Battery & Frame Pacing**: Keep `application/run/low_processor_mode=true` and `application/run/max_fps=60` in `project.godot`. Never add unconditional per-frame `queue_redraw()` loops; gate `_process()` on `is_visible_in_tree()` and active animation state.

## Standing Verification Rules (Mandatory Before Commit/PR)
1. **Every bug fix or review finding MUST add a named regression test**:
   - Add an isolated `test_reg_XX_<short_name>` test to `tests/test_regressions.gd` reproducing the bug and asserting the fix.
2. **Run the unified quality gate**:
   - `bash tools/check_all.sh` MUST exit `0` (`gdlint`, Godot strict Error-level compile check, all regression + 50-cycle memory-soak tests, and 0 ObjectDB/Resource exit leaks).
3. **Visual / UI changes**:
   - Run `tests/audit_and_capture.gd` under `cage` (OpenGL3) and inspect changed screenshots directly.
   - Maintain `>= 20px` logical UI font floor, `>= 48px` touch targets, WCAG AA contrast (`>= 4.5:1` normal / `>= 3.0:1` large), and zero horizontal/vertical overflow across phone, narrow 360px, foldable cover (`320x800`), foldable inner (`820x940` & `940x820`), and tablet viewports.
4. **Localization & Copy**:
   - Zero em-dashes anywhere in game text or `assets/i18n/translations.csv`.
   - Zero raw backslashes in `translations.csv` (Godot CSV unescapes them).
   - Keep all 7 locales (`en, ro, de, fr, es, it, pt`) complete via `tools/build_translations.py`.
5. **Android Memory & Frame Profiling (Perfetto)**:
   - Capture traces on an attached Android device/emulator via `python3 tools/capture_perfetto.py --launch --duration 30` (use `--no-heapprofd` on release APKs; debuggable APKs capture full native `heapprofd` callstacks).
6. **Repo Hygiene**:
   - Never commit `build/`, `.godot/`, `*.apk`, `*.aab`, `*.ipa`, `*.keystore`, `export_credentials.cfg`, plaintext signing passwords, or absolute host paths in `export_presets.cfg`.
