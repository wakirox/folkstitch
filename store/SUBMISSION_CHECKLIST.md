# Folkstitch Store Submission Checklist (Apple App Store & Google Play)

Package / Bundle ID: `app.wakirox.folkstitch`
Business Model: **100% Free, Open Source, Offline, Zero Ads, Zero Data Collected**

---

## 1. Before Publishing on Either Store (Web Pages on `wakirox.app`)
1. Create two WordPress pages on `wakirox.app` using the ready-to-paste HTML files:
   - `https://wakirox.app/folkstitch/privacy` -> paste `store/wordpress/privacy_policy.html`
   - `https://wakirox.app/folkstitch/support` -> paste `store/wordpress/support_page.html`
2. Replace `YOUR_SUPPORT_EMAIL@wakirox.app` with your real monitored support email address (Apple App Review checks that the Support URL loads publicly without login and provides a real contact method!).
3. Once shipped, make the GitHub repo public (and optionally rename `wakirox/half_stitch` -> `wakirox/folkstitch` so the links in the WordPress pages resolve cleanly!).

---

## 2. Apple App Store Connect (iOS & iPadOS)
Apple is strict on metadata, compliance flags, and icons. Here is everything verified and everything you still click in App Store Connect / Xcode:

### Already Configured in Project
- [x] **App Name & Bundle ID:** `Folkstitch` / `app.wakirox.folkstitch`
- [x] **1024x1024 Opaque RGB App Icon:** `assets/icons/app_icon_1024.png` (also copied at `store/app_store/icon_1024x1024.png`)
- [x] **Export Compliance (`ITSAppUsesNonExemptEncryption`):** Explicitly set to `<false/>` in `export_presets.cfg` `application/additional_plist_content` (prevents "Missing Compliance" hold on every TestFlight/App Store upload).
- [x] **No Unused Permissions / No File Sharing Bloat:** `accessible_from_files_app=false`, `accessible_from_itunes_sharing=false`, no camera/mic/location/tracking descriptions needed.
- [x] **Universal iPhone + iPad Screenshots Ready:**
  - iPhone 6.9" (`1320x2868`): `store/app_store/screenshots_iphone_6_9_1320x2868/01..06.png`
  - iPad 13" (`2064x2752`): `store/app_store/screenshots_ipad_13_2064x2752/01..06.png`

### Steps to Complete on macOS / App Store Connect
- [ ] **Run the 1-Command Mac Build Script:**
  - `bash tools/build_ios_mac.sh` (auto-detects your Apple Team ID from Keychain, exports the Godot 4.7 Xcode project, removes unused empty `NS*UsageDescription` keys to prevent `ITMS-90683`, validates `Info.plist` & `PrivacyInfo.xcprivacy` with `plutil -lint`, and opens Xcode)
  - Or `bash tools/build_ios_mac.sh --archive` to archive & export a signed TestFlight `.ipa` directly via `xcodebuild`!
  - *(Pass `--team-id YOUR_TEAM_ID` if you have multiple signing teams in Keychain.)*
- [ ] **Verify `PrivacyInfo.xcprivacy` in Xcode:** Already verified valid (declares FileTimestamp, SystemBootTime, DiskSpace, `NSPrivacyTracking = false`). In Xcode Organizer you can still click `Generate Privacy Report` on your archive to double-check.
- [ ] **App Privacy Label:** Select **"No, we do not collect data from this app"** -> displays Apple's clean **"Data Not Collected"** badge!
- [ ] **Age Rating Questionnaire:** Answer **None** to all violence/gambling/user-content/web-access prompts -> receives **`4+`** rating.
- [ ] **URLs:** Enter `https://wakirox.app/folkstitch/support` (Support URL) and `https://wakirox.app/folkstitch/privacy` (Privacy Policy URL).
- [ ] **App Review Notes (Helpful for fast approval):**
  > *"Folkstitch is a 100% offline, free, open-source cross-stitch puzzle game with no accounts, no login, no ads, and no network requests. All 128 levels across 10 heritage collections are immediately playable."*
- [ ] **TestFlight Smoke Test:** Install on a physical iPhone (and iPad if available) to confirm haptics, audio, edge-to-edge safe areas, and back-gestures feel crisp before clicking Submit for Review.

---

## 3. Google Play Console (Android)

### Already Verified on Our Build
- [x] **Package ID:** `app.wakirox.folkstitch`
- [x] **Target SDK:** `target_sdk="36"` (Android 16, required for new apps!)
- [x] **16 KB Native ELF Alignment:** Verified `0x4000` alignment on both `libgodot_android.so` and `libc++_shared.so`.
- [x] **DEX Size (Feb 2027 Requirement):** `classes.dex` is `4.90 MB` (well below `10 MB` app / `50 MB` game R8 thresholds).
- [x] **Minimal Permissions:** Only `android.permission.VIBRATE` (zero internet, zero storage, zero ad ID!).
- [x] **Store Graphics Ready:**
  - App Icon (`512x512` RGB PNG): `store/google_play/icon_512x512.png`
  - Feature Graphic (`1024x500` RGB PNG): `store/google_play/feature_graphic_1024x500.png`
  - Phone Screenshots (`1080x1920` RGB PNG): `store/google_play/screenshots_phone_1080x1920/01..06.png`

### Steps to Complete in Google Play Console
- [ ] **Generate a Fresh Production Upload Keystore:** Create a dedicated `folkstitch_upload.keystore` with a strong password, store it securely outside the repo (with an encrypted backup!), and enroll in **Google Play App Signing**.
- [ ] **Build Release `.aab`:** Export using the `Android Play Store (AAB)` preset (`export_format=1`). *(Note: if using our stripped 2D custom template, build `armeabi-v7a` alongside `arm64-v8a` or disable `armeabi-v7a` in the AAB preset since modern Play devices are 64-bit `arm64-v8a`.)*
- [ ] **Data Safety Form:** Declare **"No"** to *"Does your app collect or share any of the required user data types?"* and link `https://wakirox.app/folkstitch/privacy`.
- [ ] **Advertising ID Declaration:** Select **"No"** (Folkstitch uses no ads or advertising ID).
- [ ] **Content Rating (IARC):** Complete questionnaire -> receives **Everyone / PEGI 3**.
- [ ] **Closed Testing (Personal Accounts Created After Nov 13, 2023):** If your Play Console account is a newer personal account, Google requires **12 opted-in testers on real Android devices for 14 consecutive days** in a Closed Test track before applying for Production access. (Organization accounts skip this gate.)
- [ ] **Localized Listings:** Paste the 7-language titles, short descriptions, and full descriptions from `store/STORE_COPY_7_LANGUAGES.md`.

---

## 4. Post-Launch WordPress Updates (`www.wakirox.app`)

Already live:
- [x] English post (`https://www.wakirox.app/folkstitch/`, Post `1701`, category `Apps`, WebP assets `1704..1715`)
- [x] Privacy Policy `#folkstitch` anchors added to EN (`Page 1511`) and IT (`Page 1519`)

Once App Store & Google Play links are live:
- [ ] **Link Italian Translation (Polylang):** In WP Admin -> Posts -> Post `1701` (`Folkstitch`), click `+` under the Italian flag (`IT`) to create the linked Italian post (category `App`, slug `folkstitch-gioco`), then fill in the Italian blocks + `/it/informativa-privacy/#folkstitch` link + store badges via WP REST API.
- [ ] **Add Store Badges to `/folkstitch/` & `/it/folkstitch-gioco/`:** Insert the App Store (`media 1496`) and Google Play (`media 1498`) badges, `store-links`, and JSON-LD `downloadUrl`.
- [ ] **Add Folkstitch to Homepage Apps List (`Page 1509` EN & `Page 1518` IT):** Append a Folkstitch `.app-card` block inside `#apps` (icon `1704`, peek screenshot `1706`, link to `/folkstitch/` / `/it/folkstitch-gioco/`) and add Folkstitch to the homepage JSON-LD `"owns"` array on both pages.
