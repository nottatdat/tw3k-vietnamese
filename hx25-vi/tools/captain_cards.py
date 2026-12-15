"""Unit-led retinue ("captain" / temporary commander) cards for the 华夏 V2.5 campaigns (same fix as sym-vi).

The commander slot (ui/campaign ui/unit_card_hero) draws UnitRecordContext.IconPath into an 82x272 frame made
for tall character art (bottom 202 rows = the visible card). The mods' units only have normal 55x98 / 88x157
cards, so they were stretched and overflowed the frame. This writes general-card-shaped art (transparent top,
unit card art cover-cropped into the card window) under ui/units/hx_captain/<skin>/[large/], plus a copy of the
vanilla layout whose unit branch points the mod's units (ui/units/<prefix>*) there. Vanilla units are untouched.
usage: python3 -I tools/captain_cards.py song|yuan      (writes extra_<camp>/, which build.py packs)
"""
import os, sys, subprocess, tempfile, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__))
import pack
WS = '/mnt/data/SteamLibrary/steamapps/workshop/content/779340/'
D = '/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data/'
CAMPS = {  # source packs, highest priority first (launcher order: story pack above models pack)
    'song': ('shaosong', [WS + '3852255551/v2.5_shaosong.pack', WS + '3852251645/v2.5_shaosong_models.pack']),
    'yuan': ('yuanmo', [WS + '3852248656/v2.5_yuanmo.pack', WS + '3852245165/v2.5_yuanmo_models.pack'])}
SIZES = {'': (82, 272, 202), 'large': (131, 435, 323)}   # (w, h, visible rows at the bottom), as vanilla hero art

def card(src, dst, w, h, vis):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['magick', src, '-resize', 'x%d' % vis, '-gravity', 'center', '-crop', '%dx%d+0+0' % (w, vis), '+repage',
                    '-background', 'none', '-gravity', 'south', '-extent', '%dx%d' % (w, h), 'PNG32:' + dst], check=True)

def main(camp):
    prefix, packs = CAMPS[camp]
    extra = os.path.join(os.path.dirname(__file__), '..', 'extra_' + camp)
    src = {}
    for p in reversed(packs):                      # lower priority first, higher overwrites
        for e in pack.read_pack(p)[1]:
            n = e[0].lower()
            if n.startswith('ui\\units\\' + prefix) and n.endswith('.png'): src[n] = (p, e)
    tmp = tempfile.mkdtemp(prefix='hxcap_'); jobs = []
    for n in src:
        if '_bobblehead' in n or '\\large\\' in n: continue
        skin, fname = n.split('\\')[2], n.split('\\')[-1]
        s = src.get('ui\\units\\%s\\large\\%s' % (skin, fname))
        if not s: print('no large source for', n); continue
        sp = os.path.join(tmp, skin + '__' + fname); open(sp, 'wb').write(pack.get(*s))
        for sub, (w, h, vis) in SIZES.items():
            jobs.append((sp, os.path.join(extra, 'ui', 'units', 'hx_captain', skin, sub, fname), w, h, vis))
    with cf.ThreadPoolExecutor(16) as ex:
        list(ex.map(lambda j: card(*j), jobs))
    van = next(e for e in pack.read_pack(D + 'data.pack')[1] if e[0].lower() == 'ui\\campaign ui\\unit_card_hero.twui.xml')
    x = pack.get(D + 'data.pack', van).decode('utf8')
    old = '( CcoUnitDetails &amp;&amp; IsCharacter == false ) =&gt; UnitRecordContext.IconPath'
    new = ('( CcoUnitDetails &amp;&amp; IsCharacter == false ) =&gt; StringReplace(UnitRecordContext.IconPath, '
           '&quot;ui/units/%s&quot;, &quot;ui/units/hx_captain/%s&quot;)' % (prefix, prefix))
    assert x.count(old) == 1
    out = os.path.join(extra, 'ui', 'campaign ui', 'unit_card_hero.twui.xml')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf8').write(x.replace(old, new))
    print(camp, len(jobs), 'images +', out)

main(sys.argv[1])
