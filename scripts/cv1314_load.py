"""Load COPYVAL window groups for a puzzle solver with whole-window retraction.

Example: python -B scripts/cv1314_load.py [--drop 0 3]
The returned tie_set/classes always reflect the remaining windows. Costs apply
once per dropped window, never once per tie. No cipher key or naming is fitted.
"""
import argparse
import json
from pathlib import Path

DEFAULT=Path(__file__).resolve().parents[1]/'results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json'

def load(path=DEFAULT,dropped_windows=()):
    h=json.loads(Path(path).read_text());dropped=set(map(int,dropped_windows));allids={w['window_id'] for w in h['windows']}
    if not dropped<=allids:raise ValueError('Unknown window IDs: '+str(sorted(dropped-allids)))
    lens=h['lengths'];offset=[sum(lens[:b]) for b in range(len(lens))];parent=list(range(sum(lens)))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(a,b):
        x,y=find(offset[a[0]]+a[1]),find(offset[b[0]]+b[1]);parent[max(x,y)]=min(x,y)
    windows=[w for w in h['windows'] if w['window_id'] not in dropped]
    direct=h['background']+[t for w in windows for t in w['ties']]
    for a,b in direct:join(a,b)
    groups={}
    for b,n in enumerate(lens):
        for t in range(n):groups.setdefault(find(offset[b]+t),[]).append([b,t])
    classes=list(groups.values());ties=[[g[0],c] for g in classes for c in g[1:]]
    return dict(classes=classes,tie_set=ties,windows=windows,background=h['background'],
        dropped_windows=sorted(dropped),retraction_cost=sum(w['retraction_cost'] for w in h['windows'] if w['window_id'] in dropped),
        independent_copy_ties=sum(lens)-len(classes)-h['background_rank'],free_classes=len(classes),
        status=h['status'],rule=h['rule'],coordinates=h['coordinates'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--path',type=Path,default=DEFAULT);p.add_argument('--drop',nargs='*',type=int,default=[]);a=p.parse_args()
    result=load(a.path,a.drop)
    print(json.dumps({k:v for k,v in result.items() if k not in ('classes','tie_set','windows','background')},indent=2))
