# Translation rules: Chinese -> Vietnamese (Total War: Three Kingdoms mod "补天 Butian | New Start Dates: 207 Red Cliffs + 280 All-Stars")

Private, non-commercial fan translation for the owner's own game; nothing is published.

ALSO BINDING (they win over this file where they differ): vi-review/STYLE_PLAIN.md (plain Vietnamese, base-game NQ terms) and the "Do not" rules at the end of this file.

The mod ("Bổ Thiên") adds new start dates to the base game's Three Kingdoms map, using the base game's characters, places, units and mechanics:
- 207 赤壁鏖兵 Red Cliffs (Cao Cao 曹操 after unifying the north, 刘备 at 新野 with 诸葛亮, 孙权 in 江东, 刘表/刘琮/刘琦 in 荆州, 公孙康 in 辽东, 刘璋, 张鲁, 马腾/韩遂, 士燮, Nanman kings, 乌丸/鲜卑 tribes).
- 280 名将集结 All-Stars: famous generals of every era of the Three Kingdoms on one map (Han warlords like 董卓, 袁绍, 公孙瓒, 孙策 next to later Wei/Shu/Wu/Jin people like 司马懿, 邓艾, 钟会, 姜维, 陆抗, 羊祜, 杜预, 王濬, 司马炎).
Texts: event dilemmas/incidents/missions (历史事件 "史事"), effect bundles, victory goals, character skills, unique items (treasures), unit names/descriptions, character biographies, faction mechanics (pooled resources, the "谋议" orders panel), frontend leader descriptions, loading-screen texts, mod warnings.

Each input entry is {id, ctx, zh, tm?}. `ctx` is a hint only (a loc key, or `<lua file>: <code before the string>`). `tm` (when present) lists approved translations of names/terms that appear inside zh: USE THOSE EXACT FORMS. Do not output ctx or tm.

1. Output EXACTLY one entry per input id. Never skip, merge or reorder. Many strings are fragments joined by code: keep leading/trailing spaces and punctuation roles (e.g. "，现有 " -> ", hiện có "; "冷却 " -> "Hồi lại "). Do not add capitals or full stops to fragments that clearly continue.
2. Preserve verbatim: `\n` (literal backslash-n, two chars) and real line breaks, `\t`, `||` (tooltip title/body separator), `[[b]] [[/b]] [[i]] [[/i]] [[col:...]] [[/col]] [[img:...]]`, `{{tr:...}}`, `{{...}}`, `%d` `%s` `%1` `%%`, digits, ASCII words/keys/ids, `+8`, `-10%`, `≥`, `→` etc. Same number of each tag, in sensible positions. A string that is only an id/key/number/symbol stays as it is.
3. Proper names: standard Sino-Vietnamese (Hán Việt) reading, each syllable capitalised for names (Tào Tháo, Gia Cát Lượng, Kinh Châu, Giang Đông). Use the forms Vietnamese readers know from Tam Quốc diễn nghĩa and the base game's Vietnamese (NQ Việt hóa): 曹操 Tào Tháo, 刘备 Lưu Bị, 孙权 Tôn Quyền, 诸葛亮 Gia Cát Lượng, 司马懿 Tư Mã Ý, 张郃 Trương Cáp, 于禁 Vu Cấm, 黄巾 Khăn Vàng, 南蛮 Nam Man, 祝融 Chúc Dung.
   - The `tm` hints carry the decided spelling (vanilla canon names with the lead's decisions). Follow them exactly.
   - Surnames (lead decision, over NQ): 吕 = Lã (Lã Bố, Lã Mông, Lã Đại, Lã Khải); 段 = Đoàn; 任 = Nhậm; 曾 = Tăng; 长孙 = Trưởng Tôn; 毌丘 = Quán Khâu; 诸葛 = Gia Cát; 夏侯 = Hạ Hầu; 公孙 = Công Tôn; 司马 = Tư Mã; 皇甫 = Hoàng Phủ; 太史 = Thái Sử.
   - Tribes/peoples: 乌桓/乌丸 Ô Hoàn, 鲜卑 Tiên Ti, 匈奴 Hung Nô, 羌 Khương, 氐 Đê, 山越 Sơn Việt, 南蛮 Nam Man, 单于 thiền vu; tribal personal names in Hán Việt (蹋顿 Đạp Đốn, 轲比能 Kha Bỉ Năng, 步度根 Bộ Độ Căn, 树机能 Thụ Cơ Năng).
   - Titles: X王 as a title with a place: "Hán Trung vương", "Ngụy vương" (lower-case vương). Office with a place in Vietnamese order: "thái thú Nam Quận", "thứ sử Kinh Châu", "châu mục Ích Châu" (lower case unless right before a name or at the start of a label).
   - A woman's "X氏" = "X thị"; 夫人 = phu nhân.
   - Single-character or two-character entries in name tables (ctx starts with names_name_): reading only, no extra words.
   - Rebel/separatist faction names "X叛党" -> "Phản quân X"; "X·Y" keeps the middle dot: "离心自立·张燕" -> "Ly khai tự lập · Trương Yên".
4. Era names and years: 建安十三年 -> năm Kiến An thứ 13; 太康元年 -> năm Thái Khang thứ nhất; (208年) -> (năm 208). Seasons 春夏秋冬 -> xuân, hạ, thu, đông; 秋收 = mùa gặt (NQ).
5. Terms (base game NQ wording, fixed): 回合 lượt; 势力/派系 thế lực; 部曲 cánh quân (in stat lines); 军队 quân đội; 士气 sĩ khí; 维护费 phí duy trì; 公共秩序 trị an; 满意度 độ hài lòng; 声望 danh vọng (派系声望 uy vũ thế lực); character attributes in stat lines use the base game's attribute names: 威望/权威 Uy quyền, 智谋/智略 Mưu trí, 专长/专精 Sở trường, 坚毅/毅力 Nghị lực, 本能 Bản năng (in prose 威望 = uy vọng / uy tín); 单挑 giao đấu (duel); 卫队 thân binh; 血量 sinh mệnh; 钱/金钱 tiền; 国库 ngân khố; 粮草 lương thảo; 附庸 chư hầu; 同盟 đồng minh; 宣战 tuyên chiến; 外交关系 quan hệ ngoại giao; 腐败 tham nhũng; 人口 dân số; 招募 chiêu mộ; 效果 hiệu ứng; 冷却 thời gian hồi ("冷却 3 回合" = "Hồi lại 3 lượt"); 任务 nhiệm vụ; 事件 sự kiện; 抉择 lựa chọn; 史事 sự kiện lịch sử; 天命 Thiên mệnh; 汉帝国 Đế quốc Đại Hán (NQ).
   Mod terms (lead glossary, use exactly): 补天 Bổ Thiên (the mod's name); 谋议 Bàn mưu (the orders panel); 令 lệnh; 国策 quốc sách; 条件特技 đặc tính có điều kiện; resource names 人望 Nhân vọng, 汉祚 Vận Hán, 合从 Hợp tung, 锐气 Nhuệ khí, 攻心 Công tâm, 宽政 Khoan chính, 东州 Đông Châu, 通款 Ngầm giao, 信义 Tín nghĩa, 气运 Khí vận, 韬晦 Ẩn mình, 夷三族 Tru di tam tộc, 基业 Cơ nghiệp, 汉化 Hán hóa, 督造 Đóng thuyền, 养士 Nuôi kẻ sĩ, 朝望 Uy tín triều đình, 信众 Tín đồ, 收亡纳叛 Thu nạp kẻ trốn, 英姿 Anh tư, 锋锐 Mũi nhọn, 降将名册 Danh sách hàng tướng; 赤壁鏖兵 Huyết chiến Xích Bích; 名将集结 Danh tướng hội tụ; 一年五回合 Một năm 5 lượt; 一年十回合 Một năm 10 lượt; 重构中 đang làm lại.
6. Style: natural, fluent Vietnamese for a strategy-game / history reader. Event descriptions, biographies and quotations from 三国志 etc. become readable modern Vietnamese prose (keep every fact, name and number; do not summarise or drop sentences). Classical quotations: translate the meaning plainly; source references like （志22 陈群传） stay as a short reference: "(Tam Quốc chí, q.22, Trần Quần truyện)". Short UI labels (buttons, titles, skill/item/unit/effect names, choice buttons) stay short because panel widths are fixed. Proper Vietnamese diacritics, Unicode NFC.
7. Quotation marks 「」『』“” -> “ ”; 《》 -> plain title (Tam Quốc chí, Hậu Hán thư, Tấn thư). Chinese punctuation -> Vietnamese/ASCII (，→, 。→. ：→: ；→; （）→() 、→, ！→! ？→? 【】→[ ]), `·` kept as a middle dot with spaces between names/titles, natural spacing.
8. Write the result as a JSON file: an object {"<id>": "<vietnamese>", ...} (ids as strings) with the Write tool. It must be valid JSON: escape double quotes, and a literal backslash-n in the source must appear as `\\n` inside the JSON string, while a real line break in the source must appear as `\n`.
9. Do not (lead rulings):
   - Do not change pronouns or forms of address arbitrarily: mod help text addresses the player as "bạn"; in-world speech may use ta / ngươi / bệ hạ / chúa công / minh công as the source implies.
   - Do not invent name spellings different from the tm hints or this file: the same person/place gets the same spelling everywhere.
   - Do not replace common, well-understood words or turn game terms into literal English calques; do not copy Chinese syllable by syllable when a common Vietnamese word says the same thing (binh mã → quân, tiến công → tấn công, tru sát → giết, quy phụ → theo về, thủy sư → thủy quân).
   - A label must stay short: unit, skill, item, effect, mission and choice titles may not be much longer than an equivalent Vietnamese game label.
   - 直辖 X in objectives = "trực tiếp nắm giữ X" (direct control), never "trực thuộc X".
   - Strings starting with 侧重风格： start with "Lối chơi tập trung: " (base game NQ wording).
   - Write helper scripts only in your own scratch folder; never touch other files.
