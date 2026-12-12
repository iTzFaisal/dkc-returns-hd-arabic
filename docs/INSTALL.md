# iTzFaisal-Arabic — تعريب Donkey Kong Country Returns HD

## العربية

<div dir="rtl">

تعريب كامل لنصوص لعبة **Donkey Kong Country Returns HD** على محاكي **Eden**. يحل التعريب محل اللغة الإنجليزية:
إذا كانت لغة النظام في المحاكي إنجليزية، تظهر اللعبة بالعربية مباشرة.

### المتطلبات

- اللعبة مضافة إلى Eden وتعمل، **مع تحديث 1.1.0**.
- مفاتيح جهازك (`prod.keys`) مثبتة في Eden كالمعتاد.

### التثبيت

1. حمّل `DKCR-HD-Arabic.zip` وفك الضغط.
2. شغّل `DKCR-HD-Arabic.exe` بنقرة مزدوجة.
   سيعثر البرنامج تلقائيًا على Eden وعلى اللعبة، ثم يبني التعريب من نسختك خلال دقيقة أو دقيقتين.
3. في Eden: انقر بزر الفأرة الأيمن على اللعبة ← Properties ← Add-Ons، وتأكد أن **iTzFaisal-Arabic** مفعّل.
4. اجعل لغة النظام إنجليزية: Emulation ← Configure ← System ← Language ← **English**.

إذا لم يعثر البرنامج على اللعبة، ضع ملفي الـ NSP (اللعبة الأساسية والتحديث) بجانب البرنامج وشغّله مرة أخرى،
أو اسحب الملفين وأفلتهما فوقه.

لا يحتوي هذا التعريب على أي ملف من ملفات اللعبة: البرنامج يبني ملف التعريب من نسختك أنت.

</div>

---

## English

Full Arabic translation of the text of **Donkey Kong Country Returns HD** for the **Eden** emulator. It replaces
English: with the emulator's system language set to English, the game shows Arabic.

### Requirements

- The game added to Eden and working, **with update 1.1.0**.
- Your console keys (`prod.keys`) set up in Eden as usual.

### Install

1. Download `DKCR-HD-Arabic.zip` and extract it.
2. Double-click `DKCR-HD-Arabic.exe`. It finds Eden and your game automatically and builds the mod from your copy
   (a minute or two).
3. In Eden: right-click the game → Properties → Add-Ons → make sure **iTzFaisal-Arabic** is checked.
4. System language English: Emulation → Configure → System → Language → **English** (American or British).

If the game isn't found, put the base and update NSPs next to the program (or drag them onto it) and run it again.

No game files are distributed: the program builds the modded file from your own copy of the game.

### Where it looks

- Eden's user folder: `%APPDATA%\eden`, or a portable `user` folder next to the program. Other yuzu-family
  emulators (Citron, Sudachi, Suyu, Torzu, yuzu) are also detected.
- Your game: Eden's game folders, games installed into Eden's NAND, and NSPs next to the program.

### Other emulators / console

Run the program with `--out <folder>` to write the mod anywhere, then copy `romfs` to the emulator's mod folder
(Ryujinx: Open Mods Directory) or to `sd:/atmosphere/contents/01009D901BC56000/romfs` on a console (untested).

### Uninstall

Untick **iTzFaisal-Arabic** under Add-Ons, or delete `%APPDATA%\eden\load\01009D901BC56000\iTzFaisal-Arabic`.

### Troubleshooting

| Message                            | Fix                                                                                                        |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| update 1.1.0 was not found         | Install the 1.1.0 update in Eden (File → Install Files to NAND), or put the update NSP next to the program |
| the base game was not found        | Add the game folder in Eden, or put the NSP next to the program                                            |
| Could not find Eden                | Start Eden once with your keys installed                                                                   |
| titlekek_xx missing                | Your keys are older than the game; dump newer keys from your console                                       |
| ... is not from game version 1.1.0 | The mod only supports update 1.1.0                                                                         |

Linux / macOS: run the script from the source code: `uv run installer/install.py`.
