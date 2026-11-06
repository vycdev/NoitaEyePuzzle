"""Independent exhaustive hidden-key controls and frozen zero-bit replays."""
from wd1121_sources import *
def allkeys(call):
 return {(w['hidden'],w['key'],tuple(w['naming'])):w['text'] for w in (json.loads(line) for line in (ROOT/call['all_keys']['path']).read_text().splitlines())}
def brute(m,ct,books,n=5,switch=3):
 out={}
 for h,D in enumerate(books):
  for sig in itertools.permutations(range(n)):
   for q in range(n):
    # A separate forward walk tries every letter at each clock.
    pt=[];ok=True
    for b,row in enumerate(ct):
     state=q;plain=[]
     for t,g in enumerate(row):
      opts=[]
      for a,d in enumerate(D):
       target=state
       for _ in range(d):target=(target+1)%n
       if sig[target if t<switch else chart(m,b,n)[target]]==g:opts.append((a,target))
      if len(opts)!=1:ok=False;break
      a,state=opts[0];plain.append(a)
     if not ok:break
     pt.append(plain)
    if ok:out[h,q,tuple(sig)]=pt
 return out

def main():
 clock('stage2_before');assert (R/'SOUNDNESS1121.md').exists();esc=read(R/'ESCAPE1121.json');assert esc['status']=='COMPLETE'
 build_support();language();rows=[];full=[];faults=[];replays=[]
 try:
  models=read(R/'PINS1121.json')['models']
  for i in range(12):
   m=models[i%len(models)];fam=FAMS[i%len(FAMS)];seed=1121100000+100*i;rng=random.Random(seed);n=5;A=2;sw=3;books=catalogue(m,fam,n,A);cnt=min(16,len(books));h=rng.randrange(cnt);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in [9,10,11]];ct=encode_d(m,q,pt,sig,books[h],n,sw)
   want=brute(m,ct,books[:cnt],n,sw);obj,call=solve_wide(m,fam,cnt,ct,f'reduced{i}',n,A,sw,cap=30)
   got=allkeys(call);assert obj['status']=='COMPLETE' and got==want and obj['accepted_keys']==len(want),(i,len(got),len(want))
   data=G/f'controls/reduced{i}.json';write(data,dict(model=m,family=fam,count=cnt,seed=seed,n=n,A=A,switch=sw,hidden=h,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   rows.append(dict(i=i,status='PASS',model=m,family=fam,count=cnt,keys=len(want),all_permutations=math.factorial(n),all_resets=n,sets_equal=True,artifact=pin(data),call=call));print('CONTROL_REDUCED',i,len(want),flush=True)
  for i,(m,fam) in enumerate([('CUBIC','ADD'),('BITREVERSE','AFFINE'),('CUBIC_JUMP','BANK'),('BITREVERSE_JUMP','SCALE')]):
   seed=1121110000+100*i;rng=random.Random(seed);books=catalogue(m,fam);h=rng.randrange(16);D=books[h];q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=encode_d(m,q,pt,sig,D)
   assert physical_literal_d(m,q,pt,sig,D)==ct and decode_d(m,q,ct,sig,D)==pt
   obj,call=solve_wide(m,fam,16,ct,f'full{i}',cap=30);got=allkeys(call)
   assert obj['status']=='COMPLETE' and got.get((h,q,tuple(sig)))==pt
   data=G/f'controls/full{i}.json';write(data,dict(model=m,family=fam,seed=seed,count=16,hidden=h,D=D,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   full.append(dict(i=i,status='PASS',model=m,family=fam,characters=1027,supplied_key_exact=True,true_key_retained=True,artifact=pin(data),call=call))
   bad=copy.deepcopy(ct);b=i;t=7+i;bad[b][t+1]=bad[b][t];proof=dict(body=b,clocks=[t,t+1],same_identity_chart=t+1<49,all_hidden_nonzero=all(all(d for d in z) for z in books[:16]),injective_naming=True)
   assert all(v for k,v in proof.items() if k not in ['body','clocks']);fo,fc=solve_wide(m,fam,16,bad,f'fault{i}',cap=30);assert fo['status']=='COMPLETE' and fo['accepted_keys']==0
   data=G/f'controls/fault{i}.json';write(data,dict(model=m,family=fam,count=16,ciphertext=bad,premise=proof));faults.append(dict(i=i,status='PASS',premise=proof,artifact=pin(data),call=fc));clock('stage2_full_control',i=i,seconds=call['seconds'])
  prior=read(ROOT/'results/m91whole_1117_20261106/CONTROLS1117.json')['rows'][:4]
  for i,r in enumerate(prior):
   pp=r['full']['artifact']['path'];src=locate(pp);data=read(src);m=r['model'];expected=r['full']['native']['accepted_keys'];ct=data['ciphertext'];dest=G/f'controls/replay1117_{i}.json';write(dest,data)
   obj,call=solve_wide(m,'ADD',1,ct,f'zero_replay{i}',cap=30);assert obj['status']=='COMPLETE' and obj['accepted_keys']==expected
   replays.append(dict(i=i,model=m,expected=expected,actual=obj['accepted_keys'],artifact=pin(dest),call=call))
  write(R/'CONTROLS1121.json',dict(status='PASS',reduced_comparisons=len(rows),full_supplied_key=len(full),proven_faults=len(faults),zero_bit_replays=len(replays),rows=rows,full=full,faults=faults,replays=replays,Eye_reads=0,build_repairs=['Shell python alias absent; all scripts invoked with the suppliedvenvabsolute path. No scientific result changed.']))
 except Exception as e:
  write(R/'CONTROLS1121.json',dict(status='FAILED_CONTROL',error=repr(e),rows=rows,full=full,faults=faults,replays=replays,Eye_reads=0));raise
 clock('stage2_complete',reduced=len(rows),full=len(full),faults=len(faults),replays=len(replays));checkpoint('stage2 sound widened census controls and zero-bit replays')
if __name__=='__main__':main()
