# Standalone Vietnamese font fix for vanilla 3K + NQ Viet hoa:
# the 86 CA English .cuf fonts with Vietnamese letters baked in (same files as in our translation packs).
# Must sit ABOVE NhoQuyen_VietHoa in the launcher (higher wins for non-loc files).
import sys, hashlib
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pack
SRC = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/3833295543/ming1644_vi.pack'
CHECK = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/rtz307bc_vi.pack'
out = sys.argv[1]
_, ents = pack.read_pack(SRC)
files = [(e[0], pack.get(SRC, e)) for e in ents if e[0].lower().startswith('font\\')]
_, ck = pack.read_pack(CHECK)
ref = {e[0].lower(): hashlib.sha256(pack.get(CHECK, e)).digest() for e in ck if e[0].lower().startswith('font\\')}
same = sum(ref.get(n.lower()) == hashlib.sha256(d).digest() for n, d in files)
print(len(files), 'fonts;', same, 'identical to the 307 pack fonts')
pack.write_pack(out, files)

# Vanilla text the NQ translation never covered (battle advisor lines, Puzzle-mod texts NQ ships in English...),
# translated in ../vi-review/gap (van.out.json), plus 4 NQ rows left in Chinese/Korean (no CJK glyphs in our fonts).
# The file name sorts before NQ's text\000_* (so it wins) and after every translation pack's own
# text\!!!!...vi_<name> hedge (so mod-specific wording still wins).
import json, re
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vi-review', 'gap')
src = json.load(open(os.path.join(G, 'van.json'))); vi = json.load(open(os.path.join(G, 'van.out.json')))
rows = [(e['id'], vi[e['id']], False) for e in src if vi.get(e['id']) and vi[e['id']] != e['en']]
nq = json.load(open(os.path.join(G, '..', 'nq_rows.json')))
xu = nq.get('unit_description_historical_texts_text_ep_unit_xu_raiders', '')
xu = re.sub(r'\s*[㐀-鿿][^\n]*$', '', xu).rstrip()
rows += [
    ('uied_component_texts_localised_string_button_txt_active_Text_1cfc2d3f', 'Sao chép', False),
    ('ceo_nodes_description_3k_puzzle_ceo_node_career_historical_cao_hong_01',
     'Thiên hạ không có Tào Hồng này thì được, nhưng không thể thiếu bậc anh hùng như ngài.', False),
    ('ceo_nodes_description_3k_puzzle_ceo_node_career_historical_jueqi_01',
     'Làng mạc bị Quyết Cơ cướp phá trông như vừa có đàn châu chấu đói đi qua. Người ta ví bọn chúng như nạn châu chấu.', False),
]
if xu: rows.append(('unit_description_historical_texts_text_ep_unit_xu_raiders', xu, False))
# NQ review (../vi-review/nq): plain-style rewrite + fixes of NQ's own rows, as override rows in a sibling file.
# 'vi_zz_nq_review' sorts after 'vi_zz_nq_gaps' (gap rows win on the few shared keys) and before NQ's text\\000_*.
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vi-review', 'nq', 'nq_final.json')
gk = {r[0] for r in rows}
rev = [(k, v, False) for k, v in sorted(json.load(open(R)).items()) if k not in gk] if os.path.exists(R) else []
# effect wording layer (../vi-review/effects, efx.py + effect_forms.json): one Vietnamese form per effect label,
# applied to the shipped text of every vanilla row (gap row > review row > NQ's own row); rows it changes become review rows.
# all_rows=True also applies the vanilla-wide term rules (Replenishment = bổ sung quân).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vi-review', 'effects')); import efx
BASE = json.load(open(os.path.join(G, '..', 'nq', 'base.json')))
cur_gap = {r[0]: i for i, r in enumerate(rows)}; cur_rev = {r[0]: i for i, r in enumerate(rev)}
n_efx = 0
for k, (en, zh, nqv) in BASE.items():
    if not en: continue
    if k in cur_gap: cur = rows[cur_gap[k]][1]
    elif k in cur_rev: cur = rev[cur_rev[k]][1]
    else: cur = nqv
    new = efx.fix(k, cur, en=en, all_rows=True)
    if new == cur: continue
    n_efx += 1
    if k in cur_gap: rows[cur_gap[k]] = (k, new, False)
    elif k in cur_rev: rev[cur_rev[k]] = (k, new, False)
    else: rev.append((k, new, False))
rev.sort()
print('effect wording layer: rows changed', n_efx)
extra = [('text\\' + '!' * 20 + 'vi_zz_nq_review.loc', pack.write_loc(rev))] if rev else []
pack.write_pack(out, files + [('text\\' + '!' * 20 + 'vi_zz_nq_gaps.loc', pack.write_loc(rows))] + extra)
print('nq gap rows', len(rows), '| nq review rows', len(rev))
