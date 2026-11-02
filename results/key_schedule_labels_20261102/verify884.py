"""Independent final recount from serialized observations and recovered labels."""
from common884 import *
def second_decode(ct,k):
 n=k['N'];r={p:a for a,p in enumerate(k['read'])};result=[]
 for tape in ct:
  loc=[None]*n
  for site,face in enumerate(k['D']):loc[face]=site
  out=[]
  for t,face in enumerate(tape):
   site=loc[face]
   if site not in r:raise ValueError('outside bank')
   shift=0
   for h in range(max(0,t-3),t):shift+=out[h]+1
   letter=(r[site]-shift)%k['A'];out.append(letter)
   for c in range(n):loc[c]=(loc[c]+n-1)%n
   if t>=3:
    table=dict((p,p)for p in range(n))
    for x,y in k['swaps'][out[t-3]]:table[x]=y;table[y]=x
    loc=[table[loc[c]]for c in range(n)]
  result.append(out)
 return result
def check_b():
 from partb884 import recovered,PH,decide
 clock('b_recount_before');curve=read(D/'B_CURVE.json');checked=[];unlocks={};firstfail={}
 for kind in ('GIBBS','PLAIN'):
  unlocks[kind]=0;firstfail[kind]=None
  levels=sorted({r['L']for r in curve['rows']if r['kind']==kind})
  for ell in levels:
   rr=[r for r in curve['rows']if r['kind']==kind and r['L']==ell];assert len(rr)==4
   passes=0
   for row in rr:
    p=read(G/'b_inputs'/(row['id']+'.json'));z=read(G/'b_outputs'/(row['id']+'.json'));a=read(G/'b_plants'/(row['plant_id']+'.json'))
    assert pin(G/'b_inputs'/(row['id']+'.json'))==row['input_pin'];assert pin(G/'b_outputs'/(row['id']+'.json'))==row['output_pin']
    pairs=[(b,t)for b,v in enumerate(z['plaintext'])for t in range(len(v))];right=sum(z['plaintext'][b][t]==a['pt'][b][t]for b,t in pairs)
    assert right==row['correct'];assert sum(map(len,z['plaintext']))==row['deepest']
    within=z['seconds']<=300
    success=z['status']=='SAT'and right>=.98*1027 and row['reencrypt']and within
    assert success==row['pass_case'],('budget/success disagreement',row['id'])
    passes+=success
   row=rr[0];p=read(G/'b_inputs'/(row['id']+'.json'));z=read(G/'b_outputs'/(row['id']+'.json'));a=read(G/'b_plants'/(row['plant_id']+'.json'))
   if row['complete']:
    k=recovered(p,z);assert second_decode(p['cipher'],k)==z['plaintext'];assert[PH.encrypt(k,b)for b in z['plaintext']]==p['cipher']
   checked.append(dict(id=row['id'],L=ell,kind=kind,complete=row['complete'],recounted_characters=row['correct'],deepest=row['deepest'],decoder='second face-location-array decoder'if row['complete']else'partial trace count only; no complete witness to decode'))
   if passes>=3:unlocks[kind]=ell
   else:firstfail[kind]=ell;assert ell==levels[-1];break
 assert unlocks==curve['unlocks'];label=decide(unlocks,controls=read(D/'B_CONTROLS.json')['passed'],complete=curve['complete']);assert label==curve['label']
 wrong=read(D/'B_WRONG_TABLES.json');refuted=sum(r['status']=='UNSAT'and r['seconds']<=30 for r in wrong['rows']);assert refuted==wrong['refuted']
 write(D/'B_RECOUNT.json',dict(passed=True,checked=checked,unlocks=unlocks,first_fail=firstfail,label=label,wrong_refuted=refuted,wrong_n=len(wrong['rows'])))
 checkpoint('b_recount_complete',label=label,unlocks=unlocks,cases=len(checked))
if __name__=='__main__':check_b()
