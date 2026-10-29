import collections,json,hashlib,statistics,math
from pathlib import Path
from atlas import Atlas
from measure import direct,stream
from pipeline import finalize
from structure import lcp
p=Path(__file__).parent;g=p/'generated';P=[json.loads(x) for x in (g/'fresh_packets.jsonl').read_text().splitlines()];S=[json.loads(x) for x in (g/'fresh_scores.jsonl').read_text().splitlines()];src=[json.loads(x) for x in (g/'fresh_source.jsonl').read_text().splitlines()];selection=json.loads((p/'SELECTOR.json').read_text());assert len(P)==len(S)==192
finalize(S,192);index={q['trial']:q for q in src};witnesses=characters=0
for q,r in zip(P,S):
 assert (q['trial'],q['model'],q['control'])==(r['trial'],r['model'],r['control']);base=index[q['trial']]; assert q['pt']==base['pt']
 k=q['key']
 if q['model']=='TB3':
  for plaintext,ct in zip(q['pt'],q['S']):
   loc=[0]*83
   for site,label in enumerate(k['deck']):loc[label]=site
   out=[];dec=[]
   for a,c in zip(plaintext,ct):
    assert loc[c] in k['read'];decoded=k['read'].index(loc[c]);dec.append(decoded);out.append(loc.index(k['read'][a]));u=k['actions'][a];inv=[0]*83
    assert sorted(u)==list(range(83))
    for i,x in enumerate(u):inv[x]=i
    loc=[inv[x] for x in loc]
   assert out==ct and dec==plaintext
 else:
  e=Atlas(k)
  for plaintext,ct in zip(q['pt'],q['S']):assert e.scatter(plaintext)==ct and e.scatter(ct,True)==plaintext
 d=direct(q['S']);assert d==r['scalars'] and all(d[k]==v for k,v in stream(q['S']).items())
 for i in range(9):
  for j in range(i+1,9):assert lcp(q['pt'][i],q['pt'][j])==lcp(q['S'][i],q['S'][j])
 for h in r['H']:
  f=dict(h['arrows']);assert len(f)==len(set(f.values()))
  assert all(f[x]==y for x,y in zip(q['S'][h['i']][h['start']:h['end']],q['S'][h['j']][h['other_start']:h['other_end']]));witnesses+=1
 # All common source spans >=8; after three decoded letters, one fixed bijection.
 for i in range(9):
  for j in range(i+1,9):
   a,b=q['pt'][i],q['pt'][j];positions=collections.defaultdict(list)
   for y in range(len(b)-7):positions[tuple(b[y:y+8])].append(y)
   for x in range(len(a)-7):
    for y in positions.get(tuple(a[x:x+8]),[]):
     if x and y and a[x-1]==b[y-1]:continue
     size=8
     while x+size<len(a) and y+size<len(b) and a[x+size]==b[y+size]:size+=1
     f={};rev={};burn=0 if q['model']=='TB3' else 3
     for u,v in zip(q['S'][i][x+burn:x+size],q['S'][j][y+burn:y+size]):assert f.setdefault(u,v)==v and rev.setdefault(v,u)==u
     characters+=max(0,size-burn)
selected=set(selection['verification_groups']);subp=[q for q in P if q['trial'] in selected];subs=[q for q in S if q['trial'] in selected]
(g/'verification_packets.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in subp));(g/'verification_scores.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in subs))

def dist(xs):
 vals=sorted(x for x in xs if x is not None);n=len(vals)
 return {'n':n,'missing':len(xs)-n,'median':statistics.median(vals) if vals else None,'central95':[vals[math.ceil(.025*n)-1],vals[math.ceil(.975*n)-1]] if n else None}
summary={}
for model in ('TB3','AC3','DC3'):
 for ctl in (False,True):
  rows=[x for x in S if x['model']==model and x['control']==ctl]; assert len(rows)==32
  summary[model+('_control' if ctl else '')]={'scalars':{k:dist([x['scalars'][k] for x in rows]) for k in ('b','C6','S2','E8')},'floors':{k:sum(x['structure']['hits'][k] for x in rows) for k in rows[0]['structure']['hits']},'unknown_closures':sum(x['structure']['closure_status']=='UNKNOWN' for x in rows),'triangle_vetoes':sum(x['structure']['triangle_failures']>0 for x in rows)}
by={(s['trial'],s['model'],s['control']):s for s in S}; paired={}
for model in ('AC3','DC3'):
 for ctl in (False,True):
  diffs=[]
  for t in selection['groups']:
   b=by[t,'TB3',ctl]['scalars']['E8'];a=by[t,model,ctl]['scalars']['E8'];diffs.append(None if a is None or b is None else b-a)
  vals=[x for x in diffs if x is not None]
  paired[model+('_control' if ctl else '')]={'mean':statistics.mean(vals) if vals else None,'median':statistics.median(vals) if vals else None,'positive':sum(x>1e-12 for x in vals),'negative':sum(x< -1e-12 for x in vals),'ties':sum(abs(x)<=1e-12 for x in vals),'missing':len(diffs)-len(vals)}
(p/'SUMMARY.json').write_text(json.dumps({'groups':32,'packets':192,'language_counts':selection['language_counts'],'books':sorted({q['book']['id'] for q in src}),'summary':summary,'paired_E8':paired,'map_witnesses':witnesses,'copied_post_burn_characters':characters,'physical_and_scalar_rechecks':192,'verification_groups':selection['verification_groups']},indent=2)+'\n')
print(json.dumps({'status':'PASS','packets':len(P),'map_witnesses':witnesses,'copied_characters':characters}))
