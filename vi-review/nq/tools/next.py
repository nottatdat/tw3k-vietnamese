import os, glob, sys
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
busy = set(sys.argv[2:])
todo = [os.path.basename(f)[:-5] for f in sorted(glob.glob(f'{N}/chunks/c*.json')) if not os.path.exists(f'{N}/out/' + os.path.basename(f))]
print(len(todo), 'left;', ' '.join([c for c in todo if c not in busy][:n]))
