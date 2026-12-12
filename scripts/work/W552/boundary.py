"""Non-book positive witness for both W2 capacity filters and the clipped bound."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import time
from test_screen import L, D, OUT, c, digest
from short_prefix import possible
from replay_short import check
from strata import budgets


def main():
    before = time.perf_counter()
    alphabet = [chr(65+i) for i in range(28)]
    common = ''.join(alphabet[:24])
    anchor = 'AB'+common[3:]+'C'
    w2 = common*3+common[:21]+''.join(x*2 for x in alphabet[24:])
    group = 'ABCDEGHIJKLMNOPQRSTU'
    prefixes = [anchor,anchor+'B',anchor+'C',w2,'ABCDEGHIJL','ABCDEH',
                group,group+'B',group+'C']
    assert len(group)==20 and len(anchor)==24 and len(w2)==101
    prefixes[0] += 'A'
    prefixes[6] += 'A'
    target = Counter({x:67 if i<5 else 36 if i<24 else 2 for i,x in enumerate(alphabet)})
    left = list((target-Counter(''.join(prefixes))).elements())
    assert len(left)+sum(map(len,prefixes))==1027
    tag = '20261203552-W552-boundary'
    c.rng(tag+'-fill',0).shuffle(left)
    words = [p+''.join(left.pop() for _ in range(n-len(p))) for p,n in zip(prefixes,L)]
    assert not left and list(map(len,words))==L
    assert all(words[i][:k]==words[j][:k] and words[i][k]!=words[j][k] for (i,j),k in D.items())
    chapter = ''.join(words)
    assert Counter(chapter)==target
    banks = [budgets(w,'expected',target,alphabet) for w in words]
    assert banks==[c.allocate(w,'expected',target,alphabet,None) for w in words]
    assert sum(banks[3].values())==61
    assert possible(w2) and check(w2)
    prog = Path('generated/work_W552/waste')
    assert digest(prog)==json.loads((OUT/'waste.json').read_text())['executable']['sha256']
    lines = subprocess.check_output([str(prog)],input=chapter+'\n',text=True).splitlines()
    expected = f'P {sum(L[:3])} 0 1 29 '
    row, = [line for line in lines if line.startswith(expected)]
    slack = 1027*101-3081*29
    assert int(row.split()[-1])==101*8-slack
    for i in range(1000):
        r = c.rng(tag,i)
        wires = []
        for j,(word,b) in enumerate(zip(words,banks)):
            if j!=3:
                wires.append(c.emit(r,word,b))
                continue
            names = list(range(83))
            r.shuffle(names)
            idx = names.index(66)
            names[0],names[idx] = names[idx],names[0]
            pools = {}
            for x in alphabet:
                pools[x],names = names[:b[x]],names[b[x]:]
            visits = Counter()
            y = []
            for x in word:
                y.append(pools[x][visits[x]%b[x]])
                visits[x] += 1
            wires.append(bytes(y))
        for w,b,y in zip(words,banks,wires):
            assert y[0]==66 and all(a!=z for a,z in zip(y,y[1:]))
            lookup = {}
            for x,v in zip(w,y):
                assert lookup.setdefault(v,x)==x
            assert not Counter(lookup.values())-Counter(b)
        if len(set(b''.join(wires)))==83:
            break
    else:
        raise RuntimeError('coverage cap')
    assert len(set(wires[3]))==61
    out = dict(attempts=i+1,source_forks=len(D),distinct=list(map(lambda w:len(set(w)),wires)),
               pooled_slack_times101=slack,charged_times101=808,certificate=row,
               seconds=time.perf_counter()-before)
    print(out)
    (OUT/'boundary.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
