# Folkstitch

A quiet, tactile cross-stitch logic puzzle inspired by traditional folk embroidery from around the world, built with Godot 4.7.

![Folkstitch](store/google_play/feature_graphic_1024x500.png)

- **Website:** https://www.wakirox.app/folkstitch/
- **App Store (iPhone & iPad):** https://apps.apple.com/app/folkstitch/id6845657069
- **Google Play (Android):** https://play.google.com/store/apps/details?id=app.wakirox.folkstitch

## About the Game

Drag wooden bobbins diagonally across woven linen to lay half-stitches (`/`), then cross them along the opposite diagonal (`\`) with matching thread to lock plump `X` stitches into timeless geometric motifs. No timers, no ads, no accounts, no network requests, and 100% playable offline.

### Highlights
- **308 handcrafted patterns across 14 heritage collections:** Romania (*Ia Românească*), Japan (*Kogin & Wagara*), Norway (*Selbu & Hardanger*), Mexico (*Wixárika & Mazahua*), Morocco (*Tarz el Fassi*), Ukraine (*Vyshyvanka*), Peru (*Andean Textiles*), Greece (*Aegean Cross-Stitch*), India (*Phulkari & Kutch*), Italy (*Reticella Lace*), Hungary (*Matyó & Kalocsa*), Scotland (*Highland Tartan*), Portugal (*Azulejo & Viana*), and the 32-pattern *Master Loom*.
- **Tactile craft mechanics:** Variegated multi-tone floss, Reticella openwork cutwork bridges, pearl-headed steel sewing pins, obsidian contrast beads, gold beads, tailor's chalk dye dots, and 2X/4X mirror needles.
- **Offline Daily Star:** A fresh Medium or Hard procedural motif every day across 7 craft modes, generated locally with zero internet access.
- **15 regional soundtracks & 7 languages:** English, Romanian, German, French, Spanish, Italian, and Portuguese (switchable live in Settings).
- **Privacy-first:** Zero data collection, zero analytics, and zero third-party SDKs. Progress stays on-device in `user://progress.json`.

## Running & Testing Locally

### Requirements
- [Godot Engine 4.7.2 (stable)](https://godotengine.org/) (GL Compatibility renderer)
- Python 3.12+ (for `gdlint` and level/translation generators)

### Open in Godot
1. Clone the repository:
   ```bash
   git clone https://github.com/wakirox/folkstitch.git
   cd folkstitch
   ```
2. Open `project.godot` in Godot 4.7.2 and run `scenes/Main.tscn`.

### Quality Gate & Tests
Run the full lint, strict GDScript compile check, regression suite, 308/308 solvability checks, memory-soak test, and ObjectDB leak check:

```bash
pip install gdtoolkit
bash tools/check_all.sh
```

## Project Structure
- `scenes/`: Entry scene (`Main.tscn`)
- `scripts/`: Core game logic, adaptive portrait/landscape UI, procedural board renderer, audio manager, and `DailyStarGenerator.gd`
- `assets/`: Linen/wood/bobbin textures, 308 puzzle definitions (`assets/data/levels.json`), procedural regional audio, Open Font License typography (`Lora`, `Nunito`), and 7-language translations
- `tests/`: Automated regression, solvability, layout, and memory-soak tests
- `tools/`: Level/audio/translation builders, 2D-stripped Godot mobile build profiles, and `check_all.sh`

## Credits & Third-Party Notices
- **Engine:** [Godot Engine](https://godotengine.org/) (MIT License)
- **Fonts:** [Lora](https://fonts.google.com/specimen/Lora) and [Nunito](https://fonts.google.com/specimen/Nunito) (SIL Open Font License 1.1)
- **Cultural motifs:** Traditional folk embroidery patterns referenced are historical public-domain cultural heritage.

## License

This project is licensed under the [MIT License](LICENSE).
