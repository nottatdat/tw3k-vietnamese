"""Lead state on disk (resume after a stop from disk alone). usage:
  state.py                         rescan chunks/out and rewrite state.json, print summary
  state.py dispatch NOTE CHUNK...  mark chunks dispatched (NOTE = worker label) and rescan
  state.py step TEXT               record the lead's current step / next step text
state.json: {chunks: {c###: {status: done|partial|missing, covered, total, dispatched?}}, step, pipeline}"""
import json, os, sys, glob, subprocess, datetime
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W)
SF = 'state.json'
st = json.load(open(SF)) if os.path.exists(SF) else {}
st.setdefault('chunks', {}); st.setdefault('step', '')
st['pipeline'] = ['translate all chunks (n000, c000-c067, r000) via PROMPT.txt workers, segs.py keeps partial work',
                  'residue.py fixes -> fixes.json / out edits', 'tools/build.py -> release/butian_vi.pack', 'tools/verify.py',
                  'pgrep guard then tools/install.py', 'final report to coordinator']
st['resume'] = ('after a stop: run tools/state.py; every chunk not done gets re-dispatched to a Sonnet worker with PROMPT.txt '
                '(segs.py status gives the worker only the missing ids and the next seg number; never delete valid seg/part files). '
                'Leftover strings: chunk.py r -> chunks/r*.json. Decisions live in DECISIONS.md, glossary.json, fixes.json.')
args = sys.argv[1:]
if args[:1] == ['dispatch']:
    for c in args[2:]: st['chunks'].setdefault(c, {})['dispatched'] = args[1] + ' @ ' + datetime.datetime.now().isoformat(timespec='minutes')
elif args[:1] == ['step']: st['step'] = ' '.join(args[1:]) + ' (' + datetime.datetime.now().isoformat(timespec='minutes') + ')'
for f in sorted(glob.glob('chunks/[cnr][0-9][0-9][0-9].json')):
    c = os.path.basename(f)[:-5]
    r = subprocess.run([sys.executable, '-I', 'tools/segs.py', 'status', c], capture_output=True, text=True).stdout.strip()
    tf = f'chunks/{c}.todo.json'
    e = st['chunks'].setdefault(c, {}); total = len(json.load(open(f)))
    if r.endswith('done'): e.update(status='done', covered=total, total=total); e.pop('dispatched', None)
    else:
        cov = int(r.split()[1].split('/')[0]); e.update(status='partial' if cov else 'missing', covered=cov, total=total)
    if os.path.exists(tf) and 'dispatched' not in e: os.remove(tf)   # status writes todo; keep only for live workers
json.dump(st, open(SF, 'w'), ensure_ascii=False, indent=1)
S = st['chunks']; print('done', sum(v['status'] == 'done' for v in S.values()), '/', len(S),
    '| not done:', ' '.join(f"{k}({v['covered']}/{v['total']}{'*' if 'dispatched' in v else ''})" for k, v in S.items() if v['status'] != 'done'))
print('step:', st['step'])
