from common import OUT,CELLS
from stats635 import desc,vowel
from statistics import mean
import json,time

def analyze(tag,data,z,j):
    vv=vowel(tag)
    out={}
    for group in ['all','close','behind','same']:
        rows=[]
        for rec in data:
            rows.append([x for x in rec[z] if
                dict(all=True,close=x[4:6]==x[6:8] and abs(x[8]-x[9])<=.25*199,
                     behind=x[8]<=x[9],same=all((v in vv)==(x[2] in vv) for v in x[3]))[group]])
        flat=sum(rows,[])
        checks=[]
        for idx,r in enumerate(data):
            for x in r[z]:
                if group=='close' and (x[4]!=x[6] or x[5]!=x[7] or 4*abs(x[8]-x[9])>199): continue
                if group=='behind' and x[9]<x[8]: continue
                if group=='same' and sum(a in vv for a in x[3])!=2*(x[2] in vv): continue
                checks.append((x[8]-x[9],x[j]-x[j+1]))
        assert len(checks)==len(flat)
        record=dict(keys=sum(bool(r) for r in rows),n=len(flat))
        for k,pos in enumerate((8,j)):
            a=desc([x[pos:pos+2] for x in flat])
            if not flat: continue
            assert sum(1+(v[k]>0)-(v[k]<0) for v in checks)==2*a['wins']+a['ties']
            assert abs(sum(v[k] for v in checks)/len(flat)/199-a['diff'])<1e-10
            a['choice']=(a['wins']+.5*a['ties'])/len(flat)
            record[['train','held'][k]]=a
        out[group]=record
    return out

if __name__=='__main__':
    tic=time.monotonic()
    out={}
    for tag in CELLS:
        data=json.loads((OUT/(tag+'.json')).read_text())['rows']
        for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
            v=analyze(tag,data,z,j)
            out[tag+'-'+h]=v
            if h=='B':
                for k,r in v.items():
                    print(tag,k,r['keys'],r['n'],*[round(r[x]['choice'],3) for x in ('train','held')],round(r['held']['diff'],3))
    (OUT/'balance.json').write_text(json.dumps(dict(seconds=time.monotonic()-tic,rows=out),indent=1)+'\n')
