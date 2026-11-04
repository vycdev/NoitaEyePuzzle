from geo998_search import *
def main():
 clock('stage1_controls_before');out=[]
 for j,p in enumerate(FAMILIES):
  rng=random.Random(998000000+j);ws=words(p);char=0
  for i in range(1000):
   w=rng.choice(ws);q=rng.choice(orders())['q']if i<10 else rng.sample(range(83),83)
   pt=[[rng.randrange(27)for _ in range(rng.randrange(1,31))]for _ in range(1+i%3)]
   ct=encode(p,w,q,pt);assert ct==physical(p,w,q,pt);assert decode(p,w,q,ct)==pt;char+=sum(map(len,pt))
  tiny=[];mutants=[]
  for i in range(4):
   os=rng.sample(orders(),3);ww=rng.sample(ws,min(8,len(ws)));q=os[1]['q'];w=ww[len(ww)//2]
   pt=[[rng.randrange(27)for _ in range(20)]for _ in range(2)];ct=physical(p,w,q,pt)
   if i%2:ct[1][-1]=rng.randrange(83)
   expected={}
   hist=collections.Counter()
   for o in os:
    for word in ww:
     text,d=decode(p,word,o['q'],ct,return_depth=True);hist[d]+=1
     if text is not None:expected[o['id'],tuple(word)]=text
   hits,s=solve(f'control_{p}_{i}',p,ct,os,ww,cap=30)
   actual={(x['order'],tuple(x['w'])):x['text']for x in hits};assert actual==expected
   assert s['depth_histogram']=={str(d):n for d,n in hist.items()}
   tiny.append(dict(call=s['name'],domain=s['domain'],keys=len(hits),exact_complete_set=True,depth_histogram_agrees=True))
   ct=physical(p,w,q,pt)
   bad=None
   for y in range(83):
    z=[b[:]for b in ct];z[-1][-1]=y
    text,d=decode(p,w,q,z,return_depth=True)
    if text is None and d==39:bad=z;break
   assert bad is not None
   hits,s=solve(f'mutant_{p}_{i}',p,bad,[os[1]],[w],cap=30);assert not hits and s['max_legal_depth']==39
   mutants.append(dict(call=s['name'],last_symbol_rejected=True,legal_depth=39))
  row=dict(prior=p,roundtrips=1000,characters=char,reduced_complete_sets=tiny,last_symbol_mutants=mutants,status='PASS');out.append(row);print(p,'controls PASS',flush=True)
 write(R/'CONTROLS998.json',dict(status='PASS',rows=out,physical='Separate991physical encrypter; CL separate984physical equations. Native search receives ciphertext only.',roundtrips=5000,small_domain_calls=20,last_symbol_faults=20,procedural_separation='Separate code and input-only subprocess, same executor; no OS or human blindness claimed.'))
 clock('stage1_controls_checkpoint')
if __name__=='__main__':main()
