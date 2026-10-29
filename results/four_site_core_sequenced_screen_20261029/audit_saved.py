"""Diagnostic only: authenticated saved counters, no new random draws."""
import hashlib,json,math,sys,datetime
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
sys.path.insert(0,str(P));sys.path.insert(0,str(ROOT/'scripts'))
import independent as V, onset as O, marathon8b_card_20261029 as C
L4=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029');OLD=ROOT/'results/four_site_core_screen_20261029'
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def authenticate(p,manifest):
 e=next(x for x in json.loads(manifest.read_text())['files'] if Path(x['path']).name==p.name);a=pin(p);assert a['bytes']==e['bytes'] and a['sha256']==e['sha256'];return a
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def legacy(S):
 rows=[];historical=[]
 for i,a in enumerate(S):
  for j in range(i+1,len(S)):
   b=S[j];n=min(len(a),len(b));d=next((k for k in range(n) if a[k]!=b[k]),n)
   if d<n:
    end=min(n,d+25);historical.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=sum(a[t]==b[t] for t in range(d,end))))
   if 0<d<n:
    end=min(n,d+33);ds=[t-d for t in range(d+1,end) if a[t]==b[t]];rows.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(ds),distances=ds))
 kept=[r for r in rows if (r['i'],r['j'])!=(0,1)]
 return dict(S2=sum(r['count'] for r in rows) if rows else None,drop_E1W1=sum(r['count'] for r in kept) if kept else None,historical25=sum(r['count'] for r in historical),opportunities25=sum(r['end']-r['start'] for r in historical),rows=rows,historical_rows=historical,opportunities32=sum(r['end']-r['start'] for r in rows),drop_opportunities32=sum(r['end']-r['start'] for r in kept))
def same(a,b):
 if isinstance(a,float) or isinstance(b,float):return a is not None and b is not None and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=1e-9
 return a==b
files=[L4/'generated/pilot_packets.jsonl',L4/'generated/pilot_scores.jsonl',OLD/'generated/precheck_packets.jsonl',OLD/'generated/main_packets.jsonl'];pins=[authenticate(p,L4/'GENERATED_MANIFEST.json' if p in files[:2] else OLD/'GENERATED_MANIFEST.json') for p in files]
a=load(files[0])[:16];scores=load(files[1])[:16];dev=load(files[2]);main=load(files[3]);selected=[q for c in ('C0','C1','C2') for q in [x for x in main if x['id']==c][:2]]
assert len(a)==len(scores)==16 and len(dev)==len(selected)==6
opens=[24,24,24,5,9,5,20,20,20]
for q in a+dev+selected:
 assert V.decode(q)==q['pt']; v=V.measure(q,opens); l=legacy(q['S'])
 for k,x in l.items():assert same(x,q['values'][k]),(q['id'],q['trial'],k)
 for k in ('b','C6'):assert same(v[k],q['values'][k]),(q['trial'],k)
 if 'core' in q['key']:
  key=q['key']; K=key['core'];rs=key['read'];assert len(set(K))==len(K) and (not K or len(K)==4)
  assert all(sorted(u)==list(range(83)) and all(u[r]!=rs[a] for r in rs) for a,u in enumerate(key['actions']))
  assert all(all(u[p]==K[(i+1)%4] for i,p in enumerate(K)) and all((p in K)==(v in K) for p,v in enumerate(u)) for u in key['actions'])
  assert all(q['S'][m][t]==key['deck'][K[(K.index(rs[x])+t)%4]] for m,row in enumerate(q['pt']) for t,x in enumerate(row) if rs[x] in K)
for q,s in zip(a,scores):
 v=V.measure(q,opens);o=O.recount(q['S']);card=C.score(q)[0]
 for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8'):assert same(v[k],s[k]),(q['trial'],k)
 assert same(o['P8'],s['P8'])
 for k,x in card.items():assert k in s and same(x,s[k]),(q['trial'],k)
 for k in ('id','trial','language','book','source_hash','base_source_hash','key_hash'):assert q[k]==s[k]
 corner=v['b']>=110.9041095890411 and v['S2']<=66;triple=corner and v['C6']>=32.5091324;onset=triple and v['E8'] is not None and v['E8']<=.227
 assert (corner,triple,onset)==(s['corner'],s['triple'],s['onset_corner'])
assert O.recount([[0],[1]])['E8'] is None and O.recount([[0],[1]])['P8'] is None
assert legacy([[0],[0]])['S2'] is None
wrong=legacy(a[0]['S']);wrong['historical25']+=1;assert wrong['historical25']!=a[0]['values']['historical25']
out=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PARTIAL_DIAGNOSTIC_ONLY',inputs=pins,saved124=16,development136=6,main136=6,checks=['physical scatter decode','all legacy rows and counters','independent scalars','P8 and conjunctions for saved124','saved card score fields','core action and clock emissions','empty return denominators','wrong counter control'],limitations=['No full seed reproduction or all-field independent source/key reconstruction','No detector independence audit','No D66 fixtures or saved TB3 profile validation','No complete frozen checking contract or runtime dependency pin before replay']);(P/'PARTIAL_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
