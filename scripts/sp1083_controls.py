from sp1083_engine import *
_node=next(n for n in ast.parse((ROOT/'scripts/st1081_unknown.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='oracle')
exec(compile(ast.Module(body=[_node],type_ignores=[]),'pinned_exhaustive_oracle1083','exec'),globals())
def main():
 clock('stage1_controls_before');rows=[]
 for n in [7,8]:
  for arm in ['H27','C82']:
   A=2;rng=random.Random(1083000100+n*10+(arm=='C82'));vals=[v for v in range(1,n)if math.gcd(v,n)==1 and(arm=='C82'or v<=A)];hs=[rng.choice(vals)for _ in range(n)];sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A)for _ in range(24)]for _ in range(2)];w=dict(key=rng.randrange(n),naming=sig,c=[pow(v,-1,n)for v in hs]);ct=forward(w,pt,n);obj,call=run(ct,arm,f'reduced_{arm}_{n}',n=n,A=A,cap=120)
   with numerical_slot():expected,legal=oracle(ct,n,A,arm)
   actual={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected,(n,arm,obj['status'],len(actual),len(expected));rows.append(dict(n=n,arm=arm,classes=len(actual),all_namings=math.factorial(n),resets=n,table_choices=len(vals)**n,expanded_legal_keys=legal,exact_set_match=True,call=call))
 faults=[]
 for arm in ['H27','C82']:
  rng=random.Random(1083000200+(arm=='C82'));hs=[rng.randrange(1,28 if arm=='H27'else 83)for _ in range(83)];sig=list(range(83));rng.shuffle(sig);w=dict(key=rng.randrange(83),naming=sig,c=[pow(v,-1,83)for v in hs]);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=forward(w,pt);bad=[]
  for fault in [1,2,3]:
   out=[];s=w['key']
   for i,r in enumerate(pt):
    if fault!=2 or i==0:s=w['key']
    cy=[]
    for a in r:
     prev=s;s=(s+(a+1)*w['c'][s])%83;cy.append(sig[prev if fault==1 else s])
    if fault==3:cy[-1]=(cy[-1]+1)%83
    out.append(cy)
   bad.append(out!=ct)
  assert all(bad);p=G/'outputs'/f'roundtrip_{arm}.json';write(p,dict(witness=w,plaintext=pt,ciphertext=ct));faults.append(dict(arm=arm,three_faults_miss=bad,artifact=pin(p)))
 write(R/'REDUCED_CONTROLS1083.json',dict(rows=rows,faults=faults));clock('reduced_controls_complete');checkpoint('qualify outgoing stars against7and8label exact oracles')
if __name__=='__main__':main()
