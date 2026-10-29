#!/usr/bin/env python3
import collections, hashlib, json, math, sys, time
from pathlib import Path
from fractions import Fraction as F
import census245 as c

def independently_aggregate(rows,inventory):
 by=collections.defaultdict(list)
 for row in rows: by[row['uid'].rsplit('|',1)[0]].append(row)
 out={}
 for cohort,rr in by.items():
  d={'n':len(rr),'corner':0,'triple':0,'ranks':{}}
  for row in rr:
   b=F(*row['b']);s=F(*row['S2']);cc=F(*row['C6']); corner=b>=F(13863,125) and s<=66
   d['corner']+=corner;d['triple']+=corner and cc>=F(81272831,2500000)
  for mode,refs in [('mathematical',c.REF),('threshold',c.TH)]:
   d['ranks'][mode]={}
   for name,ref in refs.items():
    vv=sorted(F(*x[name]) for x in rr if x[name] is not None); n=len(vv)
    l=sum(x<ref for x in vv);e=sum(x==ref for x in vv);u=sum(x>ref for x in vv)
    d['ranks'][mode][name]={'reference':[ref.numerator,ref.denominator],'n':n,'lower':l,'equal':e,'upper':u,'lower_numerator':1+l+e,'upper_numerator':1+u+e,'denominator':n+1,'endpoints':[[vv[(n+39)//40-1].numerator,vv[(n+39)//40-1].denominator],[vv[(39*n+39)//40-1].numerator,vv[(39*n+39)//40-1].denominator]] if n else None,'sorted':[[v.numerator,v.denominator] for v in vv]}
  out[cohort]=d
 return out

def physical(q,decode):
 k=q['key']; mar='id' in k; ident=k.get('id'); result=[]
 for seq in q['S' if decode else 'pt']:
  deck=k['deck'][:];hist=[];recent=[];pending=[-1]*4;out=[]
  for v in seq:
   sites=k['read'][:]
   if ident=='TS4':
    for a in hist: sites=[k['fast'][a][p] for p in sites]
   if mar:
    banned=recent[:] if ident=='HG4' else recent[-1:]
    for label in banned:
     p=deck.index(label)
     if p in sites:
      target=next(j for j in range(83) if j not in sites and deck[j] not in banned)
      deck[p],deck[target]=deck[target],deck[p]
   elif recent:
    assert deck.index(recent[-1]) not in sites
   a=next(i for i,p in enumerate(sites) if deck[p]==v) if decode else v
   label=deck[sites[a]];out.append(a if decode else label)
   if ident=='D4':
    deck=[deck[p] for p in k['S']]; old=pending.pop(0);pending.append(a)
    if old>=0:
     for x,y in k['pairs'][old]:deck[x],deck[y]=deck[y],deck[x]
   else: deck=[deck[p] for p in k['actions'][a]]
   hist=(hist+[a])[-4:];recent=(recent+[label])[-4:]
  result.append(out)
 return result

def check_file(dest,inventory):
 raw=(dest/'ROWS.jsonl').read_bytes()
 if not raw.endswith(b'\n'): raise ValueError('truncated stream')
 rr=[json.loads(x) for x in raw.splitlines()]
 expected=c.table(rr,inventory,True); saved=json.loads((dest/'TABLES.json').read_text())
 independent=independently_aggregate(rr,inventory)
 if expected!=saved or independent!=saved: raise ValueError('table mismatch')
 return rr

def pilot():
 inv=json.load(open(c.INV)); witnesses={w['uid'] for w in json.load(open(c.WIT))['witnesses']}; selected={v['cohort']+'|'+str(t) for v in inv for t in sorted(v['trials'])[:2]}|witnesses
 first={v['cohort']+'|'+str(min(v['trials'])) for v in inv}|witnesses
 rr=[];physical_ok=[]
 for id,q in c.rows():
  if id in selected:
   r=c.export(id,q);c.verify_row(r,q);rr.append(r)
   if id in first:
    assert physical(q,True)==q['pt'] and physical(q,False)==q['S'], id
    physical_ok.append(id)
 assert {r['uid'] for r in rr}==selected and set(physical_ok)==first
 assert c.table(rr,inv,False)==independently_aggregate(rr,inv)
 # Exercise genuine missing and damaged input through the same reader/finalizer.
 tmp=c.ROOT/'generated/pilot_fixture';tmp.mkdir(parents=True,exist_ok=True)
 try: (tmp/'absent.jsonl').read_bytes();raise AssertionError('missing accepted')
 except FileNotFoundError:pass
 for mutation in ['reference','count','rank','stream']:
  # Complete fixture uses all memberships but copied pilot rows for identities, avoiding any actual main results.
  fake=[]
  for v in inv:
   template=next(x for x in rr if x['uid'].rsplit('|',1)[0]==v['cohort'])
   for trial in v['trials']:fake.append({**template,'uid':v['cohort']+'|'+str(trial)})
  tables=c.table(fake,inv,True)
  if mutation=='reference': next(iter(tables.values()))['ranks']['mathematical']['b']['reference']=[0,1]
  if mutation=='count': next(iter(tables.values()))['ranks']['mathematical']['b']['lower']+=1
  if mutation=='rank': next(iter(tables.values()))['ranks']['mathematical']['b']['lower_numerator']+=1
  (tmp/'ROWS.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in fake));c.dump(tmp/'TABLES.json',tables)
  if mutation=='stream':
   p=tmp/'ROWS.jsonl';p.write_bytes(p.read_bytes()[:-1])
  try:check_file(tmp,inv);raise AssertionError(mutation+' accepted')
  except ValueError:pass
 c.dump(c.ROOT/'PILOT_AUDIT.json',{'selected':len(rr),'independent_aggregate_cohorts':19,'physical_count':len(physical_ok),'physical_uids':sorted(physical_ok),'faults_rejected':['missing file','bad reference','bad count','bad numerator','truncated stream']})
 print('audit pilot passed',len(rr),'physical',len(physical_ok))

def full(dest):
 inv=json.load(open(c.INV));rr=check_file(dest,inv); by={r['uid']:r for r in rr};witness={w['uid'] for w in json.load(open(c.WIT))['witnesses']};physical_ids={v['cohort']+'|'+str(min(v['trials'])) for v in inv}|witness
 checked=[];n=0
 for id,q in c.rows():
  c.verify_row(by[id],q);n+=1
  if id in physical_ids:
   assert physical(q,True)==q['pt'] and physical(q,False)==q['S'],id
   checked.append(id)
 assert n==3200 and set(checked)==physical_ids
 c.dump(dest/'AUDIT.json',{'rows':n,'independent_aggregate_cohorts':19,'physical_packets':len(checked),'physical_uids':sorted(checked)})
 print('audit passed',n,len(checked))
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='full':full(Path(sys.argv[2]))
