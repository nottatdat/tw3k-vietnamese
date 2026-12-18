# NQ Việt hóa review — decisions log

Scope: full plain-style rewrite of NQ Việt hóa (Workshop 2443361017, NhoQuyen_VietHoa.pack, never modified) for
vanilla 3K played in English. Fixes ship as override rows in vi_fonts_fix.pack
(`text\` + 20×'!' + `vi_zz_nq_review.loc`, built by ../../vi-fonts/build.py from nq_final.json).

## Pipeline (tools/)
1. `extract.py` → base.json {key: [en (local_en), zh (local_cn), NQ vi (NFC)]} for all 120,300 NQ rows
   (first file in sorted path order wins, as in game). 9,955 NQ rows have no vanilla English key (Wu/TUP/MTU mod
   rows NQ ships, obsolete keys): out of scope.
2. `templates.py` → templates.json: historical characters' surname/forename name ids from vanilla
   db/character_generation_templates (scanned without a schema).
3. `build_canon.py` (+ build_canon_lib.py) → canon_names.json, canon_meta.json, name_clashes.tsv.
4. `prep.py` → pre.json (mechanical pre-pass), units.json (one unit per distinct (English, NQ) pair), chunks/.
5. Workers (Sonnet, brief PROMPT.md + TERMS.md) → out/cNNN.json; `validate.py` → accepted/cNNN.json.
6. `merge.py` → nq_final.json, nq_map.json. Then `python3 -I ../../vi-fonts/build.py <out>`.

## canon_names.json (zh → vi, every vanilla person, place, faction, title)
Sources: name tables (names_name, hero units, faction leaders, regions/provinces/settlements/battle maps, areas of
interest, faction names/adjectives/cosmetic names, ministerial offices, faction-leader subtitles, faction ranks),
historical characters (templates), and full names found in running text (zh surname+given whose pinyin is in the
English row and whose reading is in the NQ row).
Our decisions over NQ:
- 吕 = Lã everywhere (Lã Bố, Lã Mông, Lã Đại, Lã Phạm, Lã Bá Xa); exceptions 吕不韦/吕望/吕尚 (Lã anyway).
- 曾 = Tăng (NQ Tằng); 段 = Đoàn (NQ Đoạn); 任 = Nhậm (NQ Nhiệm/Nhân); 长孙 = Trưởng Tôn.
- names_fix.json 384 set: 奢延 Xa Duyên (NQ Xa Diên). 下邳 = **Hạ Bì** everywhere (owner decision 2026-12-18; was Hạ Bi).
- NQ forms that are not a Hán Việt reading of the characters are replaced by another NQ form that reads right
  (于禁 Vu Cấm not Vu Cẩm, 士燮 Sĩ Nhiếp, 蓟 Kế not Ký Châu, 阆中 Lãng Trung, 镡成 Đàm Thành...), or rebuilt from NQ's
  own single-character name rows (random-name pool: 玉 Ngọc not Túc, 子 Tử not Tí, 丽 Lệ not Li).
- When NQ's name tables give two forms equally often, the one using each character's majority reading wins.
- Places keep NQ's Vietnamese descriptive forms (Núi Nga Mi, Kênh Linh Cừ, Vạn Lý Trường Thành).
- Settlement rows whose English names the city (Jianye, Chengdu) keep that city in vi even though the Chinese
  key names the commandery (丹阳 / 蜀郡); canon maps the zh to its own reading (丹阳 Đan Dương).
- Faction compound names (叛党乱军, 豪强...) in canon v1 are NQ's; regenerated from the final rows at the end.

## Fixed terms (TERMS.md)
NQ's UI vocabulary kept (Sinh mệnh, Hộ giáp, Sĩ khí, Phí duy trì, Trị an, Lượt, Thế lực, Cánh quân, Chiêu mộ,
Danh vọng...). Where NQ uses several forms, one is chosen:
- Health/HP: NQ mixes HP 13, sinh lực 9, máu 9, sinh mệnh 5 → **sinh mệnh** (the owner's fixed list and our packs).
- Satisfaction → độ hài lòng; Turn → lượt (not hiệp); Prestige → danh vọng (not uy tín); Recruit → chiêu mộ;
  Corruption → tham nhũng; Yellow Turbans → Khăn Vàng (282) not Hoàng Cân (52); Han → nhà Hán.
- Two choices follow our packs instead of NQ's raw majority, so all playsets read the same:
  Building → **công trình** (NQ kiến trúc 546 / công trình 174; our 307/190E/hx25 use công trình);
  Charge → **xung phong** (NQ xung kích 84 / xung phong 13; STYLE_PLAIN lists xung phong; our packs use it).
- Buff/debuff (English leftovers) → tăng cường / suy yếu.

## Mechanical pre-pass (pre.json)
- Fullwidth punctuation (！？：，；（）) → ASCII (our fonts have no glyphs for them).
- Canon spellings in running text where the row's Chinese contains the name (Lữ Bố → Lã Bố, Hội Kê → Cối Kê,
  Kiến Trữ → Kiến Ninh...). Surname rules also where the English has "Lü".
- names_name rows → canon form of their Chinese.

## Scope rules
- Rows skipped: English empty / placeholder / [PH] / [DEV] / HIDDEN / pure tokens; NQ row identical to English
  (dev and settings rows NQ kept on purpose; real leftovers were done in ../gap).
- Dedupe: one work unit per distinct (English, NQ) pair; nq_map only lists NQ strings that got one new form.

## Worker rulings (added as spot checks come in)
Full list of fixed terms is TERMS.md; the rulings below are the ones that overrode a worker or NQ.
- Unit → **đạo quân** (not đơn vị); Court (faction council screen) → **Phủ thự**; Faction council → **Quần thần**
  (not "hội nghị triều thần"); Region → vùng; Province (map) → quận; Minister → **đại thần** (NQ majority 16:1, not phụ tướng).
  Enforced by term_rules.json on worker texts.
- Named resources keep NQ names: Reckless Luck = khí vận, Wild Fire = Thiên hỏa, Lineage = huyết thống, Infamy = ác danh,
  Reformation = cách tân, Subterfuge = thủ thuật, Unification Mandate = Suất thổ quy tâm, Legacy of Wu = Di sản nhà Ngô,
  Bandit Queen = nữ chúa thổ phỉ. Faction ranks: marquis hầu, second marquis bá, duke công, king vương.
- Faction names (tools/factnorm.py → fixes.json): X Separatists = Quân ly khai X; X Renegades = Loạn quân X;
  X Separatist Renegades = Loạn quân ly khai X; Commandery = cường hào X; Tribes = bộ lạc X; Prince of X = X vương;
  Duke of X = X công; Lady of X (zh X王夫人) = X vương phu nhân (workers had "X vương" / "Nữ chúa X").
- Famous items keep their Vietnamese names even where the English is a loose rendering: 倚天剑 Ỷ Thiên kiếm,
  青釭剑 Thanh Công kiếm.
- `names` hints are only used when the English names that person/place (false hints: Hòa Bình, Tân Đô, Văn Thư...).
- Capital restore: a worker label starting lower-case where NQ started upper-case gets its capital back (merge.py).
- Name placeholder rows with garbage NQ text (ZHONGCHANG HEXIANGHOU) get the English back.

## Crash-safe workflow (from 2026-12-18 20:50, after a usage-limit stop killed 12 workers)
- Workers save every 40-entry segment at once (out/cNNN.segNN.json, tools/seg.py check), merge at the end.
  A valid seg file is never redone; a re-dispatched chunk resumes at the first missing segment (seg.py status).
- Lead state: state.json via tools/state.py (done / merged / partial / todo + dispatched list).
  Resume after a stop: `state.py reset`, `validate.py`, then `state.py next 12` and dispatch with the standard prompt.
- Interrupted chunks before this change (c057 c068 c069 c071-c073 c075-c078) were re-run whole; c067 and c074
  had complete out files on disk and were kept.
- Corner quotes 「」『』 → ASCII " (post_rules; no glyphs in our fonts, same as the fullwidth punctuation rule).

## Force rows and faction names (lead, 2026-12-18)
- tools/factnorm.py now covers every factions_screen_* unit (also those the worker left unchanged), not only worker outputs.
- New tools/forcenorm.py: the 1464 "You are attacking/defending against X (military) force!" rows use one pattern,
  built from the final faction name of the same faction key when its English matches:
  "Đang tấn công đạo quân của X!" / "Đang phòng ngự trước đạo quân của X!" (NQ verb "phòng ngự" kept);
  separatists "đạo quân ly khai X", renegades "đạo loạn quân X", rebels "đạo quân phản loạn (X)",
  common-noun names lower-cased mid-sentence (cường hào X, nhà Hán, đế quốc Tấn ...).
  Where the English drops "Separatists" (e.g. "a Wang Rui military force" on a _separatists key) the English wins.
- Order for the final pass: validate -> factnorm -> merge -> forcenorm -> merge.
- Place names follow the English when NQ had another place (workers c118-c121): Kinh Châu, Đông Lai, Kế, Hạ Biện,
  Thọ Xuân, Hứa Xương, Hợp Phì, Giang Châu, Vĩnh An, Hoài Âm, Bố Sơn, Lãng Trung; 高柳 = Cao Liễu (post rule fixes "Cao Lưu").
- Worker term calls accepted: Warlord (address) = quân phiệt / chúa công by context (NQ "chư hầu" clashes with Vassal);
  subject (diplomacy) = thuộc quốc; feud = mối thù; Respectability = uy tín; Enlightened (Yellow Turban rank) = Giác ngộ;
  Second Marquis/Marquis/Duke/King rank titles = Phong bá / Phong hầu / Phong công / Xưng vương.
- Unit cards (c132-c134): "Nhân vật cấp N trở lên có thể dùng"; assault inf. = bộ binh đột kích, shock inf. = bộ binh xung kích,
  archer inf. = cung thủ bộ binh, crossbow inf. = bộ binh nỏ, mounted archers = cung kỵ; roles lower-case.

## Final consistency pass (lead, 2026-12-18)
All 153 chunks done (46126 units, 0 validation rejections). Pipeline run in this order:
validate -> factnorm -> merge -> forcenorm -> merge -> unify --apply -> merge -> firstline --apply -> merge.
- tools/unify.py: same-English short labels unified to the majority form, only for groups hand-picked in
  unify_only.json (context-dependent labels such as General, Prince, City, place names, building-chain
  labels were left alone); lead-chosen forms in unify_force.json (XÓA, Tăng, Nhấp chuột trái để chọn ...).
  Also the shared descriptive lines (region/settlement/general-trait/armour flavour texts).
  Voice lines are NOT unified: different speakers keep their own register (ta/ngươi vs tao/mày).
- tools/firstline.py: multi-line event/mission texts sharing an English first line get one Vietnamese first line.
- Faction rank titles: Bá tước / Hầu tước / Công tước kept from NQ as stand-alone rank names; King = Vương / Nữ vương.
- Place fixes: 广陵 Quảng Lăng (post rule over "Nghiễm Lăng"); 杨锋 Dương Phong (Nanman) is a different person from 杨奉 Dương Phụng.

## Canon audit (lead, 2026-12-18 late)
Spot checks showed canon_names.json had wrong Hán Việt readings where NQ was right: NQ's name tables often give one
character two forms (surname row vs forename row, 1:1), and the build kept whichever row came first, or broke the tie
with reads(), which passes any character hv_full.json lacks (邴 Băng, 炳 Bình, 损 Tôn, 遁 Đôn, 皎 Hiểu, 甸 Điền, 斐 Phí,
蹇 Giám, 隽 Tuyền, 赟 Vân, 裒 Bật, 毣 Giao, 锜 Kỹ, 力微 Lực Vy). prep.py then forced that form onto every names_name row.
- Audited: all 823 zh in name_clashes.tsv (every names_name row the pre-pass changed is among them): 199 single
  characters, 297 multi-char persons/places, 324 faction and 3 title compounds (word order / style, not readings).
- canon_fix.json {zh: {vi, why}}: 56 corrections (33 characters, 23 names), each with its reason; kept the rest.
  One syllable per character (whole canon scanned): 加和罗舍 Gia Hòa La Xá, 妭努 Bạt Nỗ, 於勃无梁 Ô Bột Vô Lương,
  阿於勃加 A Ô Bột Gia, 甄夫人 Chân Phu Nhân (NQ "Chân Lạc"; as 成夫人/白夫人/符夫人); 兀罗 left (its English has 3 syllables).
  Kept as genuine NQ fixes: 玉 Ngọc, 梦 Mộng, 蝉 Thuyền, 繇 Do, 傕 Thôi, 鹿 Lộc, 蒋 Tưởng, 徐 Từ, 子 Tử, 丽 Lệ, 慧 Tuệ ...
  Notable: 禅 Thiện (刘禅 Lưu Thiện, NQ table had Thiền), 干 Cán (高干 Cao Cán, 徐干 Từ Cán; canon had Càn = 乾) but
  干吉 Can Cát (surname row names_name_1528403316 = Can via canon_fix _rows), 汜 Dĩ / 郭汜 Quách Dĩ (our 190E pack and
  NQ's own guo_si row; canon had Tị), 楷 Khải / 田楷 Điền Khải, 援 Viện / 郭援 Quách Viện, 皎 Kiểu / 孙皎 Tôn Kiểu,
  侯官 Hầu Quan, 番禺 Phiên Ngung, 酃县 Linh Huyện, 郦 Lịch (surname, 酈食其 Lịch Tự Cơ), 矣 Hĩ (罗古矣舍).
- i/y (build_canon_lib.iy): NQ's majority per syllable in capitalised words: y in Hy Hý Hỷ, Ký Kỳ Kỷ Kỹ Kỵ, Ly Lý Lỳ,
  Mỹ, Tỷ Tỳ (Lý 205/Lí 28, Kỳ 133/Kì 17, Ký 122/Kí 9, Hy 95/Hi 43, Ly 49/Li 34, Mỹ 21/Mĩ 9, Tỷ 35/Tỉ 19); i in Ki, Mi,
  Mì, Mỉ, Mị, Ti, Tí, Tị, Hĩ, and always Vi/Vĩ/Sĩ (Mi Trúc, Nga Mi, Tiên Ti). Applied to every canon entry (31 changed:
  李 Lý, 熙 Hy, 袁熙 Viên Hy, 旗/祈/旂 Kỳ, 既/寄 Ký, 离石 Ly Thạch, 符离 Phù Ly, 濝关 Kỳ Quan, 俊靡 Tuấn Mỹ, 侧理 Trắc Lý ...).
- Faction/title entries: canon now = the reviewed final faction row (factnorm forms, "Quân ly khai X", "Cường hào X"),
  1472 entries; NQ's raw compounds had misreadings (Thái Nguyện, Kiến Trữ, Nghiễm Lăng, Hội Kê, Hợp Phổ, Nghệ Quốc).
  build_canon reads nq_final.json for this, so run it again after merge (second pass is stable).
- Order: build_canon -> prep --pre-only (refreshes pre.json only; units/chunks frozen) -> merge -> build_canon -> merge.
  merge.py: names in canon_changes.json {zh: [prev, new]} are rewritten in running text (prev canon form + NQ's other
  spellings, rows whose Chinese has the name; prev forms that are nobody's name now in every row), plus canon_fix _rows.
- Owner decision 2026-12-18: 下邳 = Hạ Bì (see Geo check below).
- Not certain (rare characters, no Unihan reading): 毣 Mộc (莫卜切), 廞 Hâm (許金切), 臶 Kiến, 峤 Kiêu, 郦 Lịch.
- Backups of the pre-audit state: bak_pre_canonfix/.
- Result: nq_final 208 rows differ from the pre-audit build (113 names_name rows, 95 place/faction/running-text rows);
  vi_fonts_fix.pack rebuilt and installed 2026-12-18 21:15 (backup data/vi_fonts_fix.pack.bak-20261218-canonfix).
- Butian (../../butian-vi): build.py reads canon_changes.json + canon_fix.json: previous canon forms are stale aliases
  (zh-gated, also when the syllable count differs, e.g. Chân Lạc), and a stale single reading of a corrected character
  is replaced as a capitalised syllable in rows that have that character, unless another character there reads the
  same (Đinh Dực -> Đinh Dị, Vợ Tị -> Vợ Dĩ); 干 excluded (桑干 Tang Càn). Rebuilt, verified, installed 21:17.

## Geo check (lead, 2026-12-18 late): one spelling per place across all packs
Every place name we use (canon places, NQ/Butian text, the 307/384/hx25/ming/190e/sym packs) was checked against
established Vietnamese usage; 68 places decided.
- Rules: 乐 read lè in place names = Lạc (Lạc An, Lạc Lăng, Dương Lạc, Trường Lạc, Tương Lạc; 乐清 yuè = Nhạc Thanh);
  泾 = Kinh (Lâm Kinh, Kinh Dương); 峡 = Hiệp (Tam Hiệp, Vu Hiệp, Hiệp Châu); 浦 = Phố; 郁 (鬱) = Uất (Uất Lâm, Quảng Uất);
  任城 Nhậm Thành (任 = Nhậm); familiar names where the English gives them: 江水 Trường Giang, 河水 Hoàng Hà (region rows).
- Established forms: 下邳 Hạ Bì (owner), 并州 Tịnh Châu, 牂牁 Tang Kha, 繁畤 Phồn Trĩ, 参䜌 Tham Loan, 临沮 Lâm Thư,
  龟兹 Quy Từ, 月氏 Nguyệt Chi, 枹罕 Phù Hãn, 蒲坂 Bồ Bản, 猇亭 Hào Đình, 皖城 Hoàn Thành, 酸枣 Toan Táo, 鄢陵 Yên Lăng,
  信都 Tín Đô (4 settlement rows via fixes.json), 兖州 Duyện Châu, 会稽 Cối Kê, 井陉 Tỉnh Hình, 侯官 Hầu Quan, 台州 Thai Châu.
- Kept: 琅琊 Lang Gia, 上庸 Thượng Dung, 中牟 Trung Mâu, 东莞 Đông Hoản, 段谷 Đoàn Cốc (段 Đoàn), 赣州 Cám Châu,
  NQ descriptive forms (Núi Võ Đang, Đập Đô Giang...).
- canon_fix.json place entries carry "cat": "place" (build_canon adds them when the name tables lack them) and "from"
  (other spellings: merge.py rewrites them in rows whose Chinese has the place; previous forms that are nobody's name
  everywhere). Result: 308 NQ rows changed; vi_fonts_fix.pack rebuilt and installed (backup *.bak-20261218-geo).
- Other packs (not rebuilt, owner to decide): fixes recorded in ../names_lead.json + ../names_fix.json (307/384/hx25/ming),
  ../renames.json (spellings names.apply cannot see, and 190e by English name) and ../geo/pack_fixes.json (all, incl. sym);
  tools/names.py keeps the geo variants on a rebuild. Picked up by ../tools/finalize.py, then each pack's build.
- Open for the owner: 越巂 (Việt Tây here vs Việt Tuy in 384), 泾州 (Kính Châu kept in hx25/sym: Kinh Châu = 荆州),
  朱提 Chu Đề kept, 大宛 Đại Uyển kept, 浇河 (384 Kiêu Hà / Nhiêu Hà), 辰州 Thần Châu chosen over Thìn Châu.
