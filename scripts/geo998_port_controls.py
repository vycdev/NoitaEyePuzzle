from geo998_port_search import *
def main():
 clock('A30_controls_before');rows=[]
 for j,p in enumerate(FAMILIES):
  rng=random.Random(998500000+j);ws=words(p,30);char=0;tiny=[];mutants=[]
  for i in range(1000):
   w=rng.choice(ws);q=rng.sample(range(83),83);pt=[[rng.randrange(30)for _ in range(rng.randrange(1,31))]for _ in range(1+i%3)]
   ct=encode(p,w,q,pt);assert physical(p,w,q,pt)==ct;assert decode(p,w,q,ct)==pt;char+=sum(map(len,pt))
  for i in range(4):
   os=rng.sample(orders(),3);ww=rng.sample(ws,min(8,len(ws)));w=ww[0];q=os[1]['q'];pt=[[rng.randrange(30)for _ in range(20)]for _ in range(2)];ct=physical(p,w,q,pt)
   if i%2:ct[-1][-1]=rng.randrange(83)
   expected={};hist=collections.Counter()
   for o in os:
    for word in ww:
     text,d=decode(p,word,o['q'],ct,return_depth=True);hist[d]+=1
     if text is not None:expected[o['id'],tuple(word)]=text
   hits,s=solve(f'control30_{p}_{i}',p,ct,os,ww,cap=30);assert{(z['order'],tuple(z['w'])):z['text']for z in hits}==expected;assert s['depth_histogram']=={str(d):v for d,v in hist.items()};tiny.append(s)
   ct=physical(p,w,q,pt)
   for y in range(83):
    bad=[b[:]for b in ct];bad[-1][-1]=y;text,d=decode(p,w,q,bad,return_depth=True)
    if text is None and d==39:break
   assert text is None and d==39
   hits,s=solve(f'mutant30_{p}_{i}',p,bad,[os[1]],[w],cap=30);assert not hits and s['max_legal_depth']==39;mutants.append(s)
  rows.append(dict(prior=p,roundtrips=1000,characters=char,reduced_sets=4,mutants=4,status='PASS',calls=tiny+mutants));print(p,'A30PASS',flush=True)
 write(R/'CONTROLS_A30998.json',dict(status='PASS',rows=rows,roundtrips=5000,reader_chart='floor83a/30;30distinct sites;83cards;A1slopeoffset law retainsmod15;bank size30,complement53.'))
 clock('A30_controls_checkpoint')
if __name__=='__main__':main()
