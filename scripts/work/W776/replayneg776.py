"""W776 sanity: the Python replay must refuse corrupted witnesses (one advance changed by +1,
copied pair swapped to a wrong partner). Uses plant 0's first survivor via decide776 one."""
import subprocess, sys, json
sys.path.insert(0, 's')
import replay776 as rp
k = int(sys.argv[1]) if len(sys.argv) > 1 else 0
st = json.load(open('build/plant%d.json' % k))
args = [str(st[x]) for x in ('dr', 'step', 'lo', 'id', 's')]
wires = rp.lines_of('build/plant%d.txt' % k)
out = subprocess.run(['./build/decide776.exe', 'one', '6', '8', *args], stdin=open('build/plant%d.txt' % k), capture_output=True, text=True).stdout
row = next(r for r in out.splitlines() if r.startswith('WIT '))
head, *parts = row[4:].split('|'); dr, step, lo, i, s = map(int, head.split())
adv = [list(map(int, x.split())) for x in parts]
res = {'original': rp.verify(wires, 234899046, 4484, 6, 8, dr, step, lo, i, s, adv)}
bad = 0
for p in range(9):
    for j in (0, len(adv[p]) // 2, len(adv[p]) - 1):
        a2 = [x[:] for x in adv]; a2[p][j] = (a2[p][j] + 1) % 83
        bad += rp.verify(wires, 234899046, 4484, 6, 8, dr, step, lo, i, s, a2) != 'ok'
res['corrupted_refused'] = '%d/27' % bad
res['wrong_pair_6_7'] = rp.verify(wires, 234899046, 4484, 6, 7, dr, step, lo, i, s, adv)
print(json.dumps(res))
