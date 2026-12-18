"""Count NQ-review term slips (nq/TERMS.md 'do not write' forms) in each project's final text.
usage: python3 -I termscan.py [project ...]  (reads corpus.json + final/<p>.json; sym: ../sym-vi build inputs not covered)"""
import json, re, sys, os, collections
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rows = json.load(open(f'{W}/corpus.json'))
# (label, zh gate regex on the source (or English for 190e), vi regex)
T = [('Building kiến trúc', r'建筑|[Bb]uilding', r'(?i)\bkiến trúc'),
     ('Charge xung kích', r'冲锋|冲击|[Cc]harge', r'(?i)(?<!binh )\bxung kích'),
     ('Health máu/HP/sinh lực', r'生命|血量|[Hh]ealth|\bHP\b', r'(?i)\b(sinh lực|lượng máu|khí huyết)\b|\bHP\b|\bmáu\b'),
     ('Yellow Turbans Hoàng Cân', r'黄巾|Yellow Turban', r'Hoàng Cân'),
     ('Turn hiệp', r'回合|[Tt]urn', r'(?i)\bhiệp\b(?! (?:sĩ|khách|nghĩa|ước|định|hội|lực|đồng|trợ|thương|tác))'),
     ('Prestige uy vọng/uy tín', r'威望|[Pp]restige', r'(?i)\buy vọng\b'),
     ('Recruit tuyển mộ', r'招募|[Rr]ecruit', r'(?i)\btuyển mộ|chiêu binh'),
     ('Spy gián điệp', r'间谍|[Ss]py|[Ss]pies', r'(?i)\bgián điệp'),
     ('Corruption tham ô', r'腐败|[Cc]orruption', r'(?i)\btham ô'),
     ('Population nhân khẩu', r'人口|[Pp]opulation', r'(?i)\bnhân khẩu'),
     ('Satisfaction mức hài lòng', r'满意|[Ss]atisfaction', r'(?i)\bmức hài lòng'),
     ('Upkeep chi phí duy trì', r'维护|[Uu]pkeep', r'(?i)\bchi phí duy trì'),
     ('Public order trật tự', r'治安|[Pp]ublic order', r'(?i)\btrật tự\b'),
     ('Faction phe phái', r'派系|[Ff]action', r'(?i)\bphe phái\b'),
     ('Unit đơn vị', r'单位|部队|[Uu]nit', r'(?i)\bđơn vị\b'),
     ('Trade mậu dịch', r'贸易|[Tt]rade', r'(?i)\bmậu dịch|\bthương mại\b'),
     ('Vassal phiên thuộc', r'附庸|[Vv]assal', r'(?i)\bphiên thuộc'),
     ('Aspiration hoài bão', r'抱负|[Aa]spiration', r'(?i)\bhoài bão'),
     ('Ancillary phụ kiện', r'随从|附属|[Aa]ncillar', r'(?i)\bphụ kiện'),
     ('Buff/debuff', r'.', r'(?i)\b(de)?buff\b')]
ps = sys.argv[1:] or ['307', '384', 'hx25', '190e', 'ming']
for p in ps:
    fin = json.load(open(f'{W}/final/{p}.json'))
    c = collections.Counter(); ex = collections.defaultdict(list)
    for r in rows:
        if r['p'] != p: continue
        v = fin.get(r['vi'] if p == 'ming' else r['src'], r['vi'])
        for lab, z, rx in T:
            if re.search(z, r['src']) and re.search(rx, v):
                c[lab] += 1
                if len(ex[lab]) < 3: ex[lab].append((r['src'][:40], re.search(r'.{0,30}' + rx.replace('(?i)', '') + r'.{0,20}', v, re.I).group(0) if re.search(r'.{0,30}' + rx.replace('(?i)', ''), v, re.I) else v[:60]))
    print('##', p, dict(c))
    for lab in c:
        for e in ex[lab]: print('   ', lab, '|', e[0], '|', e[1])
