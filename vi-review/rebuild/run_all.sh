#!/bin/bash
# Rebuild every pack into rebuild/stage (no installs). Log: rebuild/run_all.log
set -e
P=$(cd "$(dirname "$0")/../.." && pwd); S=$P/vi-review/rebuild/stage
mkdir -p $S/307 $S/384lm $S/hx25 $S/190e $S/190e_pub $S/sym $S/symws
echo "== 307 $(date +%T)"; cd $P/rtz307-vi && python3 -I tools/build.py $S/307/rtz307bc_vi.pack | tail -2
echo "== 384lm $(date +%T)"; cd $P/rtz384lm-vi && python3 -I tools/build.py $S/384lm/rtz384_40_vi.pack | tail -2
echo "== hx25 $(date +%T)"; cd $P/hx25-vi && python3 -I tools/build.py $S/hx25 | tail -3
echo "== 190e $(date +%T)"; cd $P/190e-vi && python3 -I tools/build.py $S/190e/190e_vi.pack | tail -1 && python3 -I tools/public.py $S/190e/190e_vi.pack $S/190e_pub/190e_vi.pack
echo "== sym $(date +%T)"; cd $P/sym-vi && python3 -I tools/tm_build.py | tail -1 && python3 -I tools/build.py $S/sym | tail -4 && python3 -I tools/build.py $S/symws --workshop | tail -1
echo "== done $(date +%T)"
