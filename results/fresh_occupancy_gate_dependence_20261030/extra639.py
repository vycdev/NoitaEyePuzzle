import json,pathlib,itertools,subprocess,time,hashlib
import run639 as R
M=R.M;D=R.D;G=R.G

def discover(S):
 def prefix(a,b):
  for i,(x,y) in enumerate(zip(a,b)):
   if x!=y:return i
  return min(len(a),len(b))
 cuts=[max((prefix(s,t) for t in S[:i]),default=0) for i,s in enumerate(S)];out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for delta in range(1-len(a),len(b)):
   begin=max(cuts[i],cuts[j]-delta,0,-delta);end=min(len(a),len(b)-delta)
   if end-begin<24:continue
   prior=-1
   for left in range(begin,end):
    f={};inv={};right=left
    while right<end:
     x,y=a[right],b[right+delta]
     if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):break
     f[x]=y;inv[y]=x;right+=1
    size=right-left
    if right!=prior and size>=24:
     eq=sum(a[k]==b[k+delta] for k in range(left,right));kinds=len(f)
     if eq*4<=size and size-kinds>=3:
      out.append(dict(i=i,j=j,start=left,end=right,other_start=left+delta,other_end=right+delta,offset=delta,length=size,strength=size-kinds,distinct=kinds,literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
    prior=right
 return out

def controls():
 M.clock('supplementary_controls_before')
 base=dict(passages=18,extras=13,max_offsets=4,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,lag_counts=[0]*64,opportunities=[36]*64)
 for k in ('passages','extras','closures','noncommuting','triangle_agreements'):
  z=dict(base);z[k]-=1;assert not M.predicate(z)['J'],k
  assert M.predicate(base)['J']
 for key,val in [('closure_status','UNKNOWN'),('triangle_failures',1)]:assert not M.predicate(dict(base,**{key:val}))['J']
 for val in (44,45,95,96):
  z=dict(base,lag_counts=[val]+[0]*63);assert M.predicate(z)['B']==(45<=val<=95)
 # Checker is supplied independently enumerated expected values and executes each mutant.
 def check(f,inputs,expected):return all(f(*x)==y for x,y in zip(inputs,expected))
 def reversed_early(h,o):return None if not o else 144*h>=6*o
 def reversed_late(h,o):return None if not o else 144*h<=8*o
 assert not check(reversed_early,[(5,144),(6,144),(7,144),(0,0)],[True,True,False,None])
 assert not check(reversed_late,[(7,144),(8,144),(9,144),(0,0)],[False,True,True,None])
 nine=json.loads((G/'nine_discovered.json').read_text());assert all(discover(x['S'])==x['H'] for x in nine)
 R.save('EXTRA_CONTROLS.json',dict(status='PASS',floors='all threshold equal and below, UNKNOWN and conflict',mutations='both reversed inequalities passed through expected-value checker and rejected',independent_nine_body_discovery=2,independent_discovery='naive maximal bijection search'))
 M.clock('supplementary_controls_checkpoint')
def repilot():
 M.clock('pilot_rerun_before');old=R.rows(G/'pilot/packets.jsonl');ts=R.ids(639000000,8);g=G/'pilot_rerun';start=time.monotonic();R.generate('pilot',ts,g);new=R.rows(g/'packets.jsonl');assert old==new
 rs=[R.score(q) for q in new];R.validate(new,rs);R.write_report(rs,g/'tables');assert (g/'tables/tables.json').read_bytes()==(G/'pilot/tables/tables.json').read_bytes()
 sel=[t for lang in ('en','fi') for t in [x for x in ts if (x%9<3)==(lang=='en')][:1]];audit=[q for q in new if q['trial'] in sel]
 for q in audit:assert discover(q['S'])==q['H']
 t=time.monotonic()-start;elapsed=M.clock('pilot_rerun_checkpoint');forecast=2*8*t+4*t/8+1200
 status='PASS' if forecast<=5400 and forecast<=7200-elapsed else 'BUDGET_STOP';R.save('PILOT_RERUN.json',dict(status=status,exact_packets=len(new),independent_discovery=len(audit),full_rerun_seconds=t,forecast_seconds=forecast,method='twice scaled full pilot rerun plus conservative half pilot for eight-block validation plus 1200 seconds'));assert status=='PASS'
def main_discovery():
 M.clock('independent_discovery_before');g=G/'main_regenerated';qs=R.rows(g/'packets.jsonl');start=time.monotonic()
 for q in qs:assert discover(q['S'])==q['H'],(q['trial'],q['id'])
 R.save('DISCOVERY_VALIDATION.json',dict(status='PASS',carriers=len(qs),seconds=time.monotonic()-start));M.clock('independent_discovery_checkpoint')
if __name__=='__main__':
 import sys
 {'controls':controls,'repilot':repilot,'discovery':main_discovery}[sys.argv[1]]()
