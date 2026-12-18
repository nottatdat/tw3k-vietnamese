"""Set the changenote of Workshop vdf files (nothing else in them changes).
usage: [CHANGENOTE=...] [BAK_STAMP=...] python3 -I changenote.py <file.vdf> ..."""
import sys, re, shutil, os
NOTE_20261218 = 'Đồng bộ bản dịch gốc game (NQ) đã rà soát, thống nhất tên người và địa danh. / Synced with the reviewed base-game text; unified character and place names.'
NOTE = os.environ.get('CHANGENOTE') or NOTE_20261218
STAMP = os.environ.get('BAK_STAMP', '20261218-rebuild')
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    bd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(p))), '_bak-' + STAMP); os.makedirs(bd, exist_ok=True)
    b = os.path.join(bd, os.path.basename(p))
    if not os.path.exists(b): shutil.copy2(p, b)
    s2, n = re.subn(r'("changenote"\s+)"[^"]*"', lambda m: m.group(1) + '"' + NOTE + '"', s)
    assert n == 1, (p, n)
    open(p, 'w', encoding='utf-8').write(s2); print(p, 'changenote set')
