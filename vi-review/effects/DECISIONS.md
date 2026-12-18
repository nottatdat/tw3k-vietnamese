# Effect wording — decisions (lead, 2026-12-19)

One Vietnamese form per game effect label, in the reviewed base-game text (vi_fonts_fix) and every mod pack.
Machinery: `efx.py` (shared, read by every build) + `effect_forms.json` (written by `tools/rules_src.py`, edit THAT file)
+ `effect_labels_auto.json` (written by `tools/simulate.py --derive`). See STATE.md for the pipeline and checks.

## Policy
- Vanilla rows are grouped by their English label (the base game is played in English with NQ); Chinese-mod rows by
  their Chinese label (190E by English). Rows whose labels differ in English keep different forms even when CA's zh is
  the same (e.g. "food production (farming)" = sản xuất lương thực (nông nghiệp) vs "food from farming" = lương thực từ nông nghiệp).
- The base-game form wins when it is good (cards policy); NQ forms are overridden where wrong/clumsy or where NQ itself
  had several forms (reasons below). Mod-only labels take the most frequent form across our packs.
- Number formatting is kept per row ("[[b]]%+n%[[/b]] bổ sung quân" vs "Bổ sung quân [[b]]%+n%[[/b]]"); only the label
  words change. A space is added between a label and a following [[b]]%... (Butian/hx25 rows had "Sĩ khí[[b]]+n").
- Capitalisation: the label is capitalised when it opens the row (or the "Title · " part), else as stored (lower case
  unless it starts with a name).
- Effect lines inside other texts (faction traits, Butian payloads, Lua tooltips) get only the "inline" phrase rules, and
  only when the Chinese source carries an amount (+5, -10%).
- `tỷ lệ` → `tỉ lệ` in effect stat lines (NQ 40 / 8).

## Families (parallel structure)
- Unit-scoped stat bonuses: "<chỉ số> cho <loại quân>" (vanilla 58 cho / 9 của): sát thương cận chiến cho bộ binh cận chiến,
  né tránh cận chiến cho …, thưởng xung phong cho mọi đạo quân, sĩ khí cho bộ binh. Not when the scope is the enemy.
- Costs: plain genitive, no cho/của/"các đạo": "phí chiêu mộ kỵ binh", "phí duy trì quân Nam Man", "phí chiêu mộ và duy trì
  cánh quân hiệu úy", "phí duy trì mọi đạo quân". "chi phí" only for building costs (chi phí xây dựng).
- 所有部队 / all units = "mọi đạo quân"; 所有派系 / all factions = "mọi thế lực"; all recruits = "mọi tân binh".
- Income: "thu nhập từ <nguồn>" (NQ had both "thu nhập (X)" and "thu nhập từ X"; Butian "Tổng sản lượng (từ X)").
- Food production: "sản xuất lương thực (<nguồn>)".
- Recruitable units: "<quân> khả dụng để chiêu mộ" / "…: %+n" (vanilla, 63 rows); 190E "Có thể chiêu mộ X" / "Số lượng X có thể
  chiêu mộ" converted; where 190E's English equals a vanilla label the vanilla row is used whole (NQ unit names).

## Where we override NQ (vanilla rows changed, 176 rows in vi_fonts_fix)
- **Replenishment = bổ sung quân** (was hồi quân in most effect rows). NQ splits 64 hồi quân / 54 bổ sung quân overall, its
  REPLENISHMENT header says BỔ SUNG QUÂN, and "hồi quân" also reads as "march the army home" (回军). Applied to every
  vanilla row whose English has "replenish" (effects + UI tooltips), so effect lines and panels agree.
- **Ranged / missile = bắn xa** (NQ mixed xạ kích / tầm xa / bắn xa): sát thương bắn xa, quân bắn xa, kỵ binh bắn xa,
  tỉ lệ đỡ đòn bắn xa (was 3 forms for "ranged block chance"), sát thương bắn xa xuyên giáp. Unit-card stat already says
  "Sát thương bắn xa"; TERMS lists "quân bắn xa".
- Campaign movement range = phạm vi di chuyển trên bản đồ chiến dịch (NQ: trong/trên, tầm/phạm vi).
- Diplomatic relations with all factions = quan hệ ngoại giao với mọi thế lực (NQ 3 forms).
- Chance of capturing enemy officers = tỉ lệ bắt tướng địch sau trận (shorter than NQ's, same meaning).
- Tributaries income = thu nhập ngoại giao từ cống nạp (NQ cống nạp 68 / triều cống 14).
- Starting rank: cấp bậc khởi đầu (NQ also "cấp bắt đầu", "cấp khởi đầu").
- Charge speed = tốc độ xung phong (one NQ row had xung kích; TERMS Charge = xung phong); melee attack rate = tốc độ đánh cận chiến.
- Food production: "(công vụ)" / "(tướng lĩnh)" tags NQ added to plain "food production" rows dropped.
- Enables: Stalk = Khả dụng: Rình mồi (the ability's own name row; NQ had Rình rập / Ẩn thân).
- Imperial guard garrison retinue = Cánh quân cấm vệ đồn trú (2 NQ forms).
- Ammunition for archers = đạn dược cho cung thủ (stat label Ammunition = đạn dược, as the other vanilla ammo rows).

## Kept as NQ / not unified
- "Unlocks court position: Chancellor" (Tướng quốc) vs "Prime Minister" (Thừa tướng): different English, TERMS.
- "construction cost (military)" rows whose CA Chinese says 维持费: NQ follows the English, correct.
- Prose effect descriptions are not rewritten beyond the term rules.
- "xác suất" stays in prose and in other labels (ambush success chance = xác suất phục kích thành công).

## Rules (effect_forms.json)
| id | zh gate | en gate | scope | why |
|---|---|---|---|---|
| replenish | `补员` | `replenish` | effect | Replenishment = bổ sung quân. NQ splits hồi quân 64 / bổ sung quân 54 (the UI header REPLENISHMENT is BỔ SUNG QUÂN); "hồi quân" also reads as "march the army back" (回军). Our packs said bổ sung quân (số). |
| replenish-vanilla-ui | `` | `replenish` | all | same term in the rest of the vanilla UI (vi_fonts_fix only), so tooltips and effect lines agree |
| replenish-inline | `补员` | `` | inline |  |
| all-units | `所有部队|全体部队|全部部队|所有单位|全军部队` | `\ball (?:of your )?units\b` | label | 所有部队 / all units = mọi đạo quân (Unit = đạo quân, TERMS; vanilla majority 35) |
| recruit-cost | `征募|招募` | `recruitment(?: and upkeep)? cost` | label | "phí chiêu mộ <quân>" like "phí duy trì" (TERMS); vanilla phí chiêu mộ 44 / chi phí 10; costs take the plain genitive, no cho/của/các đạo |
| recruit-cost-inline | `征募费用|招募费用` | `` | inline |  |
| upkeep | `维持费` | `upkeep` | label | Upkeep = phí duy trì (TERMS); same plain genitive as phí chiêu mộ: "phí duy trì kỵ binh", "phí duy trì mọi đạo quân" |
| upkeep-inline | `维持费` | `` | inline |  |
| ranged | `远程|弓|弩|投|射` | `ranged|missile|archer|crossbow|javelin` | effect +inline | Ranged/missile = bắn xa (TERMS "quân bắn xa"; unit-card stat "Sát thương bắn xa"; NQ bắn xa 135 / xạ kích 46 / tầm xa 28) |
| charge-bonus | `冲锋加成|冲锋` | `charge bonus|\bcharge\b` | label +inline | Charge bonus = thưởng xung phong (vanilla stat) |
| charge-speed | `冲锋速度` | `charge speed` | effect +inline | Charge = xung phong (TERMS) |
| melee-rate | `近战攻速|近战攻击速率|近战攻击速度` | `melee attack rate` | effect +inline | vanilla tốc độ đánh 9 / tốc độ tấn công 4 |
| unit-cho | `^(?![\s\S]*敌)` | `^(?![\s\S]*enem)` | label | "<chỉ số> cho <loại quân>" everywhere (vanilla 58 cho / 9 của) |
| movement | `移动范围` | `campaign movement range` | inline | vanilla phạm vi 4 / tầm 2; "trên bản đồ" (NQ also has "trong") |
| pop-growth | `人口增长` | `population growth` | inline | vanilla tăng trưởng dân số 34 / tăng dân số 8 |
| income | `产值` | `\bincome\b` | inline | 产值 / income = thu nhập (vanilla); one pattern "thu nhập từ <nguồn>" (NQ had both "thu nhập (X)" and "thu nhập từ X") |
| commerce | `商业` | `commerce` | inline | Commerce = thương nghiệp (vanilla income rows) |
| food | `粮食产量` | `food production` | effect +inline | Food production = sản xuất lương thực (vanilla 31 / sản lượng 16); farming = nông nghiệp |
| all-factions | `所有派系|全部派系|所有势力` | `all factions` | inline | "mọi thế lực", parallel with "mọi đạo quân"; Butian majority (38); NQ had 3 forms |
| han-factions | `汉帝国` | `han empire` | inline | the Han = nhà Hán (TERMS), vanilla form |
| x-factions | `派系的?外交关系` | `diplomatic relations with .*factions` | inline | vanilla "với các thế lực X" |
| faction-support | `派系支持` | `faction support` | inline |  |
| threat | `战略威胁` | `strategic threat` | inline | vanilla UI "Mối đe dọa chiến lược" |
| start-rank | `新募|初始等级|部队等级` | `starting rank` | label +inline |  |
| ammo | `箭矢` | `ammunition|\bammo\b` | label +inline | stat label Ammunition = đạn dược (vanilla effect rows; TERMS allows it for the label) |
| capture | `俘获敌方将领|俘获敌将` | `chance of capturing enemy` | inline | shorter than NQ "tỉ lệ bắt được tướng lĩnh quân địch sau trận chiến", same meaning |
| tribute | `纳贡` | `tributar` | inline | Tribute = cống nạp (NQ 68 / triều cống 14) |
| admin-pos | `太守位` | `administrator positions` | effect +inline | NQ "chức thái thú" 33 / "vị trí thái thú" 1 |
| positions | `可用的 ?职位` | `^available positions` | effect |  |
| enables | `启用` | `` | effect | Enables: X = Khả dụng: X (vanilla) |
| recruitable | `^(?:[^·]*·)?可招募的` | `available for recruitment` | label | vanilla pattern "X khả dụng để chiêu mộ" (63 rows); 190E had "Có thể chiêu mộ X" / "Số lượng X có thể chiêu mộ" |
| mil-infra | `军武设施` | `military infrastructure` | effect |  |
| estates | `家族基业` | `family estates` | effect |  |
| pass-store | `关隘积储` | `` | effect |  |

## Exact labels (hand, effect_forms.json `labels`)
| source label | form |
|---|---|
| zh:部队射程 | tầm bắn |
| zh:步兵士气 | sĩ khí cho bộ binh |
| zh:骑兵冲锋加成 | thưởng xung phong cho kỵ binh |
| en:charge bonus for cavalry | thưởng xung phong cho kỵ binh |
| zh:战役地图移动范围 | phạm vi di chuyển trên bản đồ chiến dịch |
| en:campaign movement range | phạm vi di chuyển trên bản đồ chiến dịch |
| zh:新募部队等级 | cấp bậc khởi đầu cho mọi tân binh |
| en:starting rank for all recruits | cấp bậc khởi đầu cho mọi tân binh |
| zh:箭矢容量 | đạn dược |
| zh:弓箭手箭矢数量 | đạn dược cho cung thủ |
| en:ammunition for archers | đạn dược cho cung thủ |
| zh:可招募的东州射声士和东州卫军 | Xạ thủ và vệ binh Đông Châu khả dụng để chiêu mộ |
| en:Dongzhoubing Marksmen and Defenders available for recruitment | Xạ thủ và vệ binh Đông Châu khả dụng để chiêu mộ |
| zh:可用太守位 | chức thái thú khả dụng |
| zh:远程格挡概率 | tỉ lệ đỡ đòn bắn xa |
| en:ranged block chance | tỉ lệ đỡ đòn bắn xa |
| zh:近战攻速 | tốc độ đánh cận chiến |
| en:melee attack rate | tốc độ đánh cận chiến |
| en:food production | sản xuất lương thực |
| zh:羽林军守备部曲 | Cánh quân cấm vệ đồn trú |
| en:Imperial guard garrison retinue | Cánh quân cấm vệ đồn trú |
| en:This resource automatically decays each turn | Loại tài nguyên này sẽ tự động giảm dần mỗi lượt |
| en:Wealth alignment per turn | trận doanh Tài phú mỗi lượt |
| zh:产值(所有来源) | thu nhập từ mọi nguồn |
| zh:来自纳贡的外交收入 | thu nhập ngoại giao từ cống nạp |
| zh:冲击骑兵和近战骑兵冲锋速度 | tốc độ xung phong cho kỵ binh xung kích và kỵ binh cận chiến |
| en:charge speed for shock and melee cavalry | tốc độ xung phong cho kỵ binh xung kích và kỵ binh cận chiến |
| zh:弩兵部队远程杀伤 | sát thương bắn xa cho quân nỏ |
| en:ranged damage for crossbows | sát thương bắn xa cho quân nỏ |
| zh:远程部队攻击速率 | tốc độ bắn cho quân bắn xa |
| en:attack rate for ranged units | tốc độ bắn cho quân bắn xa |
| zh:与多数派系的外交态度(战略威胁) | thái độ ngoại giao của hầu hết thế lực (mối đe dọa chiến lược) |
| zh:启用:游击部署 | Khả dụng: Bố trận du kích |
| en:Enables: Guerrilla Deployment | Khả dụng: Bố trận du kích |
| zh:启用:潜行 | Khả dụng: Rình mồi |
| en:Enables: Stalk | Khả dụng: Rình mồi |
| zh:部队补员 | bổ sung quân |
| en:replenishment | bổ sung quân |
| zh:征募费用 | phí chiêu mộ |
| en:recruitment cost | phí chiêu mộ |
| zh:所有部队的维持费用 | phí duy trì mọi đạo quân |
| en:upkeep for all units | phí duy trì mọi đạo quân |
| zh:所有部队冲锋加成 | thưởng xung phong cho mọi đạo quân |
| zh:骑兵部队征募费用 | phí chiêu mộ kỵ binh |
| en:recruitment cost for cavalry units | phí chiêu mộ kỵ binh |
| zh:骑兵部队维持费 | phí duy trì kỵ binh |
| en:upkeep for cavalry units | phí duy trì kỵ binh |
| zh:南蛮部队征募费用 | phí chiêu mộ quân Nam Man |
| zh:可用的 职位 | chức vụ khả dụng |
| zh:军武设施建造成本 | chi phí xây dựng (hạ tầng quân sự) |
| zh:家族基业产值 | thu nhập từ cơ nghiệp gia tộc |
| en:income from family estates | thu nhập từ cơ nghiệp gia tộc |
| zh:关隘积储:被围断粮时减员 | Dự trữ cửa ải: hao quân khi bị vây và đứt lương |
| zh:觅粮所得{{tr:military_supplies}}(位于非友方领土时) | {{tr:military_supplies}} kiếm được (lãnh thổ không thân thiện) |
| zh:派系支持 | ủng hộ thế lực |
| zh:人口增长 | tăng trưởng dân số |
| en:population growth | tăng trưởng dân số |
| zh:与所有派系的外交关系 | quan hệ ngoại giao với mọi thế lực |
| en:diplomatic relations with all factions | quan hệ ngoại giao với mọi thế lực |
| zh:与汉帝国派系的外交关系 | quan hệ ngoại giao với các thế lực nhà Hán |
| zh:战后俘获敌方将领几率 | tỉ lệ bắt tướng địch sau trận |
| en:chance of capturing enemy officers post-battle | tỉ lệ bắt tướng địch sau trận |

## Derived labels (effect_labels_auto.json: vanilla form for 190E rows with the same English label)
| source label | form |
|---|---|
| en:Fire Archers available for recruitment | Cung thủ tên lửa khả dụng để chiêu mộ |
| en:Javelin Throwers available for recruitment | Lính ném lao khả dụng để chiêu mộ |
| en:Nanman Warriors available for recruitment | Chiến binh Nam Man khả dụng để chiêu mộ |
| en:Nanzhong Elephants available for recruitment | Tượng binh Nam Trung khả dụng để chiêu mộ |
| en:Qiang Hunters available for recruitment | Thợ săn người Khương khả dụng để chiêu mộ |
| en:Qiang Marauders available for recruitment | Quân cướp phá người Khương khả dụng để chiêu mộ |
| en:Qiang Raiders available for recruitment | Đội đột kích người Khương khả dụng để chiêu mộ |
| en:Southern Elephants available for recruitment | Tượng binh phương Nam khả dụng để chiêu mộ |
| en:Valley Tribesmen available for recruitment | Người thung lũng khả dụng để chiêu mộ |
| en:War Elephants available for recruitment | Voi chiến khả dụng để chiêu mộ |
| en:Xianbei Horse Archers available for recruitment | Cung kỵ binh Tiên Ti khả dụng để chiêu mộ |
| en:Xianbei Riders available for recruitment | Kỵ binh Tiên Ti khả dụng để chiêu mộ |
| en:Xiongnu Cataphracts available for recruitment | Thiết kỵ Hung Nô khả dụng để chiêu mộ |
| en:Xiongnu Cavalry available for recruitment | Kỵ binh Hung Nô khả dụng để chiêu mộ |
| en:Yue Remnant Warriors available for recruitment | Dũng sĩ Việt tàn dư khả dụng để chiêu mộ |
| en:Yue Tribesmen available for recruitment | Bộ tộc người Việt khả dụng để chiêu mộ |
