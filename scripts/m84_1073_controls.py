"""Complete reduced source-word oracle and three sensitive full-size faults."""
from m84_1073_solver import *
from m84_1073_sources import makeplant
def brute(model,ct,n=5,a=2):
 words={len(row):list(itertools.product(range(a),repeat=len(row)))for row in ct};keys=[];texts=[];u,v=sizes(model,n)
 for key in itertools.product(range(u),range(v),range(n)):
  candidates=[]
  for row in ct:
   matches=[list(w)for w in words[len(row)]if physical(model,key,[w],n)[0]==row]
   if len(matches)!=1:break
   candidates.append(matches[0])
  else:keys.append(list(key));texts.append(candidates)
 return keys,texts
def main():
 clock('stage2_controls_before');pushed(R/'PROPOSALS1073.json');alloc=read(R/'SOURCES1073.json')['allocation'];rows=[]
 for m,model in enumerate(alloc):
  reduced=[]
  for i in range(4):
   rng=random.Random(1073100000+100*m+i);u,v=sizes(model,5);key=[rng.randrange(u),rng.randrange(v),rng.randrange(5)]
   plain=[[rng.randrange(2)for _ in range(length)]for length in [4,3]];ct=physical(model,key,plain,5)
   assert encode(model,key,plain,n=5,a=2)[0]==ct
   if i==3:ct[-1][-1]=(ct[-1][-1]+1)%5
   expect,texts=brute(model,ct);out,c=solve(model,ct,f'control_{model}_{i}',5,2,framed=False);check,ic=solve(model,ct,f'control_{model}_{i}_ind',5,2,framed=False,independent=True)
   assert out['keys']==check['keys']==expect,(model,i,'REDUCED_KEY_MISMATCH')
   assert not expect or out['plaintext']==texts[0]
   reduced.append(dict(case=i,complete_domain=domain(model,5),source_words_per_key=2**4+2**3,expected_keys=len(expect),complete_texts_hash=digest(texts),primary=c,independent=ic))
  rng=random.Random(1073110000+m);u,v=sizes(model);key=[rng.randrange(u),rng.randrange(v),rng.randrange(83)]
  pt,ct,source,facts=makeplant(model,key,alloc[model]['pilot'][0],1073120000+m)
  out,truth=solve(model,ct,f'control_{model}_full',key=key)
  assert out['keys']==[key]and out['plaintext']==pt and physical(model,key,pt)==ct
  badopen=copy.deepcopy(ct);badopen[1][0]=(badopen[1][0]+1)%83
  badframe=copy.deepcopy(ct);badframe[0]=badframe[0][1:]
  wrongkey=key.copy();wrongkey[0]=(key[0]+1)%u
  faults=[]
  for name,packet,k in [('wrong_opening',badopen,None),('wrong_framing',badframe,None),('wrong_key_part',ct,wrongkey)]:
   bad,call=solve(model,packet,f'fault_{model}_{name}',key=k);assert not bad['keys'],(model,name,'FAILED_CONTROL');faults.append(dict(name=name,caught=True,call=call))
  # Price the complete nominal domain on exposed synthetic prose only.
  full,price=solve(model,ct,f'price_{model}');ind,indprice=solve(model,ct,f'price_{model}_ind',independent=True)
  assert full['keys']==ind['keys']and key in full['keys']
  rows.append(dict(model=model,status='PASS',reduced=reduced,full_roundtrip=truth,characters=1027,faults=faults,source_facts=facts,full_price=price,independent_price=indprice,domain=domain(model),conservative_5packet_seconds=5*(max(price['wall_seconds'],.01)+max(indprice['wall_seconds'],.01))*2))
  clock('stage2_control_checkpoint',model=model,domain=domain(model),primary_seconds=price['wall_seconds'],independent_seconds=indprice['wall_seconds'])
 write(R/'CONTROLS1073.json',dict(status='PASS',models=rows,source_constructor=pin(ROOT/'scripts/m81_1054_model.py'),primary=pin(G/'engine'),independent=pin(G/'independent'),engineering='Exact full key-and-text sets; independent literal removed lists, forward source-word brute force, native inverse formula and separate native forward chart. Same executor.'))
 write(R/'PILOT_FREEZE1073.json',dict(models=list(alloc),before_generation=True,allocation={m:alloc[m]['pilot']for m in alloc},model=pin(ROOT/'scripts/m84_1073_model.py'),solver=pin(ROOT/'scripts/m84_1073_solver.py'),primary=pin(G/'engine'),independent=pin(G/'independent'),sources=pin(R/'SOURCES1073.json'),generator=pin(ROOT/'scripts/m84_1073_sources.py'),null=pin(ROOT/'scripts/m84_1073_nulls.py'),controls=pin(R/'CONTROLS1073.json'),seeds='1073200000+100*m+i source;1073210000+100*m+i key;1073220000+100*m+i null',plants=4,nulls=4,cap_seconds=120,selector='Lexicographically first complete key; score report-only.',success='>=3/4 owner-rule recoveries>=98%,legal ciphertext-equivalent residuals,exact all-body reencryption,unique plaintext requires exact;0readable nulls. Frozen facts require all83,pearson<=180,max<=35,mask49,36forks,lengths,no doubles and noncopied passage. A fact failure fails that plant, no redraw.',output_seal='All outputs for cohort pushed before any answer read for grading.'))
 clock('stage2_controls_complete',models=list(alloc),reduced_sets=4*len(alloc));checkpoint('exact controls and serial prices pass; freeze sealed pilots')
if __name__=='__main__':main()
