"""Unit-led retinue ("captain" / temporary commander) cards for Song-Yuan-Ming.

The commander slot (ui/campaign ui/unit_card_hero) draws UnitRecordContext.IconPath into an 82x272 frame
made for tall character art (bottom 202 rows = the visible card, top 70 rows peek above the frame).
The mod's units only have normal 55x98 / 88x157 cards, so they got stretched and overflowed the frame.
This writes general-card-shaped art (transparent top, unit art cover-cropped into the card window)
from each unit's large card art, under ui/units/sym_captain/<skin>/[large/], plus a copy of the vanilla
layout whose unit branch points mod units (ui/units/yuanmo*) there. Vanilla units are untouched.
usage: python3 -I tools/captain_cards.py   (writes extra/, which build.py packs)
"""
import os, sys, subprocess, tempfile, concurrent.futures as cf
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pack
WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
ASSETS = WS + '3848719447/yuanmo_sym_assets.pack'
EXTRA = os.path.join(os.path.dirname(__file__), '..', 'extra')
# (width, height, visible card rows at the bottom) small / large, as the vanilla 82x272 / 131x435 hero art
SIZES = {'': (82, 272, 202), 'large\\': (131, 435, 323)}

def card(src, dst, w, h, vis):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['magick', src, '-resize', 'x%d' % vis, '-gravity', 'center', '-crop', '%dx%d+0+0' % (w, vis), '+repage',
                    '-background', 'none', '-gravity', 'south', '-extent', '%dx%d' % (w, h), 'PNG32:' + dst], check=True)

def main():
    ents = pack.read_pack(ASSETS)[1]
    byname = {e[0].lower(): e for e in ents}
    tmp = tempfile.mkdtemp(prefix='symcap_')
    jobs = []
    for e in ents:
        n = e[0].lower()
        if not (n.startswith('ui\\units\\yuanmo') and n.endswith('.png')) or '_bobblehead' in n or '\\large\\' in n:
            continue
        skin, fname = n.split('\\')[2], n.split('\\')[-1]
        src = byname.get('ui\\units\\%s\\large\\%s' % (skin, fname))   # full-figure card art (88x157)
        if not src: print('no source for', n); continue
        sp = os.path.join(tmp, skin + '__' + fname); open(sp, 'wb').write(pack.get(ASSETS, src))
        for sub, (w, h, vis) in SIZES.items():
            jobs.append((sp, os.path.join(EXTRA, 'ui', 'units', 'sym_captain', skin, sub.rstrip('\\'), fname), w, h, vis))
    with cf.ThreadPoolExecutor(16) as ex:
        list(ex.map(lambda j: card(*j), jobs))
    # layout: vanilla unit_card_hero with the unit branch redirected for mod units only
    van = next(e for e in pack.read_pack(D + 'data.pack')[1] if e[0].lower() == 'ui\\campaign ui\\unit_card_hero.twui.xml')
    x = pack.get(D + 'data.pack', van).decode('utf8')
    old = '( CcoUnitDetails &amp;&amp; IsCharacter == false ) =&gt; UnitRecordContext.IconPath'
    new = ('( CcoUnitDetails &amp;&amp; IsCharacter == false ) =&gt; StringReplace(UnitRecordContext.IconPath, '
           '&quot;ui/units/yuanmo&quot;, &quot;ui/units/sym_captain/yuanmo&quot;)')
    assert x.count(old) == 1
    out = os.path.join(EXTRA, 'ui', 'campaign ui', 'unit_card_hero.twui.xml')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf8').write(x.replace(old, new))
    print(len(jobs), 'images +', out)

main()
