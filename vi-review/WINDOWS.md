# Clause rewrite: context-dependent Hán Việt terms (brief for editor agents)

These come from private fan translations (Chinese → Vietnamese) of mods for *Total War: Three Kingdoms*. Each
entry is one clause cut from a longer Vietnamese text. Its `terms` map a stiff Hán Việt word found in the clause
to the lead's suggested replacements. Pick the one that fits the context, or keep the word if it is part of a name
or title. `src` is the start of the Chinese source, for context.

Rules:
- Read `vi-review/STYLE_PLAIN.md` first; it is binding.
- Change only what the terms require, plus the minimal grammar around them. Keep everything else in the clause
  exactly the same: names, numbers, tags, spacing, capitalisation.
- The new clause replaces the old one inside its sentence. It must still fit, so do not add punctuation at the
  ends.
- If no change is right, leave the entry out of your output.

Output: `windows/wNN.out.json` = `{"<id>": "<new clause>"}`. Validate it with python3: it parses, every key is an
input id, the numbers are unchanged, and there are no Han characters. Reply with the count changed.
