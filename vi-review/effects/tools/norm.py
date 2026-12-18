"""Label normalisation for effect rows: drop markup and number placeholders, keep the words."""
import re, unicodedata
TOK = re.compile(r'\[\[[^\]]*\]\]|\{\{(?!tr:)[^}]*\}\}')
NUM = re.compile(r'[+-]?%[+-]?[nds]%?|%%')
FW = str.maketrans({'：': ':', '（': '(', '）': ')', '，': ',', '；': ';', '！': '!', '？': '?', '　': ' '})
EDGE = ' :;,.+-=\t\n'


def _core(s):
    s = unicodedata.normalize('NFC', s).translate(FW)
    s = TOK.sub(' ', s); s = NUM.sub(' ', s)
    s = s.replace('\\n', ' ')
    s = re.sub(r'\s+', ' ', s).strip(EDGE)
    s = re.sub(r'\(\s*\)', '', s).strip(EDGE)
    return s


def label(s):
    """source label (zh or en)"""
    s = _core(s)
    return re.sub(r'\s*([:()])\s*', r'\1', s) if re.search('[一-鿿]', s) else s


def vlabel(s):
    return _core(s)


DOT = re.compile(r'\s*·\s*')
def split_title(s):
    """'title·label' (Butian/SYM/Ming order effects) -> (prefix incl. the dot, label part)"""
    parts = list(DOT.finditer(s))
    if not parts: return '', s
    m = parts[-1]
    return s[:m.end()], s[m.end():]


def is_label(src):
    """short stat line (not a sentence)"""
    c = _core(split_title(src)[1])
    if '\n' in src.replace('\\n', '\n') and len(c) > 30: return False
    num = bool(NUM.search(src))       # carries an amount placeholder: a stat line even with long unit names
    if re.search('[一-鿿]', c): return (len(c) <= 24 or (num and len(c) <= 50)) and '。' not in c
    return (len(c) <= 70 or (num and len(c) <= 160)) and not re.search(r'[.!?]\s', c + ' ')
