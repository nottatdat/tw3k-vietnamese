# Total War: THREE KINGDOMS – Vietnamese translations of overhaul mods

Tools, style rules and string tables behind a set of Vietnamese ("Việt hóa") translations of Chinese and English
overhaul mods for *Total War: THREE KINGDOMS*. The packs themselves are published on the Steam Workshop.
This repository holds no mod content apart from the original strings shown next to our Vietnamese in `translations/`.

The translations were made with AI agents (Claude), following the rules in this repository and checked by scripts.
A Vietnamese speaker has not fully proofread them yet. Feedback and corrections are welcome: please open an issue.

## Workshop items

| Mod | Original | Vietnamese pack | Full setup collection |
|---|---|---|---|
| Chiến Quốc 307 TCN (纵横捭阖) | [3850414119](https://steamcommunity.com/sharedfiles/filedetails/?id=3850414119) | [3853956389](https://steamcommunity.com/sharedfiles/filedetails/?id=3853956389) | [3853959753](https://steamcommunity.com/sharedfiles/filedetails/?id=3853959753) |
| Chiến Quốc 307 TCN – Complete Edition 4.0 (纵横捭阖 完整版) | [3858118440](https://steamcommunity.com/sharedfiles/filedetails/?id=3858118440) | [3861795987](https://steamcommunity.com/sharedfiles/filedetails/?id=3861795987) | [3861796149](https://steamcommunity.com/sharedfiles/filedetails/?id=3861796149) |
| Era 384 (淝水之后) | [3808594996](https://steamcommunity.com/sharedfiles/filedetails/?id=3808594996) | [3834136669](https://steamcommunity.com/sharedfiles/filedetails/?id=3834136669) + economy add-on [3834136758](https://steamcommunity.com/sharedfiles/filedetails/?id=3834136758) | [3835583036](https://steamcommunity.com/sharedfiles/filedetails/?id=3835583036) |
| Era 384 4.0, large map | [3852748937](https://steamcommunity.com/sharedfiles/filedetails/?id=3852748937) | [3856348462](https://steamcommunity.com/sharedfiles/filedetails/?id=3856348462) | [3857120621](https://steamcommunity.com/sharedfiles/filedetails/?id=3857120621) |
| Ming 1644 (甲申之变) | [3817018670](https://steamcommunity.com/sharedfiles/filedetails/?id=3817018670) | [3833295543](https://steamcommunity.com/sharedfiles/filedetails/?id=3833295543), Thái tử [3833295601](https://steamcommunity.com/sharedfiles/filedetails/?id=3833295601), Battle [3838475242](https://steamcommunity.com/sharedfiles/filedetails/?id=3838475242) | [3833297888](https://steamcommunity.com/sharedfiles/filedetails/?id=3833297888) |
| Thiệu Tống 1127 (绍宋, 华夏 V2.5) | [3852255551](https://steamcommunity.com/sharedfiles/filedetails/?id=3852255551) | [3856348527](https://steamcommunity.com/sharedfiles/filedetails/?id=3856348527) | [3857120648](https://steamcommunity.com/sharedfiles/filedetails/?id=3857120648) |
| Nguyên mạt 1360 (元末, 华夏 V2.5) | [3852248656](https://steamcommunity.com/sharedfiles/filedetails/?id=3852248656) | [3856348622](https://steamcommunity.com/sharedfiles/filedetails/?id=3856348622) | [3857120692](https://steamcommunity.com/sharedfiles/filedetails/?id=3857120692) |
| 190 Expanded | [2875547086](https://steamcommunity.com/sharedfiles/filedetails/?id=2875547086) | [3856348696](https://steamcommunity.com/sharedfiles/filedetails/?id=3856348696) | [3857120730](https://steamcommunity.com/sharedfiles/filedetails/?id=3857120730) |
| 1004–1449: Song-Yuan-Ming (宋元明风云) | [3848719508](https://steamcommunity.com/sharedfiles/filedetails/?id=3848719508) | [3856578410](https://steamcommunity.com/sharedfiles/filedetails/?id=3856578410) | [3857120780](https://steamcommunity.com/sharedfiles/filedetails/?id=3857120780) |
| Huyết chiến Xích Bích (207) & Quần anh hội tụ (280) (补天 Butian) | [3824875707](https://steamcommunity.com/sharedfiles/filedetails/?id=3824875707) + voice [3824875585](https://steamcommunity.com/sharedfiles/filedetails/?id=3824875585) | [3858273204](https://steamcommunity.com/sharedfiles/filedetails/?id=3858273204) | [3858273393](https://steamcommunity.com/sharedfiles/filedetails/?id=3858273393) |
| Base game (no era mod): fonts + reviewed NQ text | [NQ: Việt Hóa 2443361017](https://steamcommunity.com/sharedfiles/filedetails/?id=2443361017) | [3858287453](https://steamcommunity.com/sharedfiles/filedetails/?id=3858287453) | [3858287638](https://steamcommunity.com/sharedfiles/filedetails/?id=3858287638) |
| Tây Sơn 1771 (our own campaign mod, Vietnam 1771–1789; not a translation) | – | [3861614994](https://steamcommunity.com/sharedfiles/filedetails/?id=3861614994) | [3861616055](https://steamcommunity.com/sharedfiles/filedetails/?id=3861616055) |

Tây Sơn 1771 is an original grand campaign (new map, factions, characters and events of Đại Việt and its
neighbours, 1771–1789), written in Vietnamese from the start; it needs NQ: Việt Hóa and is set up through its collection.
Its source is not in this repository.

Every pack bundles Creative Assembly's UI fonts with the missing Vietnamese letters added, so it needs no separate
font pack. For the base game without an era mod, the font-fix item above adds those fonts on top of NQ, plus a
reviewed version of NQ's text (plainer wording, fixed tone marks, one spelling per character and place name). Use it with the game language set to English and with [NQ: Việt Hóa](https://steamcommunity.com/sharedfiles/filedetails/?id=2443361017)
for the base game. Load order and setup notes are on each Workshop page. Each collection holds the Vietnamese pack
and every item of the original mod, so subscribing to it is the quickest setup.

## Layout

| Folder | What it is |
|---|---|
| `translations/` | The shipped text as TSV: `file`, `key`, `original`, `vietnamese`, one file per mod. Each row is a loc row that the pack overrides. Lua script strings are not included. `\n`, `\t` and `\\` are escaped. |
| `vi-review/` | The cross-mod "plain Vietnamese" pass: `STYLE_PLAIN.md` (house style), `terms.json` (656 decided terms: Hán Việt calque → plain form), name decisions, review prompts and tools (`corpus`, `candidates`, `finalize`, `patch_pack` …). |
| `rtz307-vi/`, `rtz384lm-vi/`, `hx25-vi/`, `190e-vi/`, `sym-vi/`, `butian-vi/` | One work folder per mod: `RULES.md` / `PROMPT.txt` (translator brief), lead fixes and decisions, and `tools/` (extract → chunk → translate → review → build → verify). `hx25-vi/tools/pack.py` is the shared `.pack` / `.loc` reader and writer. |
| `vi-review/nq/` | The NQ base-game review: brief (`PROMPT.md`), term and name decisions (`TERMS.md`, `DECISIONS.md`) and tools. One spelling per character and place across NQ and all mod packs. The reviewed text itself is not here because it is derived from NQ's translation; it ships only inside the Workshop pack. |
| `vi-review/rebuild/` | Rebuild, verify and install every pack after a name or term change. |
| `vi-review/effects/` | One Vietnamese form per game effect label (e.g. replenishment = "bổ sung quân", ranged = "bắn xa") across NQ and every mod pack. `effect_forms.json` holds the rules and labels, `efx.py` applies them and every build script reads it; reasons are in `DECISIONS.md`. |
| `vi-fonts/` | Builds `vi_fonts_fix.pack`: CA's `.cuf` bitmap fonts with Vietnamese letters added, plus the reviewed NQ rows. |
| `tw3k-launcher-playsets/` | Playsets for the official launcher, Paradox-style: switch, edit and share mod lists. Works with any mods; see its README. |
| `workshop-tools/` | Upload to Workshop without steamcmd, through the Steamworks API, including the `PACK_NAME` / `game_version` key-value tags the launcher needs, and create collections. |
| `export_tables.py`, `sync.sh` | Regenerate this repository from the work folders and the released packs. |

The Ming 1644 tools and the Era 384 3.0 tools were lost with a temporary folder. Their strings were redone later by
`vi-review/tools/patch_pack.py` and are included in `translations/`.

## How the translation pipeline works

1. **Extract**: read the mod's `.pack` files (loc tables, Lua scripts, UI layouts) and collect every string with Chinese
   (or English) text, deduplicated, with context.
2. **Reuse**: fill strings already translated in an earlier mod (translation memory); new names get hints from a shared glossary.
3. **Translate**: split the rest into chunks; each agent follows the mod's `RULES.md` and `vi-review/STYLE_PLAIN.md`.
4. **Review**: scripts check every chunk (no Chinese left; formatting tags, numbers and placeholders kept), the lead samples
   the output, and repair rounds fix what fails.
5. **Restyle**: `vi-review` finds Hán Việt calques that are rare in modern Vietnamese news text and in NQ's base-game
   translation, decides a plain form for each (`terms.json`), and applies the decisions across all mods. Names get one
   spelling per mod.
6. **Build**: write same-path overrides of the mod's loc and Lua files plus a `text\!!!…vi_*.loc` copy. Loc files are
   resolved by sorted path, so the copy wins over other mods. Lua match patterns that test translated text are
   rewritten. The patched fonts are bundled, and the year format is `%d CN`.
7. **Verify**: `luac -p` on every Lua file, no Chinese in any loc row, every mod file with text overridden.

The tools expect the mods to be subscribed. Steam library paths are constants near the top of each script; change them
for your machine. The translation-memory files (`tm*.json`) are not included because they contain base-game and NQ text.
Rebuild them with `hx25-vi/tools/tm_build.py` and `sym-vi/tools/tm_build.py`. Song-Yuan-Ming's build also reads a private name glossary
(`bench_names.json`) that is not in this repository; remove that step to build without it.

## Credits

- The original mods and all their content belong to their authors; follow the links above. The translations are
  non-commercial derivative works. If an author wants a translation taken down, open an issue and it will be removed.
- Base-game Vietnamese terms follow [NQ: Việt Hóa](https://steamcommunity.com/sharedfiles/filedetails/?id=2443361017).
- Fonts: Fira Sans and Iskra as shipped in the game by Creative Assembly.
- `vi-review/hv.json` (Sino-Vietnamese readings) is derived from the Unicode Unihan database
  ([Unicode License v3](https://www.unicode.org/license.txt)).
- *Total War* and *THREE KINGDOMS* are trademarks of The Creative Assembly / SEGA. This project is not affiliated with them.
