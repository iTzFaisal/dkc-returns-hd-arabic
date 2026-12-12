# Donkey Kong Country Returns HD — Arabic Translation / تعريب دونكي كونغ كنتري ريترنز HD

<div dir="rtl">

تعريب غير رسمي كامل لنصوص لعبة **Donkey Kong Country Returns HD** على نينتندو سويتش: القوائم والخيارات والرسائل
وأسماء المراحل والعوالم ومتجر كرانكي كونغ والمعارض، بخط عربي يناسب أسلوب اللعبة.

**⬇️ [حمّل التعريب من صفحة الإصدارات](../../releases/latest)**

</div>

An unofficial fan Arabic localization of **Donkey Kong Country Returns HD** (Nintendo Switch). It replaces the game's
**English** text (US and UK): menus, options, messages, level and world names, Cranky Kong's shop, galleries and
help screens. 763 unique strings (about 3,400 text entries) translated, Arabic glyphs added to the game's fonts.

> This project contains **no game files**. You need your own copy of the game: the installer builds the mod from it.
> Not affiliated with or endorsed by Nintendo, Retro Studios or Forever Entertainment.

|           |                                                              |
| --------- | ------------------------------------------------------------ |
| Game      | Donkey Kong Country Returns HD (`01009D901BC56000`)          |
| Version   | **1.1.0** (the installer refuses other versions)             |
| Language  | System language **English** (American or British)           |
| Tested on | Eden emulator                                                |

## Install

1. Download `DKCR-HD-Arabic.zip` from [Releases](../../releases/latest) and extract it.
2. Double-click `DKCR-HD-Arabic.exe`. It finds Eden, your keys and your game (Eden's game folders, NAND, or NSPs
   next to the program), checks that you have update 1.1.0 and builds the mod from your copy (a minute or two).
3. In Eden: right-click the game → **Properties** → **Add-Ons** → make sure **iTzFaisal-Arabic** is checked.
4. Set the system language to **English** and start the game.

Other emulators or a console: run `DKCR-HD-Arabic.exe --out <folder>` and copy the `romfs` folder it writes to the
emulator's mod folder (Ryujinx: Open Mods Directory) or to `sd:/atmosphere/contents/01009D901BC56000/romfs`
(console: untested). Linux/macOS: `uv run installer/install.py` from the source code.

To uninstall, untick or delete the `iTzFaisal-Arabic` mod folder. No game file is modified.
More details and troubleshooting: [docs/INSTALL.md](docs/INSTALL.md).

<div dir="rtl">

## طريقة التثبيت

1. حمّل الملف `DKCR-HD-Arabic.zip` من [صفحة الإصدارات](../../releases/latest) وفك ضغطه.
2. شغّل `DKCR-HD-Arabic.exe` بنقرة مزدوجة. سيعثر على Eden وعلى مفاتيحك ولعبتك، ويتأكد من وجود التحديث 1.1.0،
   ثم يبني التعريب من نسختك خلال دقيقة أو دقيقتين.
3. في Eden: انقر بالزر الأيمن على اللعبة ← **Properties** ← **Add-Ons**، وتأكد أن **iTzFaisal-Arabic** مفعّل.
4. اجعل لغة النظام **الإنجليزية** وشغّل اللعبة.

لإزالة التعريب ألغِ تفعيله أو احذف مجلده. التعريب مبني على الإصدار **1.1.0** من اللعبة.

</div>

## Status

- All of the game's English localization text is translated (machine-assisted translation by Claude, reviewed for
  consistency with a fixed glossary and style guide; corrections are welcome).
- Checked in-game (Eden): title screen, update popup, game select (copy/erase), Modern/Original mode screen, start
  menu, options (audio, controls, HD rumble), level 1-1 with its pause menu and level title.
- **Not yet checked in-game:** world maps, Cranky's shop dialogue, Super Guide, game over, level results, galleries,
  Time Attack / Turbo Attack, multiplayer and GameShare screens.
- Left in English: the logo and the credits (job titles and names are hard-coded in the credits screens).
- No images needed translation: the game's menus use icons only.

Found a mistake? Open an issue with a screenshot.

## Build from source

Requires [uv](https://docs.astral.sh/uv/), your own NSPs (base + update 1.1.0) and keys.

```sh
uv sync
cd work && uv run python romfs_dump.py --title-id 01009D901BC56000 --nsp <folder with your NSPs> --out rom   # your RomFS
uv run python work/exefs_dump.py                 # main.nso, for generating Unity type layouts
uv run tools/extract_text.py                     # text/en.json (git-ignored)
uv run tools/check_ar.py ... text/ar_*.json      # exact options in AGENTS.md
uv run tools/build_mod.py                        # -> dist/payload + dist/iTzFaisal-Arabic (tested build)
uv run tools/build_release.py                    # -> dist/DKCR-HD-Arabic.zip (installer)
```

## Edit the translation

| What | Where |
|---|---|
| Text | `text/ar_NN.json` (entry id → Arabic), rules in [`text/GUIDE.md`](text/GUIDE.md) |
| Corrections | `text/fixups.json` |
| Names glossary | `text/glossary_names.json` |

Keep every token (`[A]`, `<scale=..>`, `$1`, `\ALT` ...), and do not add lines or make lines longer than the English.

## How it works

- The game is a Unity (IL2CPP) port. All its text lives in one `Localization` object in `resources.assets`; the
  tools read and write it byte-exactly and replace the two English slots.
- TextMeshPro does not shape Arabic, so the build converts the text to Arabic presentation forms in visual
  (right-to-left) order. Arabic SDF glyphs, rendered from Baloo Bhaijaan 2, are added to the game's four Latin
  font atlases, so the game's own outline and shadow styles apply to them.
- The release ships only this Arabic text and these glyphs. The installer reads your own NSPs, checks the game
  version by SHA-256, applies them to your `resources.assets` and verifies the result byte for byte.

## License

- Translations and tools: [CC BY-NC-SA 4.0](LICENSE). You may share and adapt them non-commercially, with credit and under the same license.
- `fonts/BalooBhaijaan2.ttf`: SIL Open Font License 1.1, see [`fonts/BalooBhaijaan2-OFL.txt`](fonts/BalooBhaijaan2-OFL.txt).
- _Donkey Kong Country Returns HD_, its characters and names are trademarks of Nintendo. This is an unofficial fan project.
