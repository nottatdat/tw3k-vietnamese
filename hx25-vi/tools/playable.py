#!/usr/bin/env python3
"""Make the Vietnam-area factions of 华夏 V2.5 (绍宋 1127 / 元末 1360) playable.

usage: python3 -I tools/playable.py <out_dir>

Builds one small pack per campaign, meant to load above the story pack:
  - campaigns/3k_main_campaign_map/startpos_{historical,romance}.esf, patched the way the mod author's own
    playable outsider (大理 in 1127) looks: the faction gets a mission manager + shroud (cloned from a nearby
    playable donor), a ruler political party, and the donor's playable flags in every player-setup record.
  - DB rows: factions (category playable), frontend faction/leader/character rows, political party, loading screen.
  - Vietnamese loc for the frontend texts.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import db, esf, pack, startpos

WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
MAP = WS + '3852244125/v2.5_mod_huaxia_map.pack'
TBL = '!!!!!!!vn_playable'
ESFS = ('startpos_historical', 'startpos_romance')

CAMPAIGNS = {
    'yuan': dict(
        out='yuanmo1360_vn_playable.pack',
        packs=[WS + '3852248656/v2.5_yuanmo.pack', WS + '3852245165/v2.5_yuanmo_models.pack', MAP],
        donor='yuanmo_faction_hezhen', years=(1360, 1374), prefix='ym',
        group=dict(key='ym_faction_group_vn_nanfang', order=4, name='Phương Nam'),
        targets=[
            dict(faction='yuanmo_faction_annan', short='annan', template='ym_template_ym_fr_tran_du_tong',
                 gtype='3k_main_hero_earth', sort=50, diff='hard',
                 name='Trần Hạo', subtitle='Hoàng đế Đại Việt (Trần Dụ Tông)',
                 style='Giữ nước Đại Việt',
                 desc='Năm 1360, Trần Dụ Tông đã ở ngôi gần hai mươi năm. Thượng hoàng Minh Tông mất, các bậc lão thần '
                      'lần lượt qua đời, triều chính dần sa sút, giặc cướp nổi lên trong nước. Ở phương nam, Chế Bồng Nga '
                      'vừa lên ngôi vua Chiêm Thành và đang nhòm ngó Hóa Châu; ở phương bắc, nhà Nguyên rối ren vì loạn '
                      'Hồng Cân. Đây là thời cơ hay là hiểm họa cho Đại Việt?'),
            dict(faction='yuanmo_faction_champa', short='champa', template='ym_template_ym_fr_che_bong_nga',
                 gtype='3k_main_hero_fire', sort=51, diff='hard',
                 name='Chế Bồng Nga', subtitle='Vua Chiêm Thành',
                 style='Bắc phạt Đại Việt',
                 desc='Năm 1360, Chế Bồng Nga lên ngôi vua Chiêm Thành. Đại Việt ở phía bắc đang suy yếu dưới thời Trần '
                      'Dụ Tông, còn Chân Lạp ở phía tây nam vẫn luôn dòm ngó. Vị vua mới sẽ chấn hưng Chiêm Thành, nhiều '
                      'lần đem thủy quân tiến ra Bắc, có lúc đánh vào tận kinh thành Thăng Long.'),
        ]),
    'song': dict(
        out='shaosong1127_vn_playable.pack',
        packs=[WS + '3852255551/v2.5_shaosong.pack', WS + '3852251645/v2.5_shaosong_models.pack', MAP],
        donor='shaosong_faction_dali', years=(1127, 1141), prefix='ss',
        group=dict(key='ssfu_faction_group_zhubang'),           # Chư bang, with 大理
        targets=[
            dict(faction='shaosong_faction_jiaozhi', short='jiaozhi', template='ss_template_ss_fr_ly_duong_hoan',
                 gtype='3k_main_hero_earth', sort=104, diff='normal',
                 name='Lý Dương Hoán', subtitle='Hoàng đế Đại Việt (Lý Thần Tông)',
                 style='Giữ nước Đại Việt',
                 desc='Cuối năm 1127, Lý Nhân Tông băng hà sau hơn nửa thế kỷ trị vì; hoàng thái tử Lý Dương Hoán mới '
                      'mười hai tuổi lên nối ngôi, tức Lý Thần Tông. Việc triều chính trông cậy vào các đại thần. Ở '
                      'phương nam, Chân Lạp và Chiêm Thành đang dòm ngó biên cương; ở phương bắc, nhà Tống vừa mất Biện '
                      'Kinh vào tay nước Kim. Đại Việt sẽ giữ mình, hay mưu đồ việc lớn?'),
            dict(faction='shaosong_faction_fr_champa', short='champa', template='ss_template_ss_fr_harivarman_v',
                 gtype='3k_main_hero_earth', sort=105, diff='hard',
                 name='Ha Lê Bạt Ma ngũ thế', subtitle='Vua Chiêm Thành',
                 style='Giữa hai nước lớn',
                 desc='Ha Lê Bạt Ma ngũ thế trị vì Chiêm Thành từ năm 1114, đưa đất nước ra khỏi những năm loạn lạc và giữ hòa '
                      'hiếu với Đại Việt. Nhưng ở phía tây, Chân Lạp dưới thời Suryavarman II đang cường thịnh và muốn ép '
                      'Chiêm Thành cùng đánh Đại Việt. Đứng giữa hai nước lớn, Chiêm Thành phải chọn đường đi cho mình.'),
        ]),
}
DIFF = {'normal': 'Thường', 'hard': 'Khó', 'very_hard': 'Rất khó'}


# ------------------------------------------------------------------------------------------------ ESF
def bool_raw(d, v, val):
    t = d[v[2]]
    if t in (0x12, 0x13): return bytes([0x12 if val else 0x13])
    assert t == 0x01, hex(t)
    return bytes([0x01, 1 if val else 0])

def copy_bools(tch, dch, d, what, only=None):
    """make the bool values of a target record equal the donor's (records have the same layout);
    returns the value slots that changed"""
    tv = [i for i, c in enumerate(tch) if not isinstance(c, dict)]
    dv = [i for i, c in enumerate(dch) if not isinstance(c, dict)]
    assert len(tv) == len(dv), (what, len(tv), len(dv))
    ch = []
    for k, (i, j) in enumerate(zip(tv, dv)):
        a, b = tch[i], dch[j]
        if only is not None and k not in only: continue
        if a[0] == 'bool' and b[0] == 'bool' and a[1] != b[1]:
            tch[i] = ('bool', b[1], a[2], bool_raw(d, a, b[1])); ch.append(k)
    return ch

def kids(n, name):
    return [c for c in n.get('children', []) if isinstance(c, dict) and c['name'] == name]

def players_arrays(root):
    for p, n in esf.walk(root):
        if n['name'] == 'PLAYERS_ARRAY': yield n

def patch_setups(root, d, donor, tgt, log):
    for pa in players_arrays(root):
        recs = {esf.values(it[0])[0][1]: it[0] for it in pa['items']}
        log.append('PLAYERS_ARRAY bools %s' % copy_bools(recs[tgt]['children'], recs[donor]['children'], d, 'PA'))

def patch_world(W, wd, donor, tgt, party, log):
    fa = next(n for p, n in esf.walk(W.root) if n['name'] == 'FACTION_ARRAY')
    fac = {}
    for it in fa['items']:
        for c in it:
            if isinstance(c, dict) and c['name'] == 'FACTION':
                fac[next(v[1] for v in esf.values(c) if v[0] == 'asc')] = c
    D, T = fac[donor], fac[tgt]
    dn = [c['name'] if isinstance(c, dict) else c[0] for c in D['children']]
    tn = [c['name'] if isinstance(c, dict) else c[0] for c in T['children']]
    assert 'CAMPAIGN_SHROUD' in dn and 'CAMPAIGN_MISSION_MANAGER' in dn
    assert 'CAMPAIGN_SHROUD' not in tn and 'CAMPAIGN_MISSION_MANAGER' not in tn, 'already playable?'
    raw = lambda n: {'raw': wd[n['start']:n['end']], 'name': n['name']}
    # mission manager right after GOVERNMENT, shroud three slots after ARMY_ARRAY (arr08, bool, shroud) as in the donor
    assert dn[dn.index('GOVERNMENT') + 1] == 'CAMPAIGN_MISSION_MANAGER'
    assert dn.index('CAMPAIGN_SHROUD') - dn.index('ARMY_ARRAY') == 3
    T['children'].insert(tn.index('GOVERNMENT') + 1, raw(kids(D, 'CAMPAIGN_MISSION_MANAGER')[0]))
    tn = [c['name'] if isinstance(c, dict) else c[0] for c in T['children']]
    T['children'].insert(tn.index('ARMY_ARRAY') + 3, raw(kids(D, 'CAMPAIGN_SHROUD')[0]))
    # faction-level bools (the 'has shroud / human-capable' flag): compare value slots against the donor
    vals = [c for c in T['children'] if not isinstance(c, dict)]
    assert vals[6][0] == 'bool' and vals[5][0] == 'arr08', vals[4:7]
    log.append('FACTION bools %s' % copy_bools(T['children'], D['children'], wd, 'FACTION', only={6}))
    # player setup record kept inside the faction
    log.append('FACTION/CAMPAIGN_PLAYER_SETUP bools %s' % copy_bools(
        kids(T, 'CAMPAIGN_PLAYER_SETUP')[0]['children'], kids(D, 'CAMPAIGN_PLAYER_SETUP')[0]['children'], wd, 'FPS'))
    # ruler political party: clone the donor's record with the key swapped
    dpp = kids(kids(D, 'CAMPAIGN_POLITICS')[0], 'POLITICAL_PARTIES')[0]
    tpp = kids(kids(T, 'CAMPAIGN_POLITICS')[0], 'POLITICAL_PARTIES')[0]
    assert len(dpp['items']) == 1 and not tpp['items']
    item = dpp['items'][0]                     # [asc key, CAMPAIGN_POLITICAL_PARTY(key, ...)]
    kv = item[0]; assert kv[0] == 'asc' and wd[kv[2]] == 0x0f
    old = wd[kv[2]:kv[2] + 5]
    raw = wd[kv[2]:dpp['iends'][0]]
    assert raw.count(old) == 2, raw.hex()
    assert party not in W.asc.values()
    idx = max(W.asc) + 1; W.asc[idx] = party
    raw = raw.replace(old, b'\x0f' + struct.pack('<I', idx))
    tpp['items'].append([{'raw': raw, 'name': 'POLITICAL_PARTY_ITEM'}]); tpp['iends'].append(0); tpp['iszlen'].append(1)
    # CAMPAIGN_ENV/CAMPAIGN_SETUP players array
    patch_setups(W.root, wd, donor, tgt, log)

def patch_esf(data, donor, targets, log):
    S = startpos.Startpos(data)
    for t in targets:
        patch_world(S.W, S.wd, donor, t['faction'], t['party'], log)
        patch_setups(S.E.root, S.d, donor, t['faction'], log)
        pre = next(c for c in S.E.root['children'] if isinstance(c, dict) and c['name'] == 'CAMPAIGN_PREOPEN_MAP_INFO')
        fi = kids(pre, 'FACTION_INFOS')[0]
        its = {it[0][1]: it for it in fi['items']}
        log.append('FACTION_INFOS bools %s' % copy_bools(its[t['faction']], its[donor], S.d, 'FACTION_INFOS', only={2}))
    return S.dump()

def faction_xy(data):
    E = esf.Esf(data)
    pre = next(c for c in E.root['children'] if isinstance(c, dict) and c['name'] == 'CAMPAIGN_PREOPEN_MAP_INFO')
    out = {}
    for it in kids(pre, 'FACTION_INFOS')[0]['items']:
        a = [c for c in it if not isinstance(c, dict) and c[0] == 'arr0c'][0][1]
        if len(a) == 8: out[it[0][1]] = struct.unpack('<2f', a)
    return out


# ------------------------------------------------------------------------------------------------ DB
def load_tables(packs, names):
    """table -> list of (pack index, file name, header, version, fields, rows) in load-priority order"""
    T = {}
    for pi, P in enumerate(packs):
        _, ents = pack.read_pack(P)
        for e in sorted(ents, key=lambda e: e[0]):
            parts = e[0].split('\\')
            if parts[0] == 'db' and parts[1] in names:
                h, v, f, rows = db.read(parts[1], pack.get(P, e))
                T.setdefault(parts[1], []).append((pi, parts[2], h, v, f, rows))
    return T

def first_row(T, table, col, key):
    for _, _, h, v, f, rows in T[table]:
        for r in rows:
            if r[col] == key: return r
    raise KeyError((table, key))

def all_rows(T, table, col, key):
    return [r for _, _, h, v, f, rows in T[table] for r in rows if r[col] == key]

TABLES = ['factions_tables', 'frontend_factions_tables', 'frontend_faction_leader_playstyles_tables',
          'frontend_faction_to_frontend_faction_leaders_tables', 'frontend_faction_leaders_tables',
          'frontend_characters_tables', 'political_parties_tables', 'political_parties_frontend_leaders_junctions_tables',
          'faction_political_parties_junctions_tables', 'dynamic_loading_screen_starting_faction_events_tables',
          'character_generation_templates_tables', 'faction_groups_tables', 'faction_to_faction_groups_junctions_tables',
          'campaign_character_art_sets_tables', 'campaign_character_arts_tables',
          'character_generation_template_game_mode_details_tables']


def build(cid, out_dir):
    C = CAMPAIGNS[cid]; log = []
    story = C['packs'][0]
    for t in C['targets']:
        t['party'] = '%s_political_party_%s_ruler' % (C['prefix'], t['short'])
        t['fchar'] = '%s_frontend_character_vn_%s' % (C['prefix'], t['short'])
    T = load_tables(C['packs'], set(TABLES))
    donor = C['donor']
    dleader = next(r[2] for r in all_rows(T, 'frontend_faction_to_frontend_faction_leaders_tables', 1, donor) if r[3])
    dlrow = first_row(T, 'frontend_faction_leaders_tables', 0, dleader)
    # frontend map position: fit (startpos faction xy) -> (frontend leader override x, y) over the playable factions
    _, ents = pack.read_pack(story)
    esfs = {e[0].split('\\')[-1][:-4]: pack.get(story, e) for e in ents if e[0].endswith('.esf')}
    xy = faction_xy(esfs['startpos_historical'])
    f2l = {r[1]: r[2] for _, _, _, _, _, rows in T['frontend_faction_to_frontend_faction_leaders_tables'] for r in rows if r[3]}
    pts = []
    for f, l in f2l.items():
        try: lr = first_row(T, 'frontend_faction_leaders_tables', 0, l)
        except KeyError: continue
        if f in xy: pts.append((xy[f], (lr[5], lr[6])))
    A = np.array([[a, b, 1] for (a, b), _ in pts])
    cx = np.linalg.lstsq(A, np.array([p[1][0] for p in pts]), rcond=None)[0]
    cy = np.linalg.lstsq(A, np.array([p[1][1] for p in pts]), rcond=None)[0]

    rows = {k: [] for k in TABLES}
    art_id = [2099960000]
    loc = []
    # faction-select list group: without one the faction gets no list entry and its map marker can't be clicked
    G = C['group']
    if 'name' in G:
        assert not any(r[0] == G['key'] for _, _, _, _, _, rs in T['faction_groups_tables'] for r in rs)
        gr = list(T['faction_groups_tables'][0][5][0]); gr[0] = G['key']; gr[1] = G['order']
        rows['faction_groups_tables'].append(gr)
        loc.append(('faction_groups_name_localised_' + G['key'], G['name']))
    else:
        assert any(r[0] == G['key'] for _, _, _, _, _, rs in T['faction_groups_tables'] for r in rs)
    for t in C['targets']:
        f = t['faction']
        first_row(T, 'character_generation_templates_tables', 0, t['template'])     # must exist
        assert not all_rows(T, 'frontend_factions_tables', 0, f), f + ' already in frontend'
        fr = list(first_row(T, 'factions_tables', 0, f)); assert fr[3] == 'unplayable'; fr[3] = 'playable'
        rows['factions_tables'].append(fr)
        rows['frontend_factions_tables'].append([f, C['years'][0], C['years'][1], t['sort'], f])
        rows['frontend_faction_leader_playstyles_tables'].append([f])
        rows['frontend_faction_to_frontend_faction_leaders_tables'].append(['3k_main_campaign_map', f, t['party'], True])
        v = np.array([*xy[f], 1]); x, y = round(float(v @ cx)), round(float(v @ cy))
        lr = list(dlrow); lr[0] = t['party']; lr[5] = float(x); lr[6] = float(y); lr[8] = t['sort']
        lr[11] = t['fchar']; lr[14] = False
        rows['frontend_faction_leaders_tables'].append(lr)
        # frontend leader: own template + art set whose adult portrait folder is the character's dedicated
        # ui/characters/<card>/ folder (the faction-select leader portrait doesn't resolve the shared *_heroes/ folder;
        # every faction leader the mod ships does it this way)
        wt = list(first_row(T, 'character_generation_templates_tables', 0, t['template']))
        ftk = '%s_template_vn_%s_frontend' % (C['prefix'], t['short']); fas = '%s_art_set_vn_%s_frontend' % (C['prefix'], t['short'])
        ast = list(first_row(T, 'campaign_character_art_sets_tables', 1, wt[7])); ast[1] = fas
        rows['campaign_character_art_sets_tables'].append(ast)
        for ar in all_rows(T, 'campaign_character_arts_tables', 0, wt[7]):
            ar = list(ar); ar[0] = fas; art_id[0] += 1; ar[12] = art_id[0]
            if ar[3].endswith('_heroes/'): ar[3] = ar[6] + '/'
            ar[15] = 'EMPTY'      # fallback_composite_display: an armour key here leaves the list portrait blank
            rows['campaign_character_arts_tables'].append(ar)
        assert any(r[0] == fas and r[2] >= 16 and not r[3].endswith('_heroes/') for r in rows['campaign_character_arts_tables'])
        wt[0] = ftk; wt[7] = fas
        rows['character_generation_templates_tables'].append(wt)
        for gr in all_rows(T, 'character_generation_template_game_mode_details_tables', 0, t['template']):
            rows['character_generation_template_game_mode_details_tables'].append([ftk] + list(gr[1:]))
        rows['frontend_characters_tables'].append([ftk, t['fchar'], 'faction_leader', t['gtype'], None])
        pr = list(first_row(T, 'political_parties_tables', 0, dleader)); pr[0] = t['party']
        rows['political_parties_tables'].append(pr)
        rows['political_parties_frontend_leaders_junctions_tables'].append([t['party'], t['party']])
        rows['faction_political_parties_junctions_tables'].append([f, t['party']])
        for r in all_rows(T, 'dynamic_loading_screen_starting_faction_events_tables', 0, donor):
            rows['dynamic_loading_screen_starting_faction_events_tables'].append([f] + list(r[1:]))
        p = t['party']
        loc += [('frontend_faction_leaders_localised_name_' + p, t['name']),
                ('frontend_faction_leaders_localised_subtitle_' + p, t['subtitle']),
                ('frontend_faction_leaders_localised_difficulty_' + p,
                 'Độ khó ban đầu: [[col:fe_difficulty_%s]]%s[[/col]]' % (t['diff'], DIFF[t['diff']])),
                ('frontend_faction_leaders_localised_description_' + p, t['desc']),
                ('political_parties_name_localised_' + p, t['name']),
                ('frontend_faction_leader_playstyles_localised_title_' + f, 'Phong cách trọng tâm: ' + t['style'])]
        assert not all_rows(T, 'faction_to_faction_groups_junctions_tables', 1, f), f + ' already grouped'
        rows['faction_to_faction_groups_junctions_tables'].append([G['key'], f, '3k_main_campaign_map'])
        log.append('%s: frontend map (%d, %d), party %s, group %s' % (f, x, y, p, G['key']))

    files = []
    for k, rs in rows.items():
        if not rs: continue
        # schema/header from the story pack's own file of that table
        _, _, h, v, flds, _ = next(x for x in T[k] if x[0] == 0)
        files.append(('db\\%s\\%s' % (k, TBL), db.write(h, v, flds, rs)))
    files.append(('text\\db\\%s.loc' % TBL, pack.write_loc([(k, v, 1) for k, v in loc])))
    for n in ESFS:
        files.append(('campaigns\\3k_main_campaign_map\\%s.esf' % n, patch_esf(esfs[n], donor, C['targets'], log)))
    path = os.path.join(out_dir, C['out'])
    pack.write_pack(path, files)
    return path, log


if __name__ == '__main__':
    out = sys.argv[1]
    for cid in (sys.argv[2:] or CAMPAIGNS):
        p, log = build(cid, out)
        print(p); [print('   ', l) for l in log]
