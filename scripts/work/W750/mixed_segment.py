"""All three raw terminal ranks. Distinguish the old forced-only intervals."""
from regions import parameters,check,decode,simplest
from model import OUT,save
import json

if __name__=='__main__':
    samples=parameters()
    stats,runs,bounds,summary=check(samples,'_mixed')
    forced=json.loads((OUT/'regions.json').read_text())
    out={}
    for i,spans in runs.items():
        if i<240:
            continue
        regions=[]
        for l,h in spans:
            a,b=samples[l-l%2],samples[h+h%2]
            regions.append([str(a),str(b),l%2,h%2,str(simplest(a,b,l%2,h%2))])
        out[i]=regions
        print(i,regions)
    save('mixed_segment',dict(stats=stats,regions=out,peak={i:v[0] for i,v in summary.items() if i>=240}))
