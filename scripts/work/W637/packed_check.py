from replay import read,source,OUT
from pathlib import Path
import subprocess,json,time
exe=Path('generated/work_W637/packed_check')
def scan(groups,rows,m):
    letters=sorted(set(''.join(sum(groups,[]))))
    seq=[[letters.index(c)+1+(32 if m and not i else 0) for i,c in enumerate(w)] for w in sum(groups,[])]
    v=''.join(' '.join(map(str,[len(t)]+t))+'\n' for t in seq+rows)
    output=subprocess.check_output([exe],input=v,text=True)
    stats,*hist=output.splitlines()
    print(stats,flush=True)
    return list(map(int,stats.split()[:4])),[{str(i):int(v) for i,v in enumerate(row.split()) if int(v)} for row in hist],float(stats.split()[-1])
if __name__=='__main__':
    start=time.monotonic()
    checks=[]
    for mode in range(2):
        a,b,c=scan(source(),list(read().values()),mode)
        checks.append(dict(counts=a,lengths=b,cpu=c))
    for m,d in enumerate(json.loads((OUT/'packed.json').read_text())['modes']):
        assert checks[m]['counts']==[r['live'] for r in d['local']]+[d['joint'][k] if k in d['joint'] else 0 for k in ['pairs','joint']]
        assert checks[m]['lengths']==[r['bylen'] for r in d['local']]
    (OUT/'packed_check.json').write_text(json.dumps(dict(checks=checks,seconds=time.monotonic()-start),indent=1)+'\n')
