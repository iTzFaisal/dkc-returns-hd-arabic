# Donkey Kong Country Returns HD -> Arabic: translation guide

Game: a 2D side-scrolling platformer (Retro Studios 2010, HD remaster 2025 + update 1.1.0). The Tiki Tak Tribe, living
tiki masks, hypnotize the animals of Donkey Kong Island and steal DK's banana hoard. Donkey Kong (with Diddy Kong or,
since 1.1.0, Dixie Kong on his back or as player 2) crosses 9 worlds to get it back: Jungle, Beach, Ruins, Cave,
Forest, Cliff, Factory, Volcano, then the secret Golden Temple. Collectibles: bananas, banana coins, red balloons
(extra lives), KONG letters, puzzle pieces. Cranky Kong runs a shop. Audience: families and kids, also veterans
(Time Attack, Mirror Mode, the new Turbo Attack).
Register: fluent, natural Modern Standard Arabic as in a high-quality professional localization, not literal.
Tone: simple, lively and playful; short sentences a child can read. Menus and instructions are clear and brief.
Keep UI strings short: they must fit small wooden signs and buttons.

## Characters (voice and grammatical gender)
- Donkey Kong = دونكي كونغ (male). Does not speak; hero.
- Diddy Kong = ديدي كونغ (male). Dixie Kong = ديكسي كونغ (female: feminine verbs/adjectives when she is the subject).
- Cranky Kong = كرانكي كونغ (male): DK's grumpy old grandfather, shopkeeper. Sarcastic, grumbling old-timer humour
  ("in my day..."), but caring underneath. Keep his jokes funny in Arabic, not literal.
- Squawks = سكواكس (male parrot, helper that finds puzzle pieces). Rambi = رامبي (male rhino).
- Tiki Tak Tribe = قبيلة تيكي تاك (villains). Boss and enemy proper names are transliterated (Tiki Tong = تيكي تونغ,
  Mugly = موغلي, Kalimba = كاليمبا ...); purely descriptive names are translated (see glossary_names.json).
- The player is addressed in the masculine singular (اضغط، اختر، هل تريد...). "Player 1/2" = اللاعب 1/2.
  When the subject is "the Kong" or unknown, use masculine.

## Writing rules
- NO tashkeel except tanween fath where natural (حقًا، شكرًا، جدًا). NO kashida/tatweel at all (the fonts lack it):
  rephrase "لـP2" as "يستطيع P2". No emoji. No RLM/LRM or other invisible marks.
- Arabic punctuation ، ؛ ؟ . Western digits 0-9. Ellipsis "...". Straight ASCII quotes "...".
- Write in normal logical order. The build tool does shaping and right-to-left reordering.
- Button names (A, B, X, Y, L, R, ZL, ZR, +, -) stay Latin. Imperatives for instructions: اضغط، اختر، استخدم.
- Latin words allowed when they are names on screen: KONG (the letter tiles), DK (DK Barrel = برميل DK), P1/P2,
  1P/2P, Joy-Con, Nintendo Switch, Nintendo Switch 2, GameShare, amiibo, HD, "W** Remote" (keep as is).
- Credits/copyright: people and company names stay in Latin letters unchanged; "©2010-2013 Nintendo" unchanged.
- Development leftovers ("UNUSED", "The following columns/windows apply only to NEW TEXTS :", dummy strings) and
  token-only entries: copy unchanged.
- Level names keep their number prefix exactly: "1-2 King of Cling" -> "1-2 " + Arabic name. Prefixes like
  "5-S", "8-K", "3-B" stay Latin and first.

## Format rules (checked by tools/check_ar.py)
- `\n` is a line break. Arabic must have NO MORE lines than the English, and no line longer than the longest English
  line of that entry (+10%). The game draws each line as given; an overlong line gets wrapped by the engine and then
  its words come out in the wrong order, so keep lines short. Balance multi-line entries.
- Keep every token EXACTLY (same tokens, same count):
  - `[A]`, `[B]`, `[X]`, `[Y]`, `[+]`, `[L+R]`, `[L stick]`, `[L Stick]`, `[X/Y]`, `[NoOrbA]`: button icons. When
    the English starts with the icon ("[A]　Select"), keep the icon FIRST and keep the same spacing character after
    it (often the wide space U+3000 "　"): "[A]　اختيار". Inside sentences, put it next to the verb it belongs to:
    "Press [L+R] to Start" -> "اضغط [L+R] للبدء".
  - `<scale=0.8>`, `<scale=0.7>`, `<space=2>`: TextMeshPro formatting tags. Keep them in the same place (usually
    the very start of the entry).
  - `$1`, `$2`: save-slot numbers. Place where grammar needs them ("الخانة $1").
  - `\ALT(...)\ALT`: keep both `\ALT` markers around the translated text inside the brackets.
  - `\b0013bc9`, `\pdkb_icon`, `\start_button_32`: inline icons; keep where the icon belongs in the sentence.

## Glossary (use consistently; names are fixed in text/glossary_names.json)
| English | Arabic |
|---|---|
| Donkey Kong Country Returns HD | دونكي كونغ كنتري ريترنز HD |
| Donkey Kong Island | جزيرة دونكي كونغ |
| Kong / the Kongs | كونغ / عائلة كونغ |
| Banana / Banana Coin | موزة / عملة موز |
| Red Balloon / Balloon (life) | بالون أحمر / بالون |
| Heart | قلب |
| KONG letters | حروف KONG |
| Puzzle Piece | قطعة أحجية |
| Cranky's Shop / Cranky Kong's Shop | متجر كرانكي / متجر كرانكي كونغ |
| DK Barrel | برميل DK |
| Rocket Barrel | برميل صاروخي |
| Mine Cart | عربة المنجم |
| Super Guide / Super Kong | الدليل الخارق / كونغ الخارق |
| Time Attack | سباق الوقت |
| Turbo Attack | تحدي التوربو |
| Medal: Bronze/Silver/Gold/Shiny Gold | ميدالية برونزية/فضية/ذهبية/ذهبية لامعة |
| Mirror Mode | وضع المرآة |
| Modern Mode / Original Mode / Classic Mode | الوضع الحديث / الوضع الأصلي / الوضع الكلاسيكي |
| Handheld Mode | الوضع المحمول |
| Ground Pound | الضربة الأرضية |
| Roll / Jump / Blow / Grab / Cling | تدحرج / قفز / نفخ / إمساك / تشبث |
| World / Level / Boss / Key / Lock | عالم / مرحلة / زعيم / مفتاح / قفل |
| Jungle / Beach / Ruins / Cave / Forest / Cliff / Factory / Volcano / Golden Temple | الأدغال / الشاطئ / الأطلال / الكهف / الغابة / الجرف / المصنع / البركان / المعبد الذهبي |
| Island Map / World Map | خريطة الجزيرة / خريطة العالم |
| Gallery / Diorama / Music | المعرض / مجسم / الموسيقى |
| Player 1 / Player 2 / Single Player / Multiplayer / Co-op | اللاعب 1 / اللاعب 2 / لاعب واحد / عدة لاعبين / تعاوني |
| Save slot / Save file | خانة الحفظ / ملف الحفظ |
| Items (inventory) / Orb / Potion | الأغراض / كرة / جرعة |
| Revive / Format (save data) / Corrupted | إنعاش / تهيئة / تالف |
| Control mode / Title screen / HOME Menu | طريقة التحكم / شاشة العنوان / القائمة الرئيسية |
| Demo version / Full version | نسخة العرض / النسخة الكاملة |
| Buddy (Diddy/Dixie) / Invincible / Tar | رفيق / منيع / القار |
| Cranky's address: kid / sonny / grandpappy, Gramps | يا فتى / يا بني / جدك العجوز، جدك |
UI words: Start=ابدأ, Play=العب, Continue=متابعة, Options=الخيارات, Settings=الإعدادات, Back=رجوع, Quit=خروج,
Quit Game=الخروج من اللعبة, Retry=إعادة المحاولة, Resume=استئناف, Select=اختيار, Confirm=تأكيد, Yes=نعم, No=لا,
OK=موافق, Cancel=إلغاء, Erase/Delete=حذف, Copy=نسخ, New Game=لعبة جديدة, Select Game=اختر اللعبة, Controls=التحكم,
Pause=إيقاف مؤقت, On/Off=تشغيل/إيقاف, Left Stick=العصا اليسرى, Details=التفاصيل, Default=الافتراضي.
