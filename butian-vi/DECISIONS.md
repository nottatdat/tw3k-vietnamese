# Butian lead decisions log (binding for all chunks)
- Names: vi-review/nq/canon_names.json (vanilla names, our spellings) > glossary.json > names chunk output > TM (NQ base < 384).
  Surnames over NQ: 吕 Lã, 段 Đoàn, 任 Nhậm, 曾 Tăng, 长孙 Trưởng Tôn (owner decision 2026-12-18: our spellings win).
- 补天 = Bổ Thiên (the mod). 谋议 = Bàn mưu (orders panel title). 重构中 = đang làm lại.
- Character attributes in stat lines follow the base game UI: 威望 Uy quyền, 智谋 Mưu trí, 专长 Sở trường, 坚毅 Nghị lực, 本能 Bản năng.
- Pooled-resource names: see RULES.md 5 (short labels, capitalised first letter only).
- 侧重风格： = "Lối chơi tập trung: " (NQ).
- 显赫值 (士燮 faction resource) = Hiển hách. Generals' titles: "Phiêu Kỵ tướng quân", "Trấn Nam tướng quân" (title words capitalised, "tướng quân" lower case); 裨将军 = tì tướng quân.
- Vanilla UI terms follow vi-review/nq/TERMS.md (NQ review lead) for consistency with the reviewed base game: 单挑 = đấu tướng (was giao đấu), 粮草 in stat lines = lương thực (prose army supplies may stay lương thảo), 建筑 = công trình, 贸易 = giao thương. Applied in tools/build.py TERM_POST.
- Canon spellings changed mid-run (士燮 Sĩ Nhiếp, 傅燮 Phó Nhiếp): build.py ALIAS/GALIAS rewrites stale hint spellings.
- Canon audit by the NQ review lead (2026-12-18 late): canon corrections (vi-review/nq/canon_fix.json, canon_changes.json:
  郭汜 Quách Dĩ, 刘禅 Lưu Thiện, 田楷 Điền Khải, 孙皎 Tôn Kiểu, 士廞 Sĩ Hâm, 毌丘甸 Quán Khâu Điện, 干吉 Can Cát,
  番禺 Phiên Ngung, 离石 Ly Thạch, 力微 Lực Vi, 甄夫人 Chân Phu Nhân ...; faction canon = reviewed vanilla faction rows).
  build.py turns previous canon forms into stale aliases and fixes stale single readings of corrected characters
  (丁廙 Đinh Dị, 刘熙 Lưu Hy, 张既 Trương Ký). Left: "Trương Kí, Vệ Kí" in one row (觊 also reads kí), 孙楷 bare "Giai"
  in one row (皆 reads giai), 桑干 Tang Càn (place). Backup of the previous installed pack: data/butian_vi.pack.bak-20261218-canonfix.
- Geo check (2026-12-18 late, NQ review lead): place spellings follow canon_fix.json place entries; their "from" spellings are
  stale aliases in build.py (replaced the hard-coded 下邳 alias). 下邳 = Hạ Bì (owner), 并州 Tịnh Châu, 乐安 Lạc An, 乐陵 Lạc Lăng,
  阳乐 Dương Lạc, 临泾 Lâm Kinh, 枹罕 Phù Hãn, 龟兹 Quy Từ, 月氏 Nguyệt Chi, 蒲坂 Bồ Bản, 猇亭 Hào Đình, 皖城 Hoàn Thành, 巫峡 Vu Hiệp,
  鄢陵 Yên Lăng, 广郁 Quảng Uất (see vi-review/nq/DECISIONS.md "Geo check"). Rebuilt, verified, installed (backup data/butian_vi.pack.bak-20261218-geo).
- 280 start date 名将集结 = "Quần anh hội tụ" (owner 2026-12-18; was "Danh tướng hội tụ"): glossary.json entry + TERM_POST rule in
  tools/build.py (every row whose Chinese has 名将集结: campaign name, playable areas, end texts, lt_frontend_timeline Lua).
- Lead rulings 2026-12-18 (rebuild): 越巂 Việt Tây, 浇河 Kiêu Hà (canon_fix place entries; old spellings are stale aliases).
- 髀肉复生 (Lưu Bị subtitle) = "Chí lớn chưa thành" (owner pick), 髀肉之叹 = "Than thịt đùi" (owner question 2026-12-18; were 3 different forms incl. "Thịt đùi lại nở").
- 2026-12-19 owner: 冷却 N 回合 = "Hồi trong N lượt" (was "Hồi lại"); 持续 = "Kéo dài N lượt" OK; 何时可下 = "Khả dụng:" on the order cards.
- 2026-12-19 owner, order cards: 更进一步 = "Bậc tiếp theo:"; 每局一次 = "Mỗi ván một lần"; 永久生效 = "Hiệu lực vĩnh viễn".
