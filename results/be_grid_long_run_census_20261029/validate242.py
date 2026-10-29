import json,itertools,collections,hashlib,time
from pathlib import Path
P=Path('results/be_grid_long_run_census_20261029');G=P/'generated'/'completion';S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/be_rate_length_map_20261029/generated/main.jsonl')
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def brute(S):
 cuts=[max([lcp(S[i],S[j]) for j in range(i)]+[0]) for i in range(9)];H=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j]
  for delta in range(1-len(a),len(b)):
   begin=max(cuts[i],cuts[j]-delta,0,-delta);end=min(len(a),len(b)-delta);prev=-1
   if end-begin<24:continue
   for left in range(begin,end-23):
    f={};g={};eq=0;right=left
    while right<end:
     x,y=a[right],b[right+delta]
     if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
     f[x]=y;g[y]=x;eq+=x==y;right+=1
    length=right-left
    if right!=prev and length>=24 and eq*4<=length and length-len(f)>=3:H.append((i,j,left,right,left+delta,right+delta,delta,length,length-len(f),len(f),eq,tuple(sorted(f.items()))))
    prev=right
 return H
def canon(h):return (h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'],h['offset'],h['length'],h['strength'],h['distinct'],h['literal_equalities'],tuple(tuple(x) for x in h['arrows']))
raw=load(S); census=load(G/'main_census.jsonl')[:-1]; det=load(G/'main_detector.jsonl')[:-1]; summary=json.loads((P/'COMPLETION_MAIN_SUMMARY.json').read_text());assert len(raw)==len(census)==len(det)==544
base={r['trial']:r for r in raw if r['id']=='T0'}
for r in raw:
 if r['id']=='cell' and r['p']==0:assert r['pt']==base[r['trial']]['pt'] and r['S']==base[r['trial']]['S']
for q in summary:
 subset=[i for i,x in enumerate(census) if (x['identity'][1]=='T0' if q['cell']==['T0'] else x['identity'][1]=='cell' and x['identity'][2:]==q['cell'])]
 assert len(subset)==q['n']==32
 assert dict(collections.Counter(census[i]['language'] for i in subset))==q['languages']=={'en':16,'fi':16}
 assert dict(collections.Counter(str(census[i]['book']['id']) for i in subset))==q['books']
 for k in ('any13','whole13','mask','fixed_mask','fixed_d24'):assert sum(census[i][k] for i in subset)==q[k]
 assert sum(det[i]['max_offsets']>=4 for i in subset)==q['offset_hit']
# Frozen selector: first twelve groups in saved ordering, one cyclically selected nonzero cell each.
trials=list(base)[:12];selected=[]
for k,t in enumerate(trials):
 p=(.25,.5,1)[k%3];L=(1,3,6,12)[(k//3)%4];idx=next(i for i,r in enumerate(raw) if r['trial']==t and r['id']=='cell' and r['p']==p and r['L']==L);selected.append(idx)
for idx in selected:
 a=brute(raw[idx]['S']);b=[canon(h) for h in det[idx]['H']];assert sorted(a)==sorted(b),(raw[idx]['trial'],len(a),len(b))
print(json.dumps({'rows':544,'p0_duplicates':128,'summary_groups':len(summary),'full_detector_enumerations':12,'selector':'first 12 saved groups, p cycling .25/.5/1 and L cycling 1/3/6/12 in blocks of three; frozen before replay','selected':[[raw[i]['trial'],raw[i]['language'],raw[i]['p'],raw[i]['L']] for i in selected],'status':'PASS'},indent=2))
