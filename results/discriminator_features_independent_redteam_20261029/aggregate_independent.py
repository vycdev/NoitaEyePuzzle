"""Aggregate sealed synthetic vectors without importing producer code or metadata."""
import json, math, sys
from pathlib import Path
from fractions import Fraction

root=Path(__file__).resolve().parent
names=json.loads((root/'DEFINITION_FREEZE.json').read_text())['names']
def val(x):
    return float(Fraction(*x)) if isinstance(x,list) else float(x)
def aggregate(path):
    blocks=[[{'n':0,'sum':0.,'min':math.inf,'max':-math.inf} for _ in names] for _ in range(10)]
    opportunities=[{'pairs':0,'context':0,'context_empty':0,'ratio_undefined':0,'triple0_empty':0,'triple1_empty':0,'induced_windows':0} for _ in range(10)]
    packets=windows=0
    with open(path) as f:
        for line in f:
            row=json.loads(line)['payload']['original'];packets+=1;windows+=len(row['windows'])
            for j,view in enumerate(row['views']):
                for i,x in enumerate(view['values']):
                    x=val(x);a=blocks[j][i];a['n']+=1;a['sum']+=x;a['min']=min(a['min'],x);a['max']=max(a['max'],x)
                z=opportunities[j];s=view['sufficient'];z['pairs']+=sum(s['P']['lag_opportunities']);z['context']+=s['S']['context'][0];z['context_empty']+=not s['S']['context'][0];z['ratio_undefined']+=view['values'][174]==0
                z['triple0_empty']+=not s['T']['triples'][0];z['triple1_empty']+=not s['T']['triples'][1]
                z['induced_windows']+=sum(j-1 not in w[:2] for w in row['windows'])
    for view in blocks:
        for a in view:
            a['mean']=a.pop('sum')/a['n'] if a['n'] else 0
    return {'packets':packets,'views':packets*10,'renamed_views':packets*10,'features':names,'detector_windows':windows,'by_view':blocks,'opportunities':opportunities}

if __name__=='__main__':
    result=aggregate(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');print(json.dumps({'packets':result['packets'],'views':result['views'],'features':len(names),'detector_windows':result['detector_windows']}))
