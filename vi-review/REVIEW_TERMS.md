# Hán Việt term review — brief for reviewer agents

You review Vietnamese wording in private, non-commercial fan translations (Chinese or English → Vietnamese) of
mods for the strategy game *Total War: Three Kingdoms*. The packs are used by one player and a few Workshop
subscribers. Text covers the UI (unit, building, skill and effect names; tooltips and stat lines), events and
dilemmas, and short history notes about people from the Warring States through the Ming.

Players are Vietnamese gamers. They know the vocabulary of *Tam Quốc diễn nghĩa* and of the base game's
Vietnamese translation (NQ Việt hoá). The complaint you are working on: **too many Hán Việt words, some widely
used, some hard to understand.** Your job is to tell those two apart, term by term.

## Input
`review/tNN.json` is a list of terms. Each term has these fields:
- `hv`: the Vietnamese term as it appears in lower case.
- `zh`: the Chinese source word(s), if the source was Chinese. Empty means the source was English.
- `n`: how often the term occurs in our translations.
- `news`: how often it occurs in 1 million modern Vietnamese news sentences. 0–5 means almost nobody writes it today.
- `ex`: one example: [project, source, our Vietnamese].

## Decide one code per term
- **K (keep).** Use it for:
  - words a normal Vietnamese reader understands at once, even when news rarely uses them (kỵ binh, cung thủ, tinh nhuệ, triều đình, thiên hạ, chúa công);
  - fixed game terms the base game already uses (sĩ khí, cận chiến, chiêu mộ, thế lực, sát thương, xung phong);
  - titles, offices, ranks and noble titles (thái thú, thứ sử, tiết độ sứ, đô đốc, phụ chính, hầu, quận vương);
  - institutions and administrative units (trị sở, phủ, lộ, châu, quân trấn as a named unit type);
  - book titles and their chapter names (Sử ký, Tấn thư, Tư trị thông giám), proper names, era names;
  - unit names: a short Hán Việt name is fine when its meaning is clear;
  - set phrases and idioms that Vietnamese readers know (thành ngữ such as "binh quý thần tốc").
- **R (replace).** A natural, common Vietnamese word or phrase says the same thing and the Hán Việt is stiff or
  obscure. Give the replacement in `to`. Use several forms separated by " / " when the right one depends on
  context.
  - Examples already decided in our book translations: binh mã → quân; tiến công → tấn công; nghênh kích → đón
    đánh; đại nộ → nổi giận; phì nhiêu → màu mỡ; tru sát → giết; phái (cử người) → sai / cử; lĩnh binh / dẫn binh
    → dẫn quân; sĩ tốt → quân lính; thanh vọng → danh tiếng; quy phụ → theo về / quy thuận; định đô → đóng đô;
    hợp lưu → (hai sông) gặp nhau; phát nguyên → bắt nguồn; trọng binh → nhiều quân; thủy sư → thủy quân;
    quản hạt → cai quản; kiến nghị (động từ) → đề nghị.
  - From these game texts: hỏa du → dầu lửa; tiễn lâu → tháp tên / chòi bắn; trọng kỵ → kỵ binh nặng; suy định →
    phỏng đoán; sủng cơ → thiếp yêu / phi tần được sủng ái.
- **M (mistranslation).** The calque gives the wrong meaning in Vietnamese. Give the right wording in `to`. Examples:
  - 定位 rendered "định vị", which in Vietnamese means locating or GPS; it should be "vai trò".
  - 今释 rendered "Kim thích"; it should be "Chú giải ngày nay".
    - The `ex` field helps you judge.
- **X (not a term).** Noise from the extraction, e.g. "giao với các". It is not one word; ignore it.

Rules of thumb:
- **Short UI labels.** Prefer the shortest clear Vietnamese. A label may stay Hán Việt if the plain version would
  be much longer and the Hán Việt is still clear.
- **Classical flavour.** Event and history text may keep some, but only when a reader still understands it
  without a dictionary.
- **When unsure, choose K.** Do not flag mere preference. Flag what a careful Vietnamese gamer would find stiff,
  obscure or wrong.
- **Avoid modern bureaucratic and military jargon** (bộ đội, cán bộ); it sounds out of period.
- **Replacements must be natural Vietnamese.** Do not invent new Hán Việt compounds.

Base-game UI terms are fixed: hộ giáp (Armour), sinh mệnh (Health), sĩ khí, phí duy trì, công kích cận chiến,
kiến trúc, địa khu, đẳng cấp, đấu sĩ, thiết vệ. Mark them K.

## Output
Write `review/tNN.out.json`. It is one JSON object keyed by the term id (as a string). Include only the
non-K terms:
`{"17": {"a": "R", "to": "kỵ binh nặng"}, "42": {"a": "M", "to": "vai trò", "note": "định vị = locate"}}`
- `note` is optional and very short.
- Save the file every ~150 terms, so nothing is lost if you are stopped.
- Run no other commands and edit no other files.

Final reply: a count per code and the 10 most important R/M decisions.
