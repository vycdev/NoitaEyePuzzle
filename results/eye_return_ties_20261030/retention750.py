from common750 import *
I=load(OLD/'INPUT.json');ES=[tuple(e) for e in I['edges']]
def retained(planted,detected,fringe=(),n=1027):
 u=UF(n)
 for a,b in planted:u.join(a,b)
 truth=[g for g in u.groups() if len(g)>1];at={p:i for i,g in enumerate(truth) for p in g};D=UF(n)
 for a,b in detected:D.join(a,b)
 comps=[g for g in D.groups() if len(g)>1];dc={p:i for i,g in enumerate(comps) for p in g};truepos=set();strict=loose=splits=0
 for g in truth:
  counts=collections.Counter(dc[p] for p in g if p in dc);strict+=max(counts.values(),default=0)==len(g);loose+=max(counts.values(),default=0)>=2;splits+=len({D.root(p) for p in g})>1
  for p in g:
   if p in dc and counts[dc[p]]>=2:truepos.add(p)
 fpos=set(p for e in fringe for p in e);j=collections.Counter();merges=0
 for g in comps:
  merges+=len({at[p] for p in g if p in at})>1
  j['true' if any(p in truepos for p in g) else 'fringe_only' if set(g)&fpos else 'accidental']+=1
 nc=len(truth);R=sum(map(len,comps));pc=sum(map(len,truth))
 return dict(strict=strict/nc,loose=loose/nc,position_recall=len(truepos)/pc,precision_R=len(truepos)/R if R else 0,strict_classes=strict,loose_classes=loose,true_positions=len(truepos),planted_positions=pc,R=R,J=len(comps),M=R-len(comps),merged_components=merges,split_classes=splits,J_true=j['true'],J_fringe_only=j['fringe_only'],J_accidental=j['accidental'])
def classify(H):
 detected=set();fringe=set();counts=collections.Counter()
 U=graph(ES)
 for h in H:
  aligned=[p for p in I['passages'] if (h['i'],h['j'],h['offset'])==(p['i'],p['j'],p['offset']) and max(h['start'],p['start'])<min(h['end'],p['end'])]
  for t in range(h['start'],h['end']):
   e=(OFF[h['i']]+t,OFF[h['j']]+t+h['offset']);detected.add(e)
   if U.root(e[0])==U.root(e[1]):continue
   if aligned:fringe.add(e)
 for a,b in detected:counts['true' if U.root(a)==U.root(b) else 'fringe' if (a,b) in fringe else 'accidental']+=1
 return detected,fringe,dict(counts)
def main():
 clock('stage0_before');t0=time.monotonic()
 expected=dict(strict=1.,loose=1.,position_recall=1.,precision_R=.5,strict_classes=2,loose_classes=2,true_positions=4,planted_positions=4,R=8,J=3,M=5,merged_components=1,split_classes=0,J_true=1,J_fringe_only=1,J_accidental=1)
 save('RETENTION_EXPECTED.json',dict(description='Two planted pairs merged by an accidental edge, one fringe-only pair, one accidental pair',expected=expected))
 z=retained([(0,4),(1,5)],[(0,4),(1,5),(4,1),(2,6),(8,9)],[(2,6)],10);assert z==expected,(z,expected)
 rows=[];stored={(r['trial'],r['id']):r for r in stream(OLD/'generated/screen/rows.jsonl') if r['s']==0 and r['placement']=='PROPORTIONAL'}
 with (G/'retention_rows.jsonl').open('w') as f:
  for p in stream(OLD/'generated/screen/packets.jsonl'):
   if p['s'] or p['placement']!='PROPORTIONAL':continue
   es,fr,ct=classify(p['H']);z=retained(ES,es,fr);r=stored[p['trial'],p['id']];assert [z[k] for k in ('R','J','M')]==[r[k] for k in ('R','J','M')]
   z.update(trial=p['trial'],machine=p['machine'],language=p['language'],book=p['book']['book'],edges=ct);rows.append(z);f.write(json.dumps(z)+'\n')
 by={m:sorted([r for r in rows if r['machine']==m],key=lambda r:r['trial']) for m in MACHINES};assert all(len(v)==64 for v in by.values());out={}
 for m,v in by.items():
  tags=[(r['language'],r['book']) for r in v];s={k:boot([r[k] for r in v],tags) for k in v[0] if isinstance(v[0][k],(float,int)) and k!='trial'}
  s['paired_strict_vs_K0']=boot([r['strict']-k['strict'] for r,k in zip(v,by['K0'])],tags);s['paired_J_vs_K0']=boot([r['J']-k['J'] for r,k in zip(v,by['K0'])],tags);out[m]=s
 label='RETENTION_TRUE' if out['R_6_3']['strict']['median']>=.9 and out['R_6_3']['paired_strict_vs_K0']['median']>=-.05 else 'RETENTION_PARTIAL'
 save('RETENTION.json',dict(label=label,groups=out,fixture='PASS',n=64,planted_R=363,planted_J=111,stored_RJM_equal_rows=len(rows),definitions=dict(strict='All members of a planted class in one detected component',loose='At least two members of a planted class in one detected component',true_position='Planted node in detected component with a member of its own planted class',fringe='Nontrue alignment edge in a detected window overlapping a planted window with same pair/offset; includes its extension',accidental='All remaining detected edges',J='true if component has planted partner, else fringe-only if any fringe position, else accidental'),seconds=time.monotonic()-t0,packets=pin(OLD/'generated/screen/packets.jsonl')))
 clock('stage0_checkpoint');print(label);print({m:out[m]['strict'] for m in MACHINES})
if __name__=='__main__':main()
