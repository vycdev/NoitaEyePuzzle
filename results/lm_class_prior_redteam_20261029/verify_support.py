import itertools,json,pathlib
from study import ROOT,OLD
from fields import selected
D=json.loads((ROOT/'generated'/'support_tight.json').read_text());total=0
for name,v in D.items():
 _,f=selected(OLD/(name+'.json'),{'truth'});rows=f['truth']; A=6 if name.startswith('case_212000') else 4
 assert v['zero_proved']; opens=[]
 for i in (1,2):
  lens=[]
  for j in range(9):
   if i==j:continue
   k=0
   while k<min(len(rows[i]),len(rows[j])) and rows[i][k]==rows[j][k]:k+=1
   lens.append(k)
  opens.append(max(lens))
 assert opens==v['opens']
 expected={(L,a,b) for L in (3,4) for a in range(opens[0]+1,len(rows[1])-4-L+1) for b in range(opens[1]+1,len(rows[2])-5-L+1)}
 assert {(x['length'],*x['starts']) for x in v['placements']}==expected
 for p in v['placements']:
  L=p['length'];a,b=p['starts']; assert len(p['failures'])==A**L
  for motif,witness in zip(itertools.product(range(A),repeat=L),p['failures']):
   assert witness
   ts=set()
   for i,t,actual,j,required in witness:
    assert i in (1,2) and actual==rows[i][t] and required==motif[j] and actual!=required
    st,off=(a,4) if i==1 else (b,5);assert t in (st+j,st+off+j);ts.add(t)
   assert len(ts)==1; t=next(iter(ts))
   assert not 2<=t<=6 or (len(witness)>1 and rows[1][t-1]!=rows[2][t-1])
   total+=1
print(json.dumps({'cases':len(D),'certified_assignments':total,'result':'PASS'}))
