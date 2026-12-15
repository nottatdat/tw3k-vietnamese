# Translate leftover English game text → Vietnamese (TW3K, private fan translation)

The input is a JSON list of {id, en}. `id` is the loc key, which gives context:
- aide_de_camp = battle advisor voice line shown as text;
- ceo_nodes = item, trait or career text;
- effects_description = effect line;
- land_units = unit.

Rules:
- Translate into natural, plain Vietnamese. Follow vi-review/STYLE_PLAIN.md: no invented Hán Việt.
- Use the base game's Vietnamese terms (NQ Việt hoá):
  - Máu (health), sĩ khí (morale), thế lực (faction), chiêu mộ (recruit), tướng (general), quân đoàn / đạo quân (army);
  - "X available for recruitment" → "Có thể chiêu mộ X".
- Character names: Hán Việt (Liu Bei = Lưu Bị, Cao Cao = Tào Tháo, Ju Shou = Thư Thụ, Wang Xiu = Vương Tu, Cai Yong = Thái Ung, Dong Zhuo = Đổng Trác).
- Unit names inside effect lines: translate them as unit names, in Vietnamese word order. Place names stay Hán Việt: Jizhou = Ký Châu, Xiliang = Tây Lương, Xiongnu = Hung Nô, Xianbei = Tiên Ti, Heishan = Hắc Sơn.
- Keep every [[tag]], {{tag}}, %s / %d / %n placeholder, \n and number exactly, in the same order. Keep the trailing spaces.
- Developer junk (debug text, "[WARHAMMER CONTENT…]", "contact Matthew …") → copy the English unchanged.
- Output: a JSON object {"<id>": "<vietnamese>"} with every input id. Validate it with python3: it parses, has the same id set, and keeps the tags.
