#!/bin/bash
# Install every staged pack locally (data/ + the Ming local Workshop folders). put.py refuses while the launcher or game
# runs, keeps the first .bak-20261218-rebuild backup and writes atomically. Re-runnable.
P=$(cd "$(dirname "$0")/../.." && pwd); S=$P/vi-review/rebuild/stage
G="/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/data"; W=/mnt/data/SteamLibrary/steamapps/workshop/content/779340
if pgrep -f -i '[L]auncher\.exe|[T]hree_kingdoms\.exe' >/dev/null; then echo "launcher or game running: not installing"; exit 2; fi
python3 -I $P/vi-review/rebuild/put.py \
  $S/307/rtz307bc_vi.pack "$G" $S/384lm/rtz384_40_vi.pack "$G" \
  $S/hx25/shaosong1127_vi.pack "$G" $S/hx25/yuanmo1360_vi.pack "$G" \
  $S/190e/190e_vi.pack "$G" $S/sym/songyuanming_vi.pack "$G" \
  $S/ming/ming1644_vi.pack $W/3833295543 $S/ming/ming1644_taizi_vi.pack $W/3833295601 $S/ming/ming1644_battle_vi.pack $W/3838475242
