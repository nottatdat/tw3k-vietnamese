"""Mechanical pre-pass + work units + chunks for the NQ review.
- pre-pass on every NQ row (writes pre.json {key: vi after pre-pass}, only rows that changed):
  fullwidth punctuation -> ASCII; canon name spellings (canon_meta.json) in running text; surname rules;
  names_name_* rows -> canon form of their zh.
- units.json: [{id, keys, en, vi (after pre-pass), names, tier}] one per distinct (en, vi) pair, rows to review only.
- chunks/cNNN.json: lists of {id, ctx, en, vi, names?} ordered by visibility tier, ~TARGET English chars each.
usage: python3 -I tools/prep.py [--pre-only]"""
import json, re, os, collections, unicodedata
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(f'{N}/base.json'))
meta = json.load(open(f'{N}/canon_meta.json'))
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_canon_lib import spans, rd
nfc = lambda s: unicodedata.normalize('NFC', s)
TARGET, MAXN, PER = 32000, 800, 30   # cost = English chars + PER per entry

FW = {'！': '!', '？': '?', '：': ':', '，': ', ', '；': '; ', '（': '(', '）': ')', '　': ' ', '．': '.', '～': '~', '、': ', ', '。': '. '}
def fullwidth(v):
    if not re.search('[！？：，；（）　．～、。]', v): return v
    w = v
    for a, c in FW.items():
        c = c.strip() or c
        w = re.sub(re.escape(a) + r'(?=[^\W\d_])' if c in '!?:,;.' else re.escape(a), c + ' ' if c in '!?:,;.' else c, w)
        w = w.replace(a, c)
    return re.sub(r'(?<=\S)  +', ' ', w)

SUR = [('长孙', r'Tr[ưườ]+ng Tôn', 'Trưởng Tôn'), ('吕', r'L[ữ]', 'Lã'), ('段', r'Đo[ạ]n', 'Đoàn'),
       ('任', r'Nhi[ệ]m', 'Nhậm'), ('曾', r'T[ằ]ng', 'Tăng')]
KEEP_LA = ('吕不韦', '吕望', '吕尚')
UPC = 'A-ZĐÂĂÊÔƠƯÁÀẢÃẠÉÈẺẼẸÍÌỈĨỊÓÒỎÕỌÚÙỦŨỤÝỲỶỸỴ'
def surname(zh, en, vi):
    for s, pat, to in SUR:
        hit = (zh and s in zh and not any(k in zh for k in KEEP_LA)) or (s == '吕' and en and 'Lü' in en)
        if not hit: continue
        vi = re.sub(r'(?<!\w)(?:' + pat + r')(?= [' + UPC + r'])', to, vi)
        vi = re.sub(r'(?<!\w)(?:' + pat.upper() + r')(?= [' + UPC + r'])', to.upper(), vi)
        vi = re.sub(r'(?<=họ )(?:' + pat + r')(?!\w)', to, vi)
        vi = re.sub(r'(?<!\w)(?:' + pat + r')(?= thị\b)', to, vi)
    return vi

# canon name fixes in running text: person/place names whose NQ spellings differ from canon
fix = {z: m for z, m in meta.items() if m['cat'] in ('person', 'place') and len(z) >= 2 and
       (set(m['forms']) | set(m['text'])) - {m['vi']}}
byfirst = collections.defaultdict(list)
for z in sorted(fix, key=len, reverse=True): byfirst[z[0]].append(z)
def names_in(zh):
    out = set()
    if not zh: return out
    for i, ch in enumerate(zh):
        for z in byfirst_all.get(ch, ()):
            if zh.startswith(z, i): out.add(z)
    return out
byfirst_all = collections.defaultdict(list)
for z in sorted((z for z, m in meta.items() if m['cat'] in ('person', 'place') and len(z) >= 2), key=len, reverse=True): byfirst_all[z[0]].append(z)
def canon_names(zh, vi):
    if not zh: return vi
    found = [z for z in names_in(zh) if z in fix]
    for z in sorted(found, key=len, reverse=True):
        to = meta[z]['vi']; var = (set(meta[z]['forms']) | set(meta[z]['text'])) - {to}
        for a, e in reversed(spans(z, vi)):
            f = vi[a:e]
            if f in var or (f.isupper() and f != to.upper() and f.lower() in {x.lower() for x in var}):
                if to.lower() in f.lower() or f.lower() in to.lower(): continue   # Trường Thành inside Vạn Lý Trường Thành
                vi = vi[:a] + (to.upper() if f.isupper() and len(f) > 1 else to) + vi[e:]
    return vi

pre, cur = {}, {}
for k, (en, zh, vi) in b.items():
    v = vi
    if k.startswith('names_name_'):
        if zh and zh in meta and meta[zh]['cat'] == 'person' and meta[zh]['vi'] != v and re.match(r'^[㐀-鿿]+$', zh):
            v = meta[zh]['vi']
    else:
        v = fullwidth(v)
        v = canon_names(zh, v)
        v = surname(zh, en, v)
    cur[k] = v
    if v != vi: pre[k] = v
json.dump(pre, open(f'{N}/pre.json', 'w'), ensure_ascii=False, indent=0)
print('pre-pass changed rows', len(pre), 'names_name', sum(1 for k in pre if k.startswith('names_name_')))
if '--pre-only' in sys.argv: sys.exit(0)   # canon fixes: refresh pre.json only (units/chunks are frozen)

# ---- units -------------------------------------------------------------------------------------------------
TIERS = [
 (6, ('hero_battle_conversation_strings', 'aide_de_camp_strings')),
 (5, ('unit_description_historical_texts', 'frontend_faction_leader', 'advice_levels_onscreen_text', 'loading_screen_speech_strings',
      'vo_fmv_texts', 'scripted_subtitles', 'loading_screen_quotes', 'advice_info_texts', 'battles_loading_screen_text')),
 (4, ('diplomacy_strings_string', 'ui_diplomacy', 'ui_dynamic_loading_screen', 'factions_attack_desc', 'factions_defend_desc',
      'campaign_mission_objective', 'mission_text_text', 'character_relationship_memories', 'battles_description')),
 (2, ('land_units_onscreen_name', 'unit_abilities_onscreen_name', 'special_ability_phases_onscreen', 'character_skills_localised_name',
      'ceo_nodes_title', 'ceo_equipped_set_bonuses_title', 'technologies_onscreen_name', 'building_culture_variants_name',
      'building_chains', 'building_sets_onscreen_name', 'building_superchains', 'factions_screen', 'campaign_group_faction',
      'missions_localised_title', 'incidents_localised_title', 'dilemmas_localised_title', 'effect_bundles_localised_title',
      'regions_', 'provinces_', 'start_pos_', 'battles_localised_name', 'campaign_areas_of_interest_title', 'political_parties',
      'campaign_diplomacy_alliance_names', 'dynasty_upgrades', 'technology_node_sets', 'map_pins_localised_title',
      'character_relationship_opinion_topics', 'cdir_events_dilemma_choice_details_localised_choice_label',
      'unit_ability_types_onscreen', 'campaign_battle_presets', 'custom_battle_loadouts_name', 'ministerial_positions_strings_on_screen')),
 (1, ('uied_component_texts', 'ui_', 'campaign_localised_strings', 'random_localisation_strings', 'unit_stat_localisations',
      'shortcut_localisation', 'pooled_resource', 'effects_description', 'effects_generalised', 'loyalty_factors',
      'special_ability_invalid_usage', 'event_feed', 'campaign_payload_ui', 'campaign_effect_scopes', 'campaign_diplomacy',
      'end_turn_notifications', 'campaign_statistics', 'campaign_map_', 'agent_', 'unit_attributes', 'time_of_day',
      'past_experience', 'faction_resource_ids', 'new_content_alerts', 'campaign_unit_stat_bonuses', 'unit_ability_types',
      'achievements', 'battle_result_types', 'campaign_politics', 'campaign_ground_types', 'scripted_objectives',
      'projectile_shot_type', 'campaign_post_battle', 'campaign_group_captive', 'ceo_triggers', 'event_feed', 'deployables',
      'unit_description_strengths', 'campaign_effect_groups', 'battle_duel', 'ceo_categories', 'character_attribute')),
]
def tier(k):
    for t, ps in TIERS:
        if k.startswith(ps): return t
    return 3
SKIP_EN = re.compile(r'\[PH\]|\[DEV\]|PLACEHOLDER|\[HIDDEN\]|^HIDDEN$|^#\(|^TEMP\b|^\s*TODO|^DO NOT|^\*\*\*|^test\b', re.I)
TOK = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|%[-+]?[a-zA-Z0-9]|\\n|\n')
def wordy(en): return re.search(r'[A-Za-z]{2,}', TOK.sub('', en))
groups = collections.OrderedDict()
for k in sorted(b, key=lambda k: (tier(k), k)):
    en, zh, vi = b[k]
    if not en or not en.strip() or k.startswith('names_') or SKIP_EN.search(en) or not wordy(en): continue
    v = cur[k]
    if vi == en: continue           # NQ kept the English on purpose (dev/test rows, settings, key names)
    groups.setdefault((en, v), []).append(k)
cn = json.load(open(f'{N}/canon_names.json'))
units = []
import hashlib
for (en, v), keys in groups.items():
    zh = next((b[k][1] for k in keys if b[k][1]), '')
    nm = sorted(names_in(zh), key=lambda z: zh.find(z))
    hint = []
    for z in nm:
        hv_ = meta[z]['vi']; sy = hv_.split()
        proper = len(sy) == len(z) and all(x[:1].isupper() for x in sy) and not re.search(r'^(Ruộng|Thôn|Làng|Chợ|Đồn)', hv_)
        if proper and not any(z in o and z != o for o in nm) and hv_ not in hint: hint.append(hv_)
    u = {'id': 'u' + hashlib.sha1(keys[0].encode()).hexdigest()[:9], 'keys': keys, 'en': en, 'vi': v, 'tier': tier(keys[0])}
    if hint: u['names'] = ', '.join(hint[:10])
    units.append(u)
json.dump(units, open(f'{N}/units.json', 'w'), ensure_ascii=False, indent=0)
print('units', len(units), 'rows', sum(len(u['keys']) for u in units), 'en chars', sum(len(u['en']) for u in units),
      'by tier', dict(collections.Counter(u['tier'] for u in units)))

# ---- chunks ------------------------------------------------------------------------------------------------
os.makedirs(f'{N}/chunks', exist_ok=True)
chunks, cur_c, size, ct = [], [], 0, None
for u in units:
    if cur_c and (size + len(u['en']) + PER > TARGET or len(cur_c) >= MAXN or (u['tier'] != ct and size > TARGET / 3)):
        chunks.append(cur_c); cur_c, size = [], 0
    e = {'id': u['id'], 'ctx': u['keys'][0], 'en': u['en'], 'vi': u['vi']}
    if 'names' in u: e['names'] = u['names']
    cur_c.append(e); size += len(u['en']) + PER; ct = u['tier']
if cur_c: chunks.append(cur_c)
for i, c in enumerate(chunks):
    json.dump(c, open(f'{N}/chunks/c%03d.json' % i, 'w'), ensure_ascii=False, indent=0)
print('chunks', len(chunks), 'sizes', [sum(len(e['en']) for e in c) for c in chunks][:10], '...')
