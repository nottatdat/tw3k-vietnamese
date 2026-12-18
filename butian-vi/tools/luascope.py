"""Which Lua string literals are player-facing (translated) — everything else (log lines, debug labels, ids,
reason tags, data-table labels that only reach the log) stays Chinese.
decide(path, text) -> set of literal start offsets to translate."""
import os, re
from common import lua_strings_all
# calls whose string arguments only reach lua_mod_log / debug reasons
LOGCALLS = {'log', 'ModLog', 'plog', 'feed_log', 'tps_degrade', 'flush', 'eb_sweep', 'defer', 'SWEEP', 'registered',
            'format', 'done', 'pcall', 'schedule', 'schedule_years', 'schedule_faces', 'schedule_wip', 'schedule_allfire',
            'hide', 'click', 'switch_to', 'apply_variants', 'ensure_slots', 'ensure_twins', 'hide_cover', 'close',
            'on_fail', 'match', 'tostring', 'dbg'}
PANEL = ('lt_pr207_panel.lua', 'lt_pr280_panel.lua', 'lt_pr207_data.lua', 'lt_pr280_data.lua')
CAT_CODES = {'军', '政', '外', '谋', '史'}   # order category keys (data cat = "军" <-> panel CATS): ids, never shown
# lt_frontend_timeline.lua: display strings live in these line ranges (tooltips, button labels, compat warnings);
# mod titles of other Workshop items (新武将合集, 【补天】兼容包·…) stay Chinese so players can search for them
FT_LINES = [(74, 85), (248, 248), (327, 327), (389, 390), (439, 439), (467, 469), (520, 522), (539, 541), (547, 549),
            (562, 563), (575, 584), (590, 596), (624, 626), (1394, 1395), (1444, 1450), (1860, 1861), (1960, 1960)]
FT_KEEP = {'【补天】兼容包·'}

def encl(d, pos):
    depth = 0; i = pos - 1; lim = max(0, pos - 3000)
    while i > lim:
        c = d[i]
        if c == ')': depth += 1
        elif c == '(':
            if depth == 0:
                m = re.search(r'([\w.:]+)\s*$', d[max(0, i - 60):i])
                return (m.group(1) if m else '(').split('.')[-1].split(':')[-1]
            depth -= 1
        i -= 1
    return '-'

def decide(path, d):
    b = os.path.basename(path); out = set()
    if b in PANEL:
        for L, s in lua_strings_all(d):
            if s in CAT_CODES: continue
            if encl(d, L.start()) in LOGCALLS: continue
            out.add(L.start())
    elif b == 'lt_frontend_timeline.lua':
        for L, s in lua_strings_all(d):
            ln = d.count('\n', 0, L.start()) + 1
            if not any(a <= ln <= z for a, z in FT_LINES) or s in FT_KEEP: continue
            if encl(d, L.start()) in LOGCALLS: continue
            out.add(L.start())
    elif b == 'lt_frontend_flags.lua':
        # NAMES = { [campaign] = { ["<leader name shown in the right column>"] = "<faction key>" } }: matched against
        # the displayed (translated) frontend_faction_leaders_localised_name rows -> must be translated the same way
        for L, s in lua_strings_all(d):
            if d[L.start() - 1:L.start()] == '[' and re.match(r'\]\s*=\s*"', d[L.end():L.end() + 6]): out.add(L.start())
    return out
