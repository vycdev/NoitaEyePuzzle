#!/usr/bin/env python3
import collections, json, sys, hashlib
from pathlib import Path
import instrument
P=Path(__file__).resolve().parent
G=P.parent/'generated'/'continuation'

def build(rows, n):
    if len(rows)!=21*n: raise ValueError('record count')
    seen=set(); table={}; paired=collections.defaultdict(dict)
    for x in rows:
        key=(x['rep'],x['lang'],x['cell'],x['reader'])
        if key in seen: raise ValueError('duplicate')
        seen.add(key)
        if not 0<=x['rep']<n or x['lang']!=x['rep']%2 or x['cell'] not in ['k0','k1','k2','k3','k4','fixed2','free_text'] or x['reader'] not in ['K0','LF3','LF4']: raise ValueError('identity')
        raw={k:v for k,v in x.items() if k!='sha256'}
        if hashlib.sha256(json.dumps(raw,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()!=x['sha256']: raise ValueError('hash')
        if len(x['x'])!=49 or len(x['y'])!=49 or ''.join('1' if a==b else '0' for a,b in zip(x['x'],x['y']))!=x['bits']: raise ValueError('semantic equality')
        m=instrument.count(x['bits']); z=instrument.independent(x['bits'])
        if m!=z: raise ValueError('counter mismatch')
        k=(x['lang'],x['cell'],x['reader']);q=table.setdefault(k,{'n':0,'mask':0,'any13':0,'return13':0,'spectrum':{}});q['n']+=1
        for f in ['mask','any13','return13']:q[f]+=int(m[f])
        for b in m['bursts']:q['spectrum'][str(b)]=q['spectrum'].get(str(b),0)+1
        if x['cell'] in ['k1','k2','k3','k4']: paired[(x['rep'],x['reader'])][x['cell']]=m['bursts'].count(4)
    return {'cells':[dict(lang=k[0],cell=k[1],reader=k[2],**v) for k,v in sorted(table.items())], 'paired':[[i,sum(paired[(i,'LF4')].values())-sum(paired[(i,'LF3')].values())] for i in range(n)]}

def load(path): return [json.loads(s) for s in path.read_text().splitlines()]
def main():
    name,n=sys.argv[1],int(sys.argv[2]);p=G/f'{name}.jsonl'; rows=load(p); out=build(rows,n);data=json.dumps(out,sort_keys=True,indent=2)+'\n';(P/f'{name.upper()}_TABLE.json').write_text(data);print(hashlib.sha256(data.encode()).hexdigest())
if __name__=='__main__':main()
