"""Audit the weak ten-group positive without exporting any key."""
import json
import subprocess
import time
from itertools import combinations
from log import OUT, data, tags, NAMES
from panelcheck import inputs
from skip import projection


def pairs(t,v):
    return [(i,j) for i,j in combinations(range(len(t)),2) if t[i]>=0 and t[i]==t[j] and v[i]!=v[j]]


if __name__=='__main__':
    start=time.monotonic()
    d=[b[1:] for b in data()]
    seq=tags(inputs()['short'])
    t=projection(seq,10)
    inp=' '.join(map(str,[0,len(t),10,len(d),*t,*(x for w in d for x in [len(w),*w])]))+'\n'
    s=subprocess.run(['generated/work_W569/dag','audit'],input=inp,text=True,capture_output=True,check=True)
    stats,line=s.stdout.splitlines()
    assert stats.split()[0]=='1'
    order=list(map(int,line.split()))
    idx=order[9:]
    order=order[:9]
    assert sorted(order)==list(range(9)) and len(idx)==len(t)
    v=sum([d[i] for i in order],[])
    assert 0<=idx[0] and idx[-1]<len(v) and idx==sorted(set(idx))
    vals=[v[j] for j in idx]
    backwards=[v[::-1][len(v)-1-j] for j in idx[::-1]]
    assert not pairs(t,vals) and not pairs(t[::-1],backwards)
    bad=next((i,j) for j in range(len(seq)) for i in range(j) if (seq[i]==seq[j])!=(vals[i]==vals[j]))
    out=dict(order=[NAMES[i] for i in order],indices=idx,conflict=bad,seconds=time.monotonic()-start)
    print(out['order'],bad,out['seconds'])
    (OUT/'witness.json').write_text(json.dumps(out)+'\n')
