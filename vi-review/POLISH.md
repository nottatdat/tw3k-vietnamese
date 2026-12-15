# Polish pass: short Vietnamese UI strings (brief for editor agents)

These are private, non-commercial fan translations of mods for *Total War: Three Kingdoms*:
- Warring States 307 BC;
- Era 384;
- Ming 1644;
- 华夏 1127 / 1360 (Song–Yuan);
- 190 Expanded, which is English-sourced.

Each entry is a short string the player sees all the time: a unit, building, skill, effect, item or trait name; a stat line; a tooltip; a menu label. The translations are correct in meaning but often stiff. Too many are syllable-by-syllable Hán Việt or follow Chinese word order. Your job is to edit them into natural, plain Vietnamese.

## Read first
`vi-review/STYLE_PLAIN.md`. It is binding, including the fixed base-game vocabulary in rule 7.

## Input
`polish/pNN.json`, a list of entries `{id, p, src, vi, ctx?, terms?}`:
- `src` is the Chinese or English source, sometimes cut short.
- `vi` is the current Vietnamese.
- `ctx` is the loc key or Lua location, when known.
- `terms` holds the lead's decisions for Hán Việt words found in `vi`: `{"old": "replacement"}`. Where the replacement gives several forms separated by " / ", pick the one that fits.

## What to change
1. Apply `terms` unless the word is part of a proper name or a title.
2. Replace other obscure or stiff Hán Việt with the common Vietnamese word. The base-game terms and words everyone knows stay.
3. Fix Chinese word order:
   - "Tướng lĩnh bản thân" → "Bản thân tướng"
   - "Phương lược phản tham" → "Sách lược chống tham nhũng"
   - "Mãnh An trọng kỵ" → "Kỵ binh nặng Mãnh An"
   - "Ích Châu thứ sử" → "Thứ sử Ích Châu"
   - "Hỏa lực chi viện hậu phương" → "Bắn yểm trợ từ hàng sau"
4. Fix wrong-meaning calques, e.g. "gia thành" for 加成 → "tăng" or "thưởng".
5. Keep labels short. A label may not grow by more than about a third. Unit and skill names may keep a short Hán Việt core when it is clear (Hổ Báo kỵ, Bạch Nhĩ binh).

## What NOT to change
- **Meaning.** Do not add or drop information.
- **Names.** People, places, factions, era names and book titles keep their exact spelling and capitalisation.
- **Offices and titles.** Keep thái thú, thứ sử, tiết độ sứ, hầu and similar as they are.
- **Tokens.** Keep every number, `%s` `%d` `%n` placeholder, `[[...]]` and `{{...}}` tag, `\n`, the `|` and `｜` separators, and the leading/trailing spaces exactly. Most of these entries are fragments that Lua code glues together.
- **Case.** Keep the case pattern: ALL CAPS stays all caps; a Title-case label stays title case.
- **Acceptable entries.** If an entry is already natural and clear, leave it alone. Expect to change roughly 20–40% of the entries.
- **Consistency.** The same old phrase must get the same new phrase everywhere in your batch. Unit-type words must be uniform: lính giáo, lính khiên, lính rìu, lính nỏ, cung thủ, kỵ binh nặng, kỵ binh nhẹ, cung kỵ.

## Output
Write `polish/pNN.out.json` as `{"<id>": "<new vi>"}`, listing only the entries you changed. Then validate it with python3:
- the file parses;
- every key is an input id;
- for every entry, the multiset of digits-runs / `%x` / `[[..]]` / `{{..}}` / `\n` tokens equals that of the old vi;
- no Han characters are present.

Fix any failure and validate again.

Reply with the number changed and 5 typical before → after examples.

## Do not (lead rulings after the first batches)
- Do not change pronouns or forms of address (ngươi / bạn / ta / tôi / chúa công). The base game says "ngươi" in flavour
  text and the mods say "bạn" in their own help text; that split is intended.
- Do not change any person's or place's name spelling, not even to unify it: a separate pass handles names.
- Do not replace common, well-understood words (binh sĩ, thân tín, tuyển mộ, quân đội, cảnh giác...) or turn game
  terms into literal English calques ("Vòng tròn thân cận" for Inner Circle is wrong; keep "Thân tín").
- Write helper scripts only in your own folder /tmp/claude-1000/s/586907771909/scratchpad/<batch>/.
- Validate the FINAL output file with python3 before replying.
