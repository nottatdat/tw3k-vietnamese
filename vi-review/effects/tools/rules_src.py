"""Source of effect_forms.json (hand rules + hand labels). Edit here, then: python3 -I tools/rules_src.py"""
import json, os
W = r'(?i)'
STAT = (r'sát thương cận chiến|sát thương bắn xa|sát thương xuyên giáp|sát thương vũ khí|sát thương|né tránh cận chiến|'
        r'thưởng xung phong|tốc độ xung phong|tốc độ bắn|tốc độ đánh cận chiến|tốc độ đánh|tốc độ di chuyển|tốc độ|tầm bắn|'
        r'đạn dược|hộ giáp|sĩ khí|tỉ lệ đỡ đòn bắn xa|kháng sát thương|kháng mệt mỏi|công kích cận chiến|phòng ngự cận chiến|sinh mệnh')
R = []
def rule(id, zh, en, sub, scope='effect', why='', inline=False):
    R.append({'id': id, 'zh': zh, 'en': en, 'sub': sub, 'scope': scope, 'why': why, 'inline': inline or scope == 'inline'})

# --- term families (order matters: later rules see earlier results)
rule('replenish', '补员', r'replenish', [[W + r'\bbổ sung quân số\b', 'bổ sung quân'], [W + r'\bhồi quân của đội quân\b', 'bổ sung quân'],
     [W + r'\bhồi quân\b', 'bổ sung quân']],
     why='Replenishment = bổ sung quân. NQ splits hồi quân 64 / bổ sung quân 54 (the UI header REPLENISHMENT is BỔ SUNG QUÂN); '
         '"hồi quân" also reads as "march the army back" (回军). Our packs said bổ sung quân (số).')
rule('replenish-vanilla-ui', None, r'replenish', [[W + r'\bhồi quân\b', 'bổ sung quân']], scope='all',
     why='same term in the rest of the vanilla UI (vi_fonts_fix only), so tooltips and effect lines agree')
rule('replenish-inline', '补员', None, [[W + r'\bbổ sung quân số\b', 'bổ sung quân'], [W + r'\bhồi quân\b', 'bổ sung quân']], scope='inline')
rule('all-units', '所有部队|全体部队|全部部队|所有单位|全军部队', r'\ball (?:of your )?units\b',
     [[W + r'\bmọi (?:cánh quân|đơn vị)\b', 'mọi đạo quân'], [W + r'\b(?:tất cả|toàn bộ)(?: các)? đạo quân\b', 'mọi đạo quân'],
      [W + r'\b(cho |của )?toàn quân\b', r'\1mọi đạo quân']], scope='label',
     why='所有部队 / all units = mọi đạo quân (Unit = đạo quân, TERMS; vanilla majority 35)')
rule('recruit-cost', '征募|招募', r'recruitment(?: and upkeep)? cost',
     [[W + r'\bchi phí chiêu mộ', 'phí chiêu mộ'],
      [W + r'\bphí chiêu mộ( và duy trì)? (?:cho |của )?các đạo quân ', r'phí chiêu mộ\1 quân '],
      [W + r'\bphí chiêu mộ( và duy trì)? (?:cho |của )?các đạo ', r'phí chiêu mộ\1 '],
      [W + r'\bphí chiêu mộ( và duy trì)? (?:cho|của) ', r'phí chiêu mộ\1 ']], scope='label',
     why='"phí chiêu mộ <quân>" like "phí duy trì" (TERMS); vanilla phí chiêu mộ 44 / chi phí 10; costs take the plain genitive, no cho/của/các đạo')
rule('recruit-cost-inline', '征募费用|招募费用', None, [[W + r'\bchi phí chiêu mộ', 'phí chiêu mộ']], scope='inline')
rule('upkeep', '维持费', r'upkeep',
     [[W + r'\bchi phí duy trì', 'phí duy trì'],
      [W + r'\bphí duy trì (?:cho |của )?các đạo quân ', 'phí duy trì quân '],
      [W + r'\bphí duy trì (?:cho |của )?các đạo ', 'phí duy trì '],
      [W + r'\bphí duy trì (?:cho|của) ', 'phí duy trì ']], scope='label',
     why='Upkeep = phí duy trì (TERMS); same plain genitive as phí chiêu mộ: "phí duy trì kỵ binh", "phí duy trì mọi đạo quân"')
rule('upkeep-inline', '维持费', None, [[W + r'\bchi phí duy trì', 'phí duy trì']], scope='inline')
rule('ranged', '远程|弓|弩|投|射', r'ranged|missile|archer|crossbow|javelin',
     [[W + r'\bsát thương (?:phá|xuyên) giáp (?:xạ kích|tầm xa)', 'sát thương bắn xa xuyên giáp'],
      [W + r'\b(?:xuyên|phá) giáp (?:tầm xa|xạ kích)\b', 'xuyên giáp bắn xa'],
      [W + r'\bsát thương (?:xạ kích|tầm xa|tên đạn)', 'sát thương bắn xa'],
      [W + r'\bquân (?:bắn tầm xa|xạ kích|tầm xa)\b', 'quân bắn xa'],
      [W + r'\b(?:xác suất|tỉ lệ|tỷ lệ) (?:đỡ đòn tầm xa|chặn xạ kích|đỡ tên đạn|đỡ đòn bắn xa)', 'tỉ lệ đỡ đòn bắn xa'],
      [W + r'\bkỵ binh xạ kích\b', 'kỵ binh bắn xa'],
      [W + r'\btốc độ (?:tấn công|bắn) (?:của|cho) quân bắn xa\b', 'tốc độ bắn cho quân bắn xa']],
     why='Ranged/missile = bắn xa (TERMS "quân bắn xa"; unit-card stat "Sát thương bắn xa"; NQ bắn xa 135 / xạ kích 46 / tầm xa 28)', inline=True)
rule('charge-bonus', '冲锋加成|冲锋', r'charge bonus|\bcharge\b',
     [[W + r'\bsức xung phong\b', 'thưởng xung phong'], [W + r'(?<![Tt]hưởng )(?<![Tt]ốc độ )(?<![Cc]hống )\bxung phong (cho|của) ', r'thưởng xung phong \1 ']],
     scope='label', why='Charge bonus = thưởng xung phong (vanilla stat)', inline=True)
rule('charge-speed', '冲锋速度', r'charge speed', [[W + r'\btốc độ xung kích\b', 'tốc độ xung phong']], why='Charge = xung phong (TERMS)', inline=True)
rule('melee-rate', '近战攻速|近战攻击速率|近战攻击速度', r'melee attack rate', [[W + r'\btốc độ tấn công cận chiến\b', 'tốc độ đánh cận chiến']],
     why='vanilla tốc độ đánh 9 / tốc độ tấn công 4', inline=True)
rule('unit-cho', r'^(?![\s\S]*敌)', r'^(?![\s\S]*enem)',
     [[W + r'(?<!\w)(' + STAT + r') của (?!(?:quân |kẻ )?địch\b)(?=(?:mọi |các |toàn bộ )?(?:đạo |quân |bộ binh|kỵ binh|cung|lính|nỏ|thú|pháo|dân binh|nhân vật|tướng|cánh quân|voi|tượng))', r'\1 cho ']],
     scope='label', why='"<chỉ số> cho <loại quân>" everywhere (vanilla 58 cho / 9 của)')
rule('movement', '移动范围', r'campaign movement range',
     [[W + r'\b(?:tầm|phạm vi) di chuyển (?:trên|trong) bản đồ chiến dịch', 'phạm vi di chuyển trên bản đồ chiến dịch']], scope='inline',
     why='vanilla phạm vi 4 / tầm 2; "trên bản đồ" (NQ also has "trong")')
rule('pop-growth', '人口增长', r'population growth', [[W + r'\btăng dân số\b', 'tăng trưởng dân số']], scope='inline',
     why='vanilla tăng trưởng dân số 34 / tăng dân số 8')
rule('income', '产值', r'\bincome\b',
     [[W + r'\b(?:tổng )?sản lượng ?(\[\[b\]\][^\[]*\[\[/b\]\]) ?\(từ ([^)]+)\)', r'thu nhập từ \2 \1'],
      [W + r'\b(?:tổng )?sản lượng \((?:từ )?([^)]+)\)', r'thu nhập từ \1'],
      [W + r'\bthu nhập ?(\[\[b\]\][^\[]*\[\[/b\]\]) ?\((?:từ )?([^)]+)\)', r'thu nhập từ \2 \1'],
      [W + r'\bthu nhập \((?:từ )?([^)]+)\)', r'thu nhập từ \1']], scope='inline',
     why='产值 / income = thu nhập (vanilla); one pattern "thu nhập từ <nguồn>" (NQ had both "thu nhập (X)" and "thu nhập từ X")')
rule('commerce', '商业', r'commerce', [[W + r'\bthu nhập từ thương mại\b', 'thu nhập từ thương nghiệp']], scope='inline',
     why='Commerce = thương nghiệp (vanilla income rows)')
rule('food', '粮食产量', r'food production',
     [[W + r'\bsản lượng lương thực\b', 'sản xuất lương thực'], [W + r'\bsản xuất lương thực \(trồng trọt\)', 'sản xuất lương thực (nông nghiệp)']],
     scope='effect', why='Food production = sản xuất lương thực (vanilla 31 / sản lượng 16); farming = nông nghiệp', inline=True)
rule('all-factions', '所有派系|全部派系|所有势力', r'all factions',
     [[W + r'\bvới (?:toàn bộ thế lực khác|tất cả các thế lực|tất cả thế lực|toàn bộ thế lực)\b', 'với mọi thế lực']], scope='inline',
     why='"mọi thế lực", parallel with "mọi đạo quân"; Butian majority (38); NQ had 3 forms')
rule('han-factions', '汉帝国', r'han empire',
     [[W + r'\b(?:các )?thế lực (?:của )?Đế quốc Đại Hán\b', 'các thế lực nhà Hán']], scope='inline', why='the Han = nhà Hán (TERMS), vanilla form')
rule('x-factions', '派系的?外交关系', r'diplomatic relations with .*factions',
     [[W + r'\bvới thế lực (?=[A-ZĐ])', 'với các thế lực ']], scope='inline', why='vanilla "với các thế lực X"')
rule('faction-support', '派系支持', r'faction support', [[W + r'\bhỗ trợ thế lực\b', 'ủng hộ thế lực']], scope='inline')
rule('threat', '战略威胁', r'strategic threat',
     [[W + r'\buy hiếp chiến lược\b', 'mối đe dọa chiến lược'],
      [W + r'\bthái độ ngoại giao (?:với|của) (?:đa số|hầu hết|phần lớn) (?:các )?thế lực\b', 'thái độ ngoại giao của hầu hết thế lực']],
     scope='inline', why='vanilla UI "Mối đe dọa chiến lược"')
rule('start-rank', '新募|初始等级|部队等级', r'starting rank',
     [[W + r'\bcấp (?:bắt đầu|khởi đầu)\b', 'cấp bậc khởi đầu'], [W + r'\bcho tất cả tân binh\b', 'cho mọi tân binh']], scope='label', inline=True)
rule('ammo', '箭矢', r'ammunition|\bammo\b',
     [[W + r'\bsố tên mang theo\b', 'đạn dược'], [W + r'\bsố (?:lượng )?tên (?:cho|của) ', 'đạn dược cho ']], scope='label',
     why='stat label Ammunition = đạn dược (vanilla effect rows; TERMS allows it for the label)', inline=True)
rule('capture', '俘获敌方将领|俘获敌将', r'chance of capturing enemy',
     [[W + r'\b(?:xác suất|tỉ lệ|tỷ lệ) bắt (?:được )?(?:tướng lĩnh quân địch|tướng lĩnh địch|tướng địch) sau (?:trận chiến|trận đấu|trận)', 'tỉ lệ bắt tướng địch sau trận']],
     scope='inline', why='shorter than NQ "tỉ lệ bắt được tướng lĩnh quân địch sau trận chiến", same meaning')
rule('tribute', '纳贡', r'tributar', [[W + r'\btừ các nước triều cống\b', 'từ cống nạp']], scope='inline',
     why='Tribute = cống nạp (NQ 68 / triều cống 14)')
rule('admin-pos', '太守位', r'administrator positions', [[W + r'\b(?:số chức|vị trí) thái thú khả dụng\b', 'chức thái thú khả dụng']],
     why='NQ "chức thái thú" 33 / "vị trí thái thú" 1', inline=True)
rule('positions', '可用的 ?职位', r'^available positions', [[W + r'\bvị trí khả dụng\b', 'chức vụ khả dụng']])
rule('enables', '启用', None, [[r'\bKích hoạt:', 'Khả dụng:']], why='Enables: X = Khả dụng: X (vanilla)')
rule('recruitable', '^(?:[^·]*·)?可招募的', r'available for recruitment',
     [[r'^Có thể chiêu mộ (?!thêm\b)(.+)$', r'\1 khả dụng để chiêu mộ'],
      [r'^Số (?:lượng )?(.+?) có thể chiêu mộ', r'\1 khả dụng để chiêu mộ'],
      [r'^(?!Số )([^\n]+?) có thể chiêu mộ(?=:|$)', r'\1 khả dụng để chiêu mộ']], scope='label',
     why='vanilla pattern "X khả dụng để chiêu mộ" (63 rows); 190E had "Có thể chiêu mộ X" / "Số lượng X có thể chiêu mộ"')
rule('mil-infra', '军武设施', r'military infrastructure', [[W + r'\bcơ sở hạ tầng quân sự\b', 'hạ tầng quân sự']])
rule('estates', '家族基业', r'family estates', [[W + r'\bcơ nghiệp của gia tộc\b', 'cơ nghiệp gia tộc']])
rule('pass-store', '关隘积储', None, [[r'\bDự trữ ở ải:', 'Dự trữ cửa ải:']])

# --- exact labels (label part only; lower-case first letter unless it starts with a name; capitalised at row start)
L = {
    'zh:部队射程': 'tầm bắn', 'zh:步兵士气': 'sĩ khí cho bộ binh',
    'zh:骑兵冲锋加成': 'thưởng xung phong cho kỵ binh', 'en:charge bonus for cavalry': 'thưởng xung phong cho kỵ binh',
    'zh:战役地图移动范围': 'phạm vi di chuyển trên bản đồ chiến dịch', 'en:campaign movement range': 'phạm vi di chuyển trên bản đồ chiến dịch',
    'zh:新募部队等级': 'cấp bậc khởi đầu cho mọi tân binh', 'en:starting rank for all recruits': 'cấp bậc khởi đầu cho mọi tân binh',
    'zh:箭矢容量': 'đạn dược', 'zh:弓箭手箭矢数量': 'đạn dược cho cung thủ', 'en:ammunition for archers': 'đạn dược cho cung thủ',
    'zh:可招募的东州射声士和东州卫军': 'Xạ thủ và vệ binh Đông Châu khả dụng để chiêu mộ',
    'en:Dongzhoubing Marksmen and Defenders available for recruitment': 'Xạ thủ và vệ binh Đông Châu khả dụng để chiêu mộ',
    'zh:可用太守位': 'chức thái thú khả dụng',
    'zh:远程格挡概率': 'tỉ lệ đỡ đòn bắn xa', 'en:ranged block chance': 'tỉ lệ đỡ đòn bắn xa',
    'zh:近战攻速': 'tốc độ đánh cận chiến', 'en:melee attack rate': 'tốc độ đánh cận chiến',
    'en:food production': 'sản xuất lương thực',
    'zh:羽林军守备部曲': 'Cánh quân cấm vệ đồn trú', 'en:Imperial guard garrison retinue': 'Cánh quân cấm vệ đồn trú',
    'en:This resource automatically decays each turn': 'Loại tài nguyên này sẽ tự động giảm dần mỗi lượt',
    'en:Wealth alignment per turn': 'trận doanh Tài phú mỗi lượt',
    'zh:产值(所有来源)': 'thu nhập từ mọi nguồn', 'zh:来自纳贡的外交收入': 'thu nhập ngoại giao từ cống nạp',
    'zh:冲击骑兵和近战骑兵冲锋速度': 'tốc độ xung phong cho kỵ binh xung kích và kỵ binh cận chiến',
    'en:charge speed for shock and melee cavalry': 'tốc độ xung phong cho kỵ binh xung kích và kỵ binh cận chiến',
    'zh:弩兵部队远程杀伤': 'sát thương bắn xa cho quân nỏ', 'en:ranged damage for crossbows': 'sát thương bắn xa cho quân nỏ',
    'zh:远程部队攻击速率': 'tốc độ bắn cho quân bắn xa', 'en:attack rate for ranged units': 'tốc độ bắn cho quân bắn xa',
    'zh:与多数派系的外交态度(战略威胁)': 'thái độ ngoại giao của hầu hết thế lực (mối đe dọa chiến lược)',
    'zh:启用:游击部署': 'Khả dụng: Bố trận du kích', 'en:Enables: Guerrilla Deployment': 'Khả dụng: Bố trận du kích',
    'zh:启用:潜行': 'Khả dụng: Rình mồi', 'en:Enables: Stalk': 'Khả dụng: Rình mồi',
    'zh:部队补员': 'bổ sung quân', 'en:replenishment': 'bổ sung quân',
    'zh:征募费用': 'phí chiêu mộ', 'en:recruitment cost': 'phí chiêu mộ',
    'zh:所有部队的维持费用': 'phí duy trì mọi đạo quân', 'en:upkeep for all units': 'phí duy trì mọi đạo quân',
    'zh:所有部队冲锋加成': 'thưởng xung phong cho mọi đạo quân',
    'zh:骑兵部队征募费用': 'phí chiêu mộ kỵ binh', 'en:recruitment cost for cavalry units': 'phí chiêu mộ kỵ binh',
    'zh:骑兵部队维持费': 'phí duy trì kỵ binh', 'en:upkeep for cavalry units': 'phí duy trì kỵ binh',
    'zh:南蛮部队征募费用': 'phí chiêu mộ quân Nam Man',
    'zh:可用的 职位': 'chức vụ khả dụng',
    'zh:军武设施建造成本': 'chi phí xây dựng (hạ tầng quân sự)',
    'zh:家族基业产值': 'thu nhập từ cơ nghiệp gia tộc', 'en:income from family estates': 'thu nhập từ cơ nghiệp gia tộc',
    'zh:关隘积储:被围断粮时减员': 'Dự trữ cửa ải: hao quân khi bị vây và đứt lương',
    'zh:觅粮所得{{tr:military_supplies}}(位于非友方领土时)': '{{tr:military_supplies}} kiếm được (lãnh thổ không thân thiện)',
    'zh:派系支持': 'ủng hộ thế lực', 'zh:人口增长': 'tăng trưởng dân số', 'en:population growth': 'tăng trưởng dân số',
    'zh:与所有派系的外交关系': 'quan hệ ngoại giao với mọi thế lực', 'en:diplomatic relations with all factions': 'quan hệ ngoại giao với mọi thế lực',
    'zh:与汉帝国派系的外交关系': 'quan hệ ngoại giao với các thế lực nhà Hán',
    'zh:战后俘获敌方将领几率': 'tỉ lệ bắt tướng địch sau trận', 'en:chance of capturing enemy officers post-battle': 'tỉ lệ bắt tướng địch sau trận',
}
out = {'version': '20261219-effects', 'rules': R, 'labels': L}
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'effect_forms.json')
json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('rules', len(R), 'labels', len(L))
