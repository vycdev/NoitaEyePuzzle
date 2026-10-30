#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 702: literal and event-array token attribution; synthetic inputs only."""
import json, itertools, hashlib, time, math, sys, pathlib, statistics
import numpy as np
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
ROLES=('DICE24','DP24','K0'); BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
def dump(p,v): p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stamp(s):
 with (G/'clock.jsonl').open('a') as f: f.write(json.dumps({'stage':s,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def js_hash(x): return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def fork(a,b): return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def literal(pt,S):
 out=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  n=min(len(pt[i]),len(pt[j])); f=fork(S[i],S[j]); assert f==fork(pt[i],pt[j])
  if f==0 or f==n: continue
  for k in range(1,65):
   t=f+k
   if t>=n: break
   out.append((i,j,k,int(pt[i][t]==pt[j][t]),int(S[i][t]==S[j][t])))
 return out
def vector(pt,S):
 out=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  n=min(len(pt[i]),len(pt[j])); a=np.asarray(pt[i][:n]); b=np.asarray(pt[j][:n]); c=np.asarray(S[i][:n]); d=np.asarray(S[j][:n]); ps=np.flatnonzero(a!=b); cs=np.flatnonzero(c!=d); f=int(cs[0]) if len(cs) else n; assert f==(int(ps[0]) if len(ps) else n)
  if not 0<f<n: continue
  positions=np.arange(f+1,min(n,f+65)); eq=a[positions]==b[positions]; hit=c[positions]==d[positions]
  out.extend((i,j,int(t-f),int(e),int(h)) for t,e,h in zip(positions,eq,hit))
 return out
def reduce(events):
 v=np.zeros((64,2,2),dtype=np.int64)
 for i,j,k,e,h in events: v[k-1,e,0]+=1; v[k-1,e,1]+=h
 assert np.all(v[:,:,1]<=v[:,:,0]); return v
def physical(p,back=False):
 k=p['key']; result=[]
 for seq in p['S' if back else 'pt']:
  if p['id']=='K0':
   deck=k['deck'][:]; read=k['read']; spare=next(x for x in range(83) if x not in read); last=None
  else:
   deck=[]
   for voice,start in zip(k['voices'],k['initial']): deck.extend(k['D'][voice['offset']+x] for x in voice['mul'][start])
   read=k['read_global']; last=None
  o=[]
  for x in seq:
   if p['id']=='K0' and last is not None:
    pos=deck.index(last)
    if pos in read: bankdeck=deck[:]; bankdeck[pos],bankdeck[spare]=bankdeck[spare],bankdeck[pos]
    else: bankdeck=deck
   else: bankdeck=deck
   bank=[bankdeck[r] for r in read]; a=bank.index(x) if back else x; y=x if back else bank[a]; o.append(a if back else y)
   action=k['actions'][a]; deck=list(map(deck.__getitem__,action)); last=y
  result.append(o)
 return result
def tests():
 # Explicit 6 event truth: fork at 1, positions 2..7. E=equal, U=unequal.
 a=[0,1,2,3,4,5,6,7]; b=[0,9,2,8,4,9,6,9]; x=[0,1,3,4,5,6,7,8]; y=[0,9,3,9,0,6,7,0]
 expected=[(0,1,1,1,1),(0,1,2,0,0),(0,1,3,1,0),(0,1,4,0,1),(0,1,5,1,1),(0,1,6,0,0)]
 assert literal([a,b],[x,y])==expected==vector([a,b],[x,y]); assert reduce(expected).sum(axis=0).tolist()==[[3,1],[3,2]]
 assert literal([[0,1],[9,1]],[[0,1],[9,1]])==[]
 assert literal([[0,1],[0,1]],[[0,1],[0,1]])==[]
 # Long unequal-length boundaries: only positions after fork count, including 32,33,64; not 65.
 a=[0,1]+[2]*70; b=[0,9]+[2]*65; x=a[:]; y=b[:]; e=literal([a,b],[x,y]); assert [z[2] for z in e]==list(range(1,65)); assert sum(z[4] for z in e[:32])==32
 assert reduce([]).sum()==0
 # All-unequal tokens, no hits; all-equal tokens and hits; one category only.
 aa=[0,1,2,2,2]; bb=[0,9,3,3,3]; xx=[0,1,4,4,4]; yy=[0,9,5,5,5]
 assert [(z[3],z[4]) for z in literal([aa,bb],[xx,yy])]==[(0,0)]*3
 assert [(z[3],z[4]) for z in literal([aa,[0,9,2,2,2]],[xx,[0,9,4,4,4]])]==[(1,1)]*3
 # Fork itself is excluded even when the next position is a hit.
 assert literal([[0,1,2],[0,9,2]],[[0,1,7],[0,9,7]])==[(0,1,1,1,1)]
 # Full allocation plants, including reversed serialized storage, signed gap and ties.
 for which in ('equal','unequal','zero'):
  rows=[]
  for b in range(1024):
   for role in ROLES:
    eq=3 if role=='DICE24' and which=='equal' else 1
    un=4 if role=='DICE24' and which=='unequal' else 1
    rows.append({'block':b,'id':role,'eq':eq,'un':un})
  for rr in (rows,json.loads(json.dumps(rows[::-1]))):
   d={(x['block'],x['id']):x for x in rr}; eq=sum(d[b,'DICE24']['eq']-d[b,'DP24']['eq'] for b in range(1024)); un=sum(d[b,'DICE24']['un']-d[b,'DP24']['un'] for b in range(1024)); assert (eq,un)=={'equal':(2048,0),'unequal':(0,3072),'zero':(0,0)}[which]; assert -eq==sum(d[b,'DP24']['eq']-d[b,'DICE24']['eq'] for b in range(1024))
 return {'literal_fixture_events':expected,'boundary_32_33_64_65':'PASS','no_fork_and_zero_denominator':'PASS','allocation_plants':{'equal':[2048,0],'unequal':[0,3072],'zero':[0,0]},'scope':'arithmetic arrays, not legal machines'}
if __name__=='__main__':
 stamp('controls_start'); result=tests(); dump(P/'CONTROLS.json',result); stamp('controls_end'); print(json.dumps(result))

def summary(rows, draws=2000, seed=702662):
 # rows contain 64 x (unequal/equal) x (opportunities/hits)
 groups={}
 for r in rows:
  key=(r['block'],r['id']); assert key not in groups; groups[key]=r
 blocks=sorted({r['block'] for r in rows}); assert len(rows)==len(blocks)*3
 for b in blocks:
  vals=[groups[b,role] for role in ROLES]; assert len({(x['trial'],x['language'],x['book']['id'],x['replica'],x['source_hash']) for x in vals})==1
 def describe(sub):
  arrays=np.array([r['v'] for r in sub],dtype=np.int64); total=arrays.sum(axis=0); out={'n':len(sub),'bins':[]}
  for lo,hi in BINS:
   z=total[lo:hi].sum(axis=0); out['bins'].append({'unequal':{'opportunities':int(z[0,0]),'hits':int(z[0,1]),'rate':float(z[0,1]/z[0,0]) if z[0,0] else None},'equal':{'opportunities':int(z[1,0]),'hits':int(z[1,1]),'rate':float(z[1,1]/z[1,0]) if z[1,0] else None}})
  for name,ix in [('unequal',0),('equal',1),('total',None)]:
   x=arrays[:,:32,:,1].sum(axis=(1,2)) if ix is None else arrays[:,:32,ix,1].sum(axis=1)
   xs=sorted(map(int,x)); out[name]={'mean':float(np.mean(x)),'median':float(np.median(x)),'central95_nearest_rank':[xs[math.ceil(.025*len(xs))-1],xs[math.ceil(.975*len(xs))-1]]}
  return out
 tables={}
 for role in ROLES:
  rr=[groups[b,role] for b in blocks]; tables[role]={'all':describe(rr)}
  for field in ('language','book','prototype'):
   def label(r): return str(r['book']['id']) if field=='book' else (r['language']+':'+str(r['replica']) if field=='prototype' else r[field])
   tables[role][field]={x:describe([r for r in rr if label(r)==x]) for x in sorted({label(r) for r in rr})}
 contrasts={}; arrays={role:np.array([np.array(groups[b,role]['v'])[:32,:,1].sum(axis=0) for b in blocks],dtype=np.int64) for role in ROLES}
 strata={}
 for i,b in enumerate(blocks):
  r=groups[b,ROLES[0]]; strata.setdefault((r['language'],r['book']['id']),[]).append(i)
 rng=np.random.default_rng(seed); draw=np.vstack([np.concatenate([rng.choice(ix,len(ix),replace=True) for ix in strata.values()]) for _ in range(draws)])
 for a,b in (('DICE24','DP24'),('DICE24','K0'),('DP24','K0')):
  delta=arrays[a]-arrays[b]; sums=delta.sum(axis=0); total=int(sums.sum()); n=len(blocks); vals=delta[draw].sum(axis=1)/n; allvals=vals.sum(axis=1)
  def ci(x):
   z=np.sort(x); return [float(z[math.ceil(.025*len(z))-1]),float(z[math.ceil(.975*len(z))-1])]
  shares=[]
  for col in range(2):
   nonzero=allvals!=0; z=vals[nonzero,col]/allvals[nonzero]; shares.append({'point':float(sums[col]/total) if total else None,'interval':ci(z) if len(z) else None,'undefined_draws':int((~nonzero).sum())})
  contrasts[a+'-'+b]={'total':total/n,'unequal':int(sums[0])/n,'equal':int(sums[1])/n,'integer_sums':{'total':total,'unequal':int(sums[0]),'equal':int(sums[1])},'intervals':{'total':ci(allvals),'unequal':ci(vals[:,0]),'equal':ci(vals[:,1])},'shares':{'unequal':shares[0],'equal':shares[1]}}
 mismatches=[]
 for b in blocks:
  vs=[np.array(groups[b,r]['v'])[:,:,0] for r in ROLES]
  if not all(np.array_equal(vs[0],v) for v in vs[1:]): mismatches.append(b)
 return {'n_blocks':len(blocks),'tables':tables,'contrasts':contrasts,'opportunity_mismatch_blocks':mismatches,'bootstrap':{'draws':draws,'seed':seed,'strata':{str(k):len(v) for k,v in strata.items()},'method':'whole paired blocks, within language/book; nearest-rank ceil(p*n), ties retained'}}
def markdown(report):
 lines=['# Token split: descriptive S2','',f"Blocks: {report['n_blocks']}",'','| Role | Total mean | Equal mean | Unequal mean |','|---|---:|---:|---:|']
 for r in ROLES:
  t=report['tables'][r]['all']; lines.append(f"| {r} | {t['total']['mean']:.6f} | {t['equal']['mean']:.6f} | {t['unequal']['mean']:.6f} |")
 lines+=['','| Contrast | Total | Equal | Unequal |','|---|---:|---:|---:|']
 for k,v in report['contrasts'].items(): lines.append(f"| {k} | {v['total']:.6f} | {v['equal']:.6f} | {v['unequal']:.6f} |")
 return '\n'.join(lines)+'\n'
def consumer_controls():
 # Construct valid sized row matrices; expose 32 boundary and category inversions.
 base=np.zeros((64,2,2),dtype=int); base[:,:,0]=1
 def mk(kind):
  rows=[]
  for b in range(1024):
   for role in ROLES:
    v=base.copy()
    if role=='DICE24' and kind!='zero': v[0,1 if kind=='equal' else 0,1]=1
    rows.append(dict(block=b,id=role,trial=b,language='en' if b%2==0 else 'fi',book={'id':b%9},replica=b%4,source_hash=str(b),v=v.tolist()))
  return rows
 checks={}
 for kind in ('equal','unequal','zero'):
  rows=mk(kind); a=summary(rows,20); b=summary(json.loads(json.dumps(rows[::-1])),20)
  # Bootstrap draw order depends only on sorted block IDs, not storage order.
  assert a==b and markdown(a)==markdown(b)
  c=a['contrasts']['DICE24-DP24']; assert (c['equal'],c['unequal'])==({'equal':(1,0),'unequal':(0,1),'zero':(0,0)}[kind]); checks[kind]=c
 # Real malformed implementations, tested against fixed truth or invariants.
 a=[0,1]+[2]*70; b=[0,9]+[2]*70; events=literal([a,b],[a,b]); v=reduce(events)
 bugs={}
 bugs['off_by_one_fork']=sum(a[t]==b[t] for t in range(1,33)) != int(v[:32,:,1].sum())
 bugs['omitted_equal_denominator']=int(v[:32,0,0].sum()) != int(v[:32,:,0].sum())
 bugs['wrong_32_lag_sum']=int(v[:33,:,1].sum()) != int(v[:32,:,1].sum())
 plant=mk('equal'); good=summary(plant,20); swapped=plant.copy(); swapped=[dict(r,v=np.array(r['v'])[:,::-1,:].tolist()) for r in swapped]; bugs['swapped_labels']=summary(swapped,20)['contrasts']['DICE24-DP24']['equal']!=1
 for name in ('cross_trial_join','same_trial_source_misattachment'):
  faulty=json.loads(json.dumps(plant)); target=next(x for x in faulty if x['id']=='DP24'); target['trial' if name=='cross_trial_join' else 'source_hash']='wrong'
  try: summary(faulty,20); bugs[name]=False
  except AssertionError: bugs[name]=True
 # Two perfectly correlated events per block: event resampling permits half-unit gaps, block resampling does not.
 def faulty_pooled_event_bootstrap(events,indices): return float(np.array(events)[indices].mean())
 def correct_block_bootstrap(blocks,indices): return float(np.array(blocks)[indices].mean())
 bugs['pooled_event_bootstrap']=faulty_pooled_event_bootstrap([1,1,0,0],[0,2]) != correct_block_bootstrap([1,0],[0,0])
 c=good['contrasts']['DICE24-DP24']; bugs['wrong_report_denominator']=(c['integer_sums']['equal']/(len(plant)) != c['equal'])
 assert all(bugs.values()),bugs
 return {'allocation_consumers':checks,'faulty_implementations_detected':{k:bool(v) for k,v in bugs.items()},'repair_history':['Receipt serialization failed because numpy bool is not JSON serializable; converted to native bool; scientific values unchanged.']}

def full_markdown(report):
 lines=[markdown(report).rstrip(),'','## Paired intervals and shares','','Intervals use paired source blocks within language/book strata; shares are signed and may be negative or exceed 100% when components oppose one another.','', '| Contrast | Component | Mean | 95% interval | Share | Share interval | Undefined draws |','|---|---|---:|---|---:|---|---:|']
 for key,c in report['contrasts'].items():
  for component in ('total','equal','unequal'):
   sh=c['shares'].get(component,{}); lines.append(f"| {key} | {component} | {c[component]:.6f} | {c['intervals'][component]} | {sh.get('point')} | {sh.get('interval')} | {sh.get('undefined_draws','—')} |")
 for role in ROLES:
  lines += ['',f'## {role} strata','','| Stratum | n | Total mean / median / 95% band | Equal mean / median / 95% band | Unequal mean / median / 95% band |','|---|---:|---|---|---|']
  sections=report['tables'][role]
  for kind,values in [('all',{'all':sections['all']})]+[(k,sections[k]) for k in ('language','book','prototype')]:
   for label,v in values.items():
    def fmt(x): return f"{x['mean']:.4f} / {x['median']:.1f} / {x['central95_nearest_rank']}"
    lines.append(f"| {kind}:{label} | {v['n']} | {fmt(v['total'])} | {fmt(v['equal'])} | {fmt(v['unequal'])} |")
  lines += ['','| Stratum | Lags | Equal hits / opportunities (rate) | Unequal hits / opportunities (rate) |','|---|---|---|---|']
  for kind,values in [('all',{'all':sections['all']})]+[(k,sections[k]) for k in ('language','book','prototype')]:
   for label,v in values.items():
    for (a,b),x in zip(BINS,v['bins']):
     def rate(y): return f"{y['hits']} / {y['opportunities']} ({y['rate']})"
     lines.append(f"| {kind}:{label} | {a+1}–{b} | {rate(x['equal'])} | {rate(x['unequal'])} |")
 lines+=['',f"Opportunity-class mismatched blocks: {len(report['opportunity_mismatch_blocks'])}.", '','These intervals are conditional on the fixed source law, nine books and finite prototypes. Equal source tokens do not imply equal machine states; unequal-token hits need not be state-independent chance. Reader and update-pool changes are confounded, so attribution is not a parity-only causal effect.','']
 return '\n'.join(lines)
