"""Aggregate held residuals with integer sums and verify all outcomes by prefix differences."""
from common import OUT,TMP,CELLS
from stats635 import sign,holm
import json,time
from collections import defaultdict
from statistics import mean

def summarize(tag):
    lists={'blind':json.loads((OUT/('fresh-'+tag+'.json')).read_text())['data']['blind'],
           'hard':json.loads((OUT/('hard-'+tag+'.json')).read_text())}
    groups=defaultdict(list)
    letters=defaultdict(list)
    for i,line in enumerate((TMP/('dose-'+tag+'.jsonl')).open()):
        needed,rows=json.loads(line)
        for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
            v=[dict(zip(needed[h],row[2][h])) for row in rows]
            for name,data in lists.items():
                k=name+'-'+tag+'-'+h
                for d in (1,2,4,8):
                    scores=[]
                    for x in data[i][z]:
                        p,q=x[:2]
                        assert x[j:j+2]==[v[0][p],v[0][q]]
                        diff=sum(row[p]-row[q] for row in v[:d])
                        a,b=map(needed[h].index,(p,q))
                        assert diff==sum(row[2][h][a] for row in rows[:d])-sum(row[2][h][b] for row in rows[:d])
                        scores.append(diff)
                        if name=='hard' and h=='B':
                            letters[x[2],d].append(diff)
                    groups[k,d].append(scores)
    assert i==255
    def desc(vals,d):
        return dict(n=len(vals),choice=(sum(x>0 for x in vals)+.5*vals.count(0))/len(vals),
                    mean=mean(vals)/(199*d))
    tests={}
    for (k,d),g in groups.items():
        rec=tests.setdefault(k,dict(curve={}))
        rec['curve'][d]={**desc(sum(g,[]),d),'keyMean':mean(sum(w)/(len(w) or 1) for w in g)/(199*d)}
        if d==8:
            stats=sign('dose-'+k,g)
            stats['delta']/=8
            assert abs(stats['delta']-rec['curve'][d]['keyMean'])<1e-10
            rec.update(stats)
    return tests,{c:{d:desc(letters[c,d],d) for d in (1,8)} for c,i in letters if i==1 and len(letters[c,i])>=20}

if __name__=='__main__':
    tic=time.monotonic()
    out,components={},{}
    for tag in CELLS:
        t,components[tag]=summarize(tag)
        out.update(t)
    holm(out)
    for k,v in sorted(out.items()):
        print(k,*[round(x['choice'],4) for x in v['curve'].values()],
              *[round(x['keyMean'],4) for x in v['curve'].values()],v['holm'])
    (OUT/'dose-summary.json').write_text(json.dumps(dict(seconds=time.monotonic()-tic,tests=out,
              letters=components),indent=1)+'\n')
