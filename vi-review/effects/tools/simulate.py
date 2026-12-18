"""Apply efx (rules + labels + auto labels) to the inventory records and report what is left.
Grouping: vanilla rows by English label (the game is played in English with NQ), mod rows by their source label
(zh; en for 190e); a mod label also joins the vanilla group of the vanilla rows with the same zh label.
usage: python3 -I tools/simulate.py [--derive]   --derive rewrites effect_labels_auto.json first
"""
import os, sys, json, collections, importlib
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H)
sys.path.insert(0, E); sys.path.insert(0, H)
from norm import label, vlabel, split_title
EN_PACKS = {'vanilla', '190e'}


def lang(r): return 'en' if r['pack'] in EN_PACKS else 'zh'


def run(efx, recs):
    out = []
    for r in recs:
        zh = r['zh'] if lang(r) == 'zh' else None
        en = r['en'] if lang(r) == 'en' else None
        v = efx.fix(r['key'], r['vi'], zh=zh, en=en)
        out.append(dict(r, vi2=v, lvi2=vlabel(split_title(v)[1])))
    return out


def gkey(r):
    if lang(r) == 'en': return ('en:' + r['len']) if r['len'] else None
    return ('zh:' + r['lzh']) if r['lzh'] else None


def groups(recs, field='lvi2'):
    g = collections.defaultdict(list)
    for r in recs:
        if not r['is_label']: continue
        k = gkey(r)
        if k: g[k].append(r)
    return g


def derive(recs):
    """auto labels: vanilla en groups -> majority; zh labels -> vanilla form when the vanilla rows with that zh agree,
    else the majority of the mod rows (ties: vanilla first)."""
    g = groups(recs)
    auto = {}
    van_zh = collections.defaultdict(collections.Counter)
    for r in recs:
        if r['pack'] == 'vanilla' and r['is_label'] and r['lzh']: van_zh['zh:' + r['lzh']][r['lvi2']] += 1
    for k, rows in g.items():
        if '{{' in k: continue
        forms = collections.Counter(r['lvi2'] for r in rows)
        vanc = collections.Counter(r['lvi2'] for r in rows if r['pack'] == 'vanilla')
        if k.startswith('zh:') and len({f.casefold() for f in van_zh.get(k, {})}) == 1:
            best = next(iter(van_zh[k]))                       # base-game form (vanilla rows with this zh agree)
        elif len({f.casefold() for f in vanc}) == 1:
            best = next(iter(vanc))                            # base-game form in this en group
        elif len({f.casefold() for f in forms}) > 1:
            vf = van_zh.get(k, collections.Counter())
            best = max(forms, key=lambda f: (vanc.get(f, 0), forms[f], vf.get(f, 0), -len(f)))
        else:
            continue
        if not best or len({f.casefold() for f in forms} | {best.casefold()}) == 1: continue
        auto[k] = best[:1].lower() + best[1:] if best[1:2].islower() and best[:1].isupper() and not _proper(best) else best
    # en labels of 190E that equal a vanilla en label: vanilla's form
    return auto


def _proper(s):
    w = s.split(' ')[0]
    return w in PROPER


PROPER = set()


def main():
    inv = json.load(open(os.path.join(E, 'inventory.json')))
    recs = inv['records']
    import efx
    if '--derive' in sys.argv:
        json.dump({}, open(os.path.join(E, 'effect_labels_auto.json'), 'w'))
        importlib.reload(efx)
        # names that open a label keep their capital (unit / faction names): first words of vanilla rows that NQ capitalises mid-row
        for r in recs:
            v = r['vi']
            for w in v.split(' ')[1:]:
                if w[:1].isupper() and w[1:2].islower(): PROPER.add(w)
        res = run(efx, recs)
        auto = derive(res)
        hand = set(efx.LABELS)
        auto = {k: v for k, v in sorted(auto.items()) if k not in hand}
        json.dump(auto, open(os.path.join(E, 'effect_labels_auto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('auto labels', len(auto))
        importlib.reload(efx)
    efx.STATS.clear()
    res = run(efx, recs)
    g = groups(res)
    multi = {k: rows for k, rows in g.items() if len({r['lvi2'].casefold() for r in rows}) > 1}
    ch = collections.Counter(r['pack'] for r in res if r['vi2'] != r['vi'])
    print('rows changed per pack:', dict(ch))
    print('stats:', {k: (v if not isinstance(v, list) else len(v)) for k, v in efx.STATS.items()})
    print('multi-form groups left:', len(multi))
    with open(os.path.join(E, 'work', 'left.tsv'), 'w') as f:
        for k, rows in sorted(multi.items(), key=lambda x: -len(x[1])):
            c = collections.Counter((r['lvi2'], r['pack']) for r in rows)
            f.write(k + '\t' + ' || '.join(f'{v} [{p}:{n}]' for (v, p), n in c.most_common()) + '\n')
    json.dump([{k: r[k] for k in ('pack', 'key', 'vi', 'vi2')} for r in res if r['vi2'] != r['vi']],
              open(os.path.join(E, 'work', 'changes.json'), 'w'), ensure_ascii=False, indent=0)
    return res


if __name__ == '__main__':
    main()
