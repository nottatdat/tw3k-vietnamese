#!/bin/bash
# 2026-12-19 effect wording pass: verify + diff every rebuilt pack against the pre-pass build (stage_pre_effects). Log: effects_check.log
P=$(cd "$(dirname "$0")/../.." && pwd); S=$P/vi-review/rebuild/stage; O=$P/vi-review/rebuild/stage_pre_effects
cd $P/vi-review/rebuild
chk() { echo "#### $1"; python3 -I verify_pack.py "$2" "$3" | grep -v '^  TOK' | grep -v '^$' | head -6; echo "verify rc=${PIPESTATUS[0]}"; python3 -I locdiff.py "$2" "$3" "effects:$1" 6 | sed -n '1,7p'; }
chk vi_fonts_fix $O/vi_fonts_fix.pack $S/vifonts/vi_fonts_fix.pack
chk 307 $O/307/rtz307bc_vi.pack $S/307/rtz307bc_vi.pack
chk 384v3-main $O/384v3/rtz384_vi.pack $S/384v3/rtz384_vi.pack
chk 384v3-econ $O/384v3/rtz384_econ_vi.pack $S/384v3/rtz384_econ_vi.pack
chk 384lm $O/384lm/rtz384_40_vi.pack $S/384lm/rtz384_40_vi.pack
chk hx25-1127 $O/hx25/shaosong1127_vi.pack $S/hx25/shaosong1127_vi.pack
chk hx25-1360 $O/hx25/yuanmo1360_vi.pack $S/hx25/yuanmo1360_vi.pack
chk 190e-local $O/190e/190e_vi.pack $S/190e/190e_vi.pack
chk 190e-public $O/190e_pub/190e_vi.pack $S/190e_pub/190e_vi.pack
chk sym-local $O/sym/songyuanming_vi.pack $S/sym/songyuanming_vi.pack
chk sym-workshop $O/symws/songyuanming_vi.pack $S/symws/songyuanming_vi.pack
chk ming-main $O/ming/ming1644_vi.pack $S/ming/ming1644_vi.pack
chk ming-taizi $O/ming/ming1644_taizi_vi.pack $S/ming/ming1644_taizi_vi.pack
chk ming-battle $O/ming/ming1644_battle_vi.pack $S/ming/ming1644_battle_vi.pack
chk butian $O/butian_vi.release.pack $P/butian-vi/release/butian_vi.pack
