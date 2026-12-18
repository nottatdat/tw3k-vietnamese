#!/bin/sh
# Copy the publishable part of the work folders (siblings of this repo) into it.
# Publishable = tools, rules/prompts and lead decisions; export_tables.py then writes translations/*.tsv from the
# released packs.
# Never copied: anything extracted from the mods or the base game (src/, orig/, chunks/, where.json, TM files built
# from NQ or vanilla text, card art), built packs, and the translation_bench glossaries (bench_names.json,
# name_conflicts.tsv).
set -eu
cd "$(dirname "$0")"
SRC=${SRC:-..}
rm -rf rtz307-vi rtz384lm-vi hx25-vi 190e-vi sym-vi butian-vi vi-review vi-fonts tw3k-launcher-playsets workshop-tools
cp_tools() {  # dir, extra files...
  d=$1; shift
  mkdir -p "$d/tools"
  find "$SRC/$d/tools" -maxdepth 1 -type f \( -name '*.py' -o -name '*.lua' -o -name '*.sh' \) ! -name 'bench_names.py' -exec cp {} "$d/tools/" \;
  for f in "$@"; do [ -e "$SRC/$d/$f" ] && cp "$SRC/$d/$f" "$d/"; done
}
cp_tools rtz307-vi RULES.md fixes.json flagged.json
cp_tools rtz384lm-vi RULES.md PROMPT.txt fixes.json flagged.json missing.json
cp_tools hx25-vi RULES.md PROMPT.txt REPAIR.txt fixes.json flagged.json missing.json
cp_tools 190e-vi RULES.md PROMPT.txt fixes.json flagged.json names_vi.json names_forms.json fullnames.json
cp_tools sym-vi RULES.md TERMS.md DECISIONS.md PROMPT.txt REPAIR.txt glossary.json fixes.json
cp_tools butian-vi RULES.md PROMPT.txt DECISIONS.md glossary.json fixes.json
cp_tools vi-review STYLE_PLAIN.md POLISH.md REVIEW_TERMS.md WINDOWS.md GAP_PROMPT.md terms.json renames.json \
  names_fix.json names_lead.json decisions.json ming_handfix.json hv.json
# NQ review: tools and written decisions only (nq_final/base/canon data hold NQ text or bench-derived names)
cp_tools vi-review/nq DECISIONS.md TERMS.md PROMPT.md
# effect wording: one form per effect label, shared by every build (efx.py reads effect_forms.json next to it)
cp_tools vi-review/effects DECISIONS.md efx.py effect_forms.json effect_labels_auto.json
mkdir -p vi-review/rebuild
cp "$SRC"/vi-review/rebuild/*.sh "$SRC"/vi-review/rebuild/*.py vi-review/rebuild/
mkdir -p vi-fonts tw3k-launcher-playsets workshop-tools
cp "$SRC"/vi-fonts/build.py "$SRC"/vi-fonts/pack.py vi-fonts/
cp -r "$SRC"/tw3k-launcher-playsets/. tw3k-launcher-playsets/
cp "$SRC"/tools/ugc_*.py workshop-tools/
# private-only lines: SYM prompt lines that point at / quote translation_bench
sed -i '/translation_bench/d' sym-vi/PROMPT.txt butian-vi/PROMPT.txt
sed -i 's/ + translation_bench//' vi-review/nq/tools/build_canon.py
# machine paths in prompts/docs -> repo-relative
grep -rlI '/home/[^/]*/src/playground/' . --exclude=sync.sh | xargs -r sed -i 's|/home/[^/]*/src/playground/||g'
sed -i 's| (private working files in ../geo_private, never synced)||' vi-review/nq/DECISIONS.md
# rebuild scripts: absolute work dir -> the folder above this repo's copy
sed -i 's|^P=/home/[^/;]*/src/playground;|P=$(cd "$(dirname "$0")/../.." \&\& pwd);|' vi-review/rebuild/*.sh
find . -name __pycache__ -prune -exec rm -rf {} +
python3 -I export_tables.py
