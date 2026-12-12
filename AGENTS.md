# Donkey Kong Country Returns HD (Switch) Arabic mod

<!-- Project memory for future sessions. Keep it current: commands, data flow, what breaks. -->

Title `01009D901BC56000`, game version **1.1.0** (update `01009D901BC56800`, v65536, US NSP).
Replaces **English** with Arabic: text, fonts, menu images with baked text. Mod name `iTzFaisal-Arabic`.
Follow `text/GUIDE.md` for any text. Scope agreed: text + fonts, baked-text images, in-game Eden testing, GitHub release.

The user's NSPs live in `Donkey Kong Country Returns HD (NSP)(eShop)/` inside the repo (git-ignored, never touch).

## Engine
- Unity 6000.0.28f1, IL2CPP (`Data/Managed/Metadata/global-metadata.dat`), URP, TextMeshPro, DOTween, Animancer.
  No third-party localization plugin: the game has its own.
- RomFS: `Data/level0..86`, `sharedassets*.assets(.resS/.resource)`, `resources.assets`, `globalgamemanagers`,
  movies in `Data/StreamingAssets/movies/*.mp4`.
- NCAs use NCA compression (LZ4): `work/romfs_dump.py` / `work/switchfs.py` handle it (fixed this session, also in
  the skill). `work/exefs_dump.py` -> `work/exefs/main.nso` (decompressed) for typetree generation.
- Typetrees are stripped: `tools/unityenv.py` loads UnityPy with TypeTreeGeneratorAPI on main.nso +
  global-metadata.dat, **backend "AssetStudio"** (AssetsTools fails on every class). `[SerializeReference]` fields
  are NOT generated: parse those by hand (Localization, LocalizationTargetFontSet).

## Text: `resources.assets` MonoBehaviour pathID 22815 `dk3ds.Localization` (2.7 MB, all languages)
- `tools/locdb.py` reads/writes it byte-identically. 15 language slots of `LanguageData` (SerializeReference):
  0 EN-US, 1 FR(caps), 2 ES(caps), 3 DE, 4 IT, 5 null, 6 JA, 7 EN-UK, 8 FR, 9 ES(caps), 10 NL, 11 PT-BR, 12 zh-Hans,
  13 zh-Hant, 14 KO. Replace slots **0 and 7**. Each has 1321 items in the same order;
  `MultipleLanguageDataItem` = variants (key + list of item refs), `SingleLanguageDataItem` = text, u32 key,
  category (`*`, `Core`, `*_1`...), u32, u32. Texts `\xxxxxxxx\yyyyyyyy` / `\\name` are references: keep as is.
- English: 1950 entries per slot, 871 unique strings, ~26k chars. Tokens: TMP tags `<scale=..>`, `<space=..>`,
  `<line=..>`; button glyph tokens `[A]`, `[B]`, `[X]`, `[L+R]`, `[NoOrbA]`... followed by U+3000.
- Credits staff names are hardcoded in TMP components (level4 + resources.assets): stay Latin.

## Fonts
- `LocalizationTargetFontSet` (12, resources.assets 22816-22827) map font group -> TMP_FontAsset + materials
  (SerializeReference list). Group 0 = all Latin languages (Indy* fonts), 1 = JA (FOT-RodinWanpaku), 2 = KO
  (AsiaKCM), 3 = zh-Hans (DFP_GB), 4 = zh-Hant (DFPT).
- TMP font assets are static SDF (AtlasPopulationMode 0, SDFAA 4165, padding 6, Alpha8 atlas, point size 80 for
  Indy small), empty `m_FallbackFontAssetTable`.
- TMP does not shape Arabic: pre-shape to presentation forms + visual order in the build (`build_mod.visual`,
  TOKEN_RE keeps `<..>`, `[..]`, `$N`, `\ALT`, `\b0013bc9`, `\pdkb_icon`, `\start_button_32` atomic).
- `tools/tmpfont.py` adds Arabic to the 4 group-0 font assets (22844 small, 22843 big, 22833 CartIndy, 22837 ADMSB):
  atlas grown upwards (x2, ADMSB x4), SDF alpha = 0.5 + d/(2*(pad+1)) (measured), glyph rect = ink box, cell =
  rect + pad. `_TextureHeight` updated in every material using the atlas. Re-encode of the original atlas is
  asserted byte-identical (UnityPy handles the Switch swizzle). Font: Baloo Bhaijaan 2 wght 800, alef = 1.05 x cap.
- Fonts have no U+0020 entry: TMP synthesizes spaces (preview.py mimics it).
- PROVEN IN EDEN (phase 4): title screen, Heads-up popup, Select Game menu - joined, RTL, outline/shadow materials
  work on the new glyphs, button icons `[L+R]` / `[A]` stay correct.

## Images
- No baked English to redraw: resources.assets UI atlases, controller/device atlases, and every texture in
  sharedassets*/level* with a sign/logo/text-like name (`work/tex_names.tsv`) were checked: pictograms, button icons,
  "KONG" tiles/hut sign (game names, keep) and the title logo (keep) only.
- Credits job titles ("Producers", "Game Director", "Special Thanks"...) are hardcoded TMP m_text (resources.assets,
  level4), not in Localization: translating them needs TMP component patches (TODO, optional).
  `work/scan_tmp.py <files>` lists TMP texts with English on GameObjects without a localization component (most are
  placeholders overwritten at runtime; verify in Eden). Typetree generator overflows (StackOverflow) on some class
  when reading every MonoBehaviour: read headers with plain UnityPy, generate nodes only for the classes needed.

## Running the tools
- Run from the repo root with `uv run` and `PYTHONUTF8=1`. Write scripts containing Arabic with a file tool, not
  shell heredocs.
```sh
uv run tools/build_mod.py [--proof]       # -> dist/iTzFaisal-Arabic/romfs/Data/resources.assets
uv run tools/preview.py out.png "نص" [--font 22843]   # renders through the BUILT font asset
# translation check (\x5c = backslash: Windows argv eats doubled backslashes); must show 0 errors
uv run tools/check_ar.py --tokens '<[^<>]*>|\[[^\[\]]*\]|\$\d|\x5cALT|\x5cb0013bc9|\x5cpdkb_icon|\x5cstart_button_32' --charset fonts/charset.txt --allow-latin "KONG,DK,P1,P2,1P,2P,Joy-Con,Nintendo,Switch,GameShare,amiibo,HD,W**,Remote,K,O,N,G,UNUSED" text/ar_*.json
uv run tools/make_charset.py          # fonts/charset.txt (what translators may use)
uv run python work/deploy.py --title-id 01009D901BC56000 --mod dist/iTzFaisal-Arabic --game "Donkey Kong Country Returns HD (NSP)(eShop)/Donkey Kong Country Returns HD [01009D901BC56000][v0].nsp" --wait 45
uv run python work/ctl.py q+e 6 shot:name   # L+R, wait, screenshot -> work/shots/
cd work && uv run python -u romfs_dump.py --title-id 01009D901BC56000 --nsp "../Donkey Kong Country Returns HD (NSP)(eShop)" --list
cd work && uv run python -u romfs_dump.py ... --out rom --grep '<regex>'
```

## Data flow
- `work/rom` (dump, game version 1.1.0) -> `text/en.json` -> `text/chunk_NN.json` ->
  `text/ar_NN.json` (+ `text/fixups.json`) -> `work/out` -> `dist/`.
- Edit `text/` or `tools/`, never `work/out` or `dist/`.
- `work/`, `text/en.json`, `text/chunk_*.json` are game content: git-ignored, never committed or published.

## Easy to break
- Keep Arabic in logical order in JSON; the builder shapes and reverses. Don't pre-shape, and don't add RLM/LRM or kashida.

## Release model (never ship resources.assets: it holds all other languages, UI, licensed font atlases)
- `tools/build_mod.py` -> `dist/payload` (our content only: shaped Arabic keyed by slot+id, Arabic SDF atlas rows
  as PNG + glyph records, TMP_FontAsset nodes, manifest with input/output SHA-256), then runs
  `installer/patcher.apply` on work/rom/Data -> dist/iTzFaisal-Arabic (the Eden test build).
- `installer/install.py` (+ patcher, locdb, switchfs) finds Eden/keys/NSPs/NAND, extracts resources.assets(+.resS)
  from the user's 1.1.0, checks SHA-256, applies the payload, verifies the output SHA-256, installs to
  `load/01009D901BC56000/iTzFaisal-Arabic`. Output verified byte-identical to the tested build (source + frozen exe).
- `tools/build_release.py` -> `dist/DKCR-HD-Arabic.zip` (PyInstaller one-file; needs --collect-all UnityPy,
  texture2ddecoder, fmod_toolkit, archspec). Test: unzip to an empty folder, run with `--out`, cmp with dist build.
- License: CC BY-NC-SA 4.0 (same as smp-jamboree-arabic), font OFL.

## Status
- Text: all 763 strings translated (text/ar_00..02.json, 0 checker errors), build reports 0 untranslated.
- Checked in Eden (full build): title, Heads-up popup, Select Game (+ erase/copy buttons), Modern/Original mode
  screen (multi-line paragraph keeps line order), Start Game menu, Options, Audio, Controls, intro cutscene (no
  text), 1-1 pause menu + level title. All correct.
- Not yet checked: world map, Cranky's shop dialogue, Super Guide popup, game over, level clear/summary, galleries,
  Time Attack/Turbo, multiplayer screens, credits (job titles hardcoded English: TODO optional).

## Testing in the emulator
- Screenshots from ctl.py sometimes appear a moment after it returns: read them in a separate call.
- Isolated Eden only (`work/eden_test`, made by mkeden.py). Never automate the user's own Eden profile.
- `work/eden_test` holds copied keys: delete it when finished (deleted after v1.0; recreate with
  `uv run python work/mkeden.py --title-id 01009D901BC56000`). Close only the TEST eden.exe (match its path),
  never every eden.exe.
- v1.0 released: https://github.com/iTzFaisal/dkc-returns-hd-arabic (release v1.0, game 1.1.0).
