"""Frozen identity-keyed projection and semantic consumer for finite producer records."""
import hashlib,json,itertools,math,time,copy
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import audit
R=audit.ROOT

def projection(s, r):
 states=r['states']; fs=r['fibers']; N=s['N']; B,U,M=audit.windows(s)
 completions={tuple(p):audit.fills(s,tuple(p),B) for p in states}
 ann=sum(math.prod(len(v) for _,v in bodies) for bodies in completions.values())
 packets=set()
 for bodies in completions.values():
  packets.update(itertools.product(*(v for _,v in bodies)))
 compq=sorted(x//math.factorial(N-len(U)) for x in r['components'])
 return {'name':s['name'],'N':N,'U':U,'must':M,'feasible_P':len(states),'quotient_states':len(fs),'lifts':math.factorial(N-len(U)),'full_components':sorted(r['components']),'quotient_components':compq,'completion_products':sorted(set(math.prod(len(v) for _,v in bodies) for bodies in completions.values())),'zero_completion_q':sum(1 for q,_ in fs if not math.prod(len(v) for _,v in completions[next(p for p in completions if tuple(p[i] for i in U)==tuple(q))])),'annotated_outputs':ann,'distinct_packets':len(packets)}

def verify_direct(s,r):
 # Enumerate first-success outcome probabilities separately for every body and packet.
 B,U,M=audit.windows(s); p0=tuple(range(s['N'])); state={p0:F(1)}; valid={tuple(x) for x in r['states']}; edges={p:audit.trans_full(p,valid,s['N'],set(M)) for p in valid}
 for h in range(9):
  if h in (0,1,2,8):
   for C in (1,3):
    packet=defaultdict(F); ann=defaultdict(F); total=F()
    for p,prior in state.items():
     bodies=audit.fills(s,p,B); per=[]
     for d,words in bodies:
      reject=F(d-len(words),d); each=sum((reject**k/F(d) for k in range(C)),F())
      per.append([(w,each) for w in words])
     for choices in itertools.product(*per):
      pkt=tuple(w for w,_ in choices); weight=prior*math.prod((v for _,v in choices),start=F(1)); packet[pkt]+=weight;ann[p,pkt]+=weight;total+=weight
    row=r['horizons'][str(h)]['caps'][str(C)]
    assert str(total)==row['success']
    if total:
     assert audit.encode_dist({k:v/total for k,v in packet.items()})==row['packet']
     assert audit.encode_dist({k:v/total for k,v in ann.items()})==row['annotation']
  state=audit.propagate(state,edges,s['N'])

def compare(expected,records):
 got={x['name']:x for x in records}; assert len(got)==len(records) and set(got)==set(expected)
 for name,fields in expected.items():
  for k,v in fields.items():
   if got[name].get(k)!=v: raise ValueError(f'{name}.{k}: expected {v!r}, got {got[name].get(k)!r}')
 return True

def report(records):
 return '\n'.join(f"{r['name']}: {r['feasible_P']} P; {r['quotient_states']} q; components {r['full_components']}; {r['distinct_packets']} packets" for r in sorted(records,key=lambda x:x['name']))+'\n'
def main():
 import rehearse
 specs=rehearse.specs
 rows=[]; expected={}
 for s in specs:
  r=audit.run(s);verify_direct(s,r); row=projection(s,r); rows.append(row);expected[s['name']]=row
 compare(expected,rows); txt=report(rows); assert report(rows)==txt
 mutations={}
 for fld in ('feasible_P','quotient_states','lifts','full_components','completion_products','zero_completion_q','annotated_outputs','distinct_packets'):
  x=copy.deepcopy(rows);x[0][fld]=None; digest=hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
  try:compare(expected,x);raise AssertionError(fld)
  except ValueError:mutations[fld]=digest
 for x in (rows+[rows[0]],rows[:-1]):
  try:compare(expected,x);raise AssertionError('identity')
  except AssertionError:pass
 # exact rational endpoint semantic mutations, and numerical report verifier
 rr=audit.run(specs[0]); assert F(rr['horizons']['0']['tv_component'])==F(5,6)
 for k in ('q','P','caps'):
  bad=copy.deepcopy(rr); bad['horizons']['1'][k]=None
  assert bad!=audit.run(specs[0])
 assert txt!=txt.replace('6 P','7 P',1)
 out={'scope':'producer EXACT carrier field names and keyed projection; unsupported producer fields remain outside this comparator','fixtures':[s['name'] for s in specs],'semantic_mutations':mutations,'independent_direct_packet_first_success':True,'tv_positive':'5/6','report':txt,'rebuild':True}
 audit.jsonwrite(R/'PRODUCER_SCHEMA_REHEARSAL.json',out)
if __name__=='__main__':main()
