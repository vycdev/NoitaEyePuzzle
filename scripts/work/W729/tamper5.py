"""Tamper tests of vcert on cert5 certificates: each tampered certificate must FAIL."""
import subprocess, sys, json
VC = './vcert.exe'
def vc(inp, sk, safe):
    return subprocess.run([VC, inp, sk, str(safe), '60'], capture_output=True, text=True).stdout.strip()
inp, sk = sys.argv[1], sys.argv[2]
toks = open(sk).read().split('\n')
toks = [t for t in toks if t]
out = {'genuine': vc(inp, sk, 1)}
# 1. drop the last child subtree of the root
def subtree_end(i):
    t = toks[i]
    if t == 'X': return i + 1
    _, r, c = t.split(); j = i + 1
    for _ in range(int(c)):
        assert toks[j].startswith('K'); j = subtree_end(j + 1)
    return j
_, r, c = toks[0].split()
j = 1; starts = []
for _ in range(int(c)):
    starts.append(j); j = subtree_end(j + 1)
cut = toks[:1] + toks[1:starts[-1]]
cut[0] = 'B %s %d' % (r, int(c) - 1)
open('tmp/t_drop.txt', 'w').write('\n'.join(cut) + '\n')
out['dropped_child'] = vc(inp, 'tmp/t_drop.txt', 1)
open('tmp/t_x.txt', 'w').write('X\n')
out['fake_root_X'] = vc(inp, 'tmp/t_x.txt', 1)
out['wrong_safe_flag'] = vc(inp, sk, 0)
# fake X deeper: replace the first non-trivial subtree under the root's first child by X
first = starts[0] + 1
if toks[first] != 'X':
    e = subtree_end(first)
    fake = toks[:first] + ['X'] + toks[e:]
    open('tmp/t_deepx.txt', 'w').write('\n'.join(fake) + '\n')
    out['fake_inner_X'] = vc(inp, 'tmp/t_deepx.txt', 1)
if len(sys.argv) > 3:
    out['fake_X_on_solvable'] = vc(sys.argv[3], 'tmp/t_x.txt', 1)
print(json.dumps(out, indent=1))
json.dump(out, open('out/tamper5.json', 'w'), indent=1)
