from time import perf_counter
import json
from subprocess import Popen,PIPE
from collections import Counter
from scan import ROOT,OUT,WORDS,shuffled,text,rng
from replay import raw


def packet(y):
    return ' '.join(' '.join(map(str,[len(v),*v])) for v in y)


def summary(rows):
    assert len(rows)==999
    return [dict(sorted(Counter(col).items())) for col in zip(*rows)]


def main():
    start = perf_counter()
    y = raw()
    exe = ROOT/'generated/work_W577/segments'
    proc = Popen([str(exe)],stdin=PIPE,stdout=PIPE,text=True)
    def ask(r,data):
        print(data,file=proc.stdin,flush=True)
        k,*nums = map(int,proc.stdout.readline().split())
        assert k==r and len(nums)==54
        return nums
    actual = ask(-1,''.join(WORDS)+' '+packet(y))
    print(actual,flush=True)
    rows = {}
    for kind in ('N1','text'):
        records = []
        for r in range(999):
            g = rng(kind,r)
            val = packet(shuffled(y,g)) if kind=='N1' else ''.join(text(g))
            key = r if kind=='N1' else -r-2
            records.append(ask(key,str(key)+' '+val))
        rows[kind] = dict(sample=records[:2],overall=summary([row[:6] for row in records]),
                          tails=[sum(row[k]>=v for row in records) for k,v in enumerate(actual)])
        print(kind,rows[kind]['tails'],perf_counter()-start,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    out = dict(eye=actual,controls=rows,seconds=perf_counter()-start)
    (OUT/'segments.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
