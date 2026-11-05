from st1081_unknown import *
def main():
 clock('stage2_controls_before');rows=[]
 for n in [7,8]:
  for arm in ['H27','C82']:
   A=2;rng=random.Random(1081000100+10*n+(arm=='C82'));vals=[v for v in range(1,n)if math.gcd(v,n)==1 and(arm=='C82'or v<=A)];hs=[rng.choice(vals)for _ in range(n)];cs=[pow(v,-1,n)for v in hs];sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A)for _ in range(24)]for _ in range(2)];w=dict(key=rng.randrange(n),naming=sig,c=cs);ct=forward(w,pt,n);obj,call=run(ct,arm,f'reduced_{arm}_{n}',cap=120,n=n,A=A);expected,legal=oracle(ct,n,A,arm);actual={tuple(map(tuple,v['text']))for v in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected,(n,arm,obj['status'],len(actual),len(expected));rows.append(dict(n=n,A=A,arm=arm,all_namings=math.factorial(n),all_tables=math.prod([len(vals)]*n),all_resets=n,bruteforce_legal_keys=legal,classes=len(expected),equal_complete_sets=True,call=call))
 faults=[]
 for arm in ['H27','C82']:
  rng=random.Random(1081000200+(arm=='C82'));hs=[rng.randrange(1,28 if arm=='H27' else 83)for _ in range(83)];cs=[pow(v,-1,83)for v in hs];sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(n)]for n in L];q=rng.randrange(83);w=dict(key=q,naming=sig,c=cs);ct=forward(w,pt);bad=[]
  # Supplied-key semantic faults: emit previous state; omit resets; change final label.
  for fault in [1,2,3]:
   out=[];s=q
   for bi,r in enumerate(pt):
    if fault!=2 or bi==0:s=q
    row=[]
    for a in r:
     if fault==1:row.append(sig[s]);s=(s+(a+1)*cs[s])%83
     else:s=(s+(a+1)*cs[s])%83;row.append(sig[s])
    if fault==3:row[-1]=(row[-1]+1)%83
    out.append(row)
   bad.append(out!=ct)
  assert all(bad);p=G/'outputs'/f'unknown_roundtrip_{arm}.json';write(p,dict(witness=w,plaintext=pt,ciphertext=ct));faults.append(dict(arm=arm,all3_miss=bad,artifact=pin(p)))
 write(R/'UNKNOWN_REDUCED_CONTROLS1081.json',dict(rows=rows,semantic_faults=faults));clock('stage2_reduced_controls_complete')
if __name__=='__main__':main()
