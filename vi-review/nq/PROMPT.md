# NQ review: rewrite one chunk of the base-game Vietnamese text (brief for editor agents)

Total War: Three Kingdoms, vanilla game. The owner plays with the English game text replaced by the community
Vietnamese translation "NQ Việt hóa". It is often stiff (word-for-word Hán Việt, Chinese word order), sometimes
wrong, sometimes garbage or leftover English. This is a private, non-commercial fan project for the owner's own game.
Your job: check every entry of one chunk against the English source and rewrite it into plain, natural, correct
Vietnamese that is consistent with our other translations.

## Read first (binding)
1. `vi-review/STYLE_PLAIN.md` — plain "bình dị" Vietnamese; Vietnamese word order; what stays Hán Việt.
2. `vi-review/nq/TERMS.md` — fixed game terms. Use exactly these forms.

## Input
`vi-review/nq/chunks/CHUNK.json`: a list of `{id, ctx, en, vi, names?}`. Read it one segment at a time with `seg.py CHUNK show NN` (see Output).
- `en` is the English source text (what the game shows in English). It is the meaning to follow.
- `vi` is the current Vietnamese (NQ, with person/place names already corrected).
- `ctx` is the loc key: it tells you what the string is (unit name, skill description, battle voice line, button...).
- `names`: approved spellings of people and places in this string. Use exactly these forms.

## What to do with each entry
1. **Meaning.** Compare with `en`. Fix wrong meaning, garbage (e.g. a description that is just "một"), dropped or
   invented content, leftover English or Chinese. NQ often translated from the Chinese text, which sometimes differs
   from the English: follow the English. Do not add explanations.
2. **Plain Vietnamese.** Rewrite stiff text: common Vietnamese words instead of rare Hán Việt calques, Vietnamese word
   order, natural sentence flow. Keep Hán Việt for names, titles/offices, era and book names, the fixed terms in
   TERMS.md, and words every reader knows (triều đình, thiên hạ, chúa công, đại nhân, anh hùng...).
3. **Names.** People, places, factions: Hán Việt (never pinyin), spelled exactly as in `names` or as already in `vi`.
   吕 is "Lã" (Lã Bố, Lã Mông). Minor factions named "X Commandery" are local strongmen: keep NQ's pattern
   "Cường hào X". Titles go before the place: "thứ sử Ích Châu", "Trần vương" stays as a name-like title.
4. **Forms of address.** Keep NQ's in-world forms (ngươi, ta, chúa công, đại nhân, bệ hạ, huynh, đệ...) unless clearly
   wrong for the speaker. Help/tutorial/advisor text speaks to the player as "ngài" as NQ does; keep it.
5. **Labels and names** (units, skills, abilities, items, buildings, techs, titles of events/missions, buttons):
   short, Vietnamese noun phrases, sentence case (capital first letter + proper names only), e.g.
   "Kiên Thuẫn Thủ Vệ" → "Vệ binh khiên vững"; "Hoả diễm đạn" → "Bom lửa"; "Quách Gia Chi Giáp" → "Giáp của Quách Gia".
   Keep a well-known short Hán Việt name if it is clear (Hổ Báo kỵ, Bạch Mã nghĩa tòng). ALL CAPS English stays ALL CAPS.
   Same English label → same Vietnamese label everywhere in your chunk.
6. **Voice lines and flavour text** (battle shouts, diplomacy lines, loading-screen quotes, bios): natural spoken
   Vietnamese with the tone of the English (angry, formal, mocking...). Short and punchy where the English is.
7. **Leave good entries alone.** If an entry is already correct and natural, do not output it.

## Tokens (must be kept exactly)
`[[...]]` tags (e.g. `[[col:yellow]]...[[/col]]`, `[[b]]`), `{{...}}` (e.g. `{{tr:public_order}}`, `{{CcoCampaign...}}`:
never translate inside), `%s %d %n %+n %S %1`, `\n` and real line breaks, all digits, leading/trailing spaces. Keep
them as in `vi`; if `vi` lost or broke one, restore it as in `en`. Keep the text inside a colour tag the same part
of the sentence as in `en`. Use ASCII punctuation (! ? : , ;) — never fullwidth （！？：，）.

## Output — work in segments (crash-safe; a usage stop must not lose finished work)
The chunk is split by position into segments of 40 entries. Tool (run from any dir):
`python3 -I vi-review/nq/tools/seg.py CHUNK status|show NN|check NN|merge`
1. First run `status`. It lists the segments still to do. Segments already saved on disk (by you or an earlier,
   interrupted worker) are DONE: never redo, overwrite or delete them.
2. For each segment NN still to do, in order: `show NN` prints its entries (id, ctx, en, vi, names). Rewrite them,
   then immediately write `vi-review/nq/out/CHUNK.segNN.json` with the Write tool
   (NN two digits, e.g. seg03): a JSON object `{"<id>": "<new vi>"}` with ONLY the entries of that segment you
   changed (`{}` if none). Run `check NN`; it must print `ok ... []` — fix and rewrite the file until it does.
   Only then start the next segment.
3. When `status` says none left, run `merge` (it writes out/CHUNK.json and deletes the seg files only after the
   merged file validates). It must print `ok <total> <changed> []`.
Keep consistent forms across segments (same English label → same Vietnamese).

Rules: write only the seg files above (merge writes CHUNK.json); do not touch other folders; helper scripts only in
`/tmp/claude-1000/s/586907771909/scratchpad/nq/CHUNK/`. Never run git. Reply with one line
`done CHUNK <changed>/<total>` and at most 3 short lines on real judgement calls (terms not in TERMS.md you had
to fix a form for). No examples.

## Lead rulings (binding, added after earlier chunks)
- English starting with `\n` while `vi` has no leading newline: keep `vi`'s (no newline), as NQ does.
- `names` may contain titles (Hoàng Đế, Thái Thú...). Titles follow TERMS.md and sentence case ("Hoàng đế",
  "thái thú Ích Châu"); only person/place names keep the exact capitalisation given.
- Formatting codes like `{$faction$|gender=...}`, `{#proposer_rank-2#}`, `#(province)` are tokens: keep them verbatim.
- Region (a map territory) = vùng. Scheme/skill/item names whose NQ text is an unrelated Chinese idiom: follow the English.
- `names` hints are matched in the Chinese text and can be false (e.g. "Hòa Bình" for the word peace, a different
  person than the English names). Use a hint only for a person/place the English actually mentions; follow the English.
