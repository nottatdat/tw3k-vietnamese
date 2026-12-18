#!/bin/bash
# verify + diff every staged pack against the previous release (published content or its backup). Log: final_check.log
P=$(cd "$(dirname "$0")/../.." && pwd); G="/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data"; S=$P/vi-review/rebuild/stage
cd $P/vi-review/rebuild
chk() { echo "#### $1"; python3 -I verify_pack.py "$2" "$3" | grep -v '^  TOK' | grep -v '^$' | head -6; echo "verify rc=${PIPESTATUS[0]}"; python3 -I locdiff.py "$2" "$3" "$1" 10 | head -1 | python3 -I -c "import json,sys; d=json.loads(sys.stdin.read()); print('DIFF rows', d['rows_changed'], 'keys', d['keys_changed'], 'added', d['rows_added'], 'removed', d['rows_removed'], 'nonloc', len(d['nonloc_files_changed']), 'files+', len(d['files_added']), 'files-', len(d['files_removed']))"; }
b() { local x="$P/$1/_bak-20261218-rebuild/$2"; [ -f "$x" ] && echo "$x" || echo "$P/$1/upload/$2"; }
chk 307 "$(b rtz307-vi-release content_main/rtz307bc_vi.pack)" $S/307/rtz307bc_vi.pack
chk 384lm "$(b rtz384lm-vi-release content_main/rtz384_40_vi.pack)" $S/384lm/rtz384_40_vi.pack
chk hx25-1127 "$(b hx25-vi-release content_1127/shaosong1127_vi.pack)" $S/hx25/shaosong1127_vi.pack
chk hx25-1360 "$(b hx25-vi-release content_1360/yuanmo1360_vi.pack)" $S/hx25/yuanmo1360_vi.pack
chk 190e-public "$(b 190e-vi-release content_main/190e_vi.pack)" $S/190e_pub/190e_vi.pack
chk sym-workshop $P/sym-vi-release/upload/content_main/songyuanming_vi.pack $S/symws/songyuanming_vi.pack
chk sym-local "$G/songyuanming_vi.pack" $S/sym/songyuanming_vi.pack
chk ming-main "$(b ming1644-vi-release content_main/ming1644_vi.pack)" $S/ming/ming1644_vi.pack
chk ming-taizi "$(b ming1644-vi-release content_taizi/ming1644_taizi_vi.pack)" $S/ming/ming1644_taizi_vi.pack
chk ming-battle "$(b ming1644-battle-vi-release content_main/ming1644_battle_vi.pack)" $S/ming/ming1644_battle_vi.pack
