"""Our name decisions over NQ / TM forms (owner: our spellings win everywhere):
吕 surname = Lã (except Lã Bất Vi/Vọng/thị style already Lã), 长孙 Trưởng Tôn, 段 Đoàn, 任 Nhậm, 曾 Tăng.
CANON = vi-review/nq/canon_names.json (all vanilla names with these decisions applied, by the NQ review lead)."""
import json, os, re
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_C = f'{P}/vi-review/nq/canon_names.json'
CANON = json.load(open(_C)) if os.path.exists(_C) else {}
UPC = '[A-ZĐÂĂÊÔƠƯÁÀẢÃẠẤẦẨẪẬẮẰẲẴẶÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ]'
RULES = [('吕', r'L[ữã]', 'Lã'), ('长孙', r'Tr[ưườ]+ng Tôn', 'Trưởng Tôn'), ('段', r'Đo[ạà]n', 'Đoàn'),
         ('任', r'Nhi[ệê]m', 'Nhậm'), ('曾', r'T[ằă]ng', 'Tăng')]
def fix_names(src, vi):
    """rewrite NQ/agent surname variants in vi when src has the char; only before another capitalised word (a name)"""
    for zh, pat, to in RULES:
        if zh in src:
            vi = re.sub(r'(?<![\w])' + pat + r'(?= ' + UPC + ')', to, vi)
    return vi
