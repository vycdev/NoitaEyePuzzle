"""Inherited exact finite-window source propagation, without clock-dependent filters.

The shared plaintext geometry and public4..7window grammar are unchanged.
Dynamic-clock ciphertext structure is measured, not silently conditioned away.
"""
from lp1180_model import *
text0=(ROOT/'scripts/m101_1175_source.py').read_text();text0=text0[text0.index('class NatCap'):text0.index("if __name__=='__main__':")]
a=text0.index('        for b, row in enumerate(cc):\n            emit = []');b=text0.index('\n        def gac',a);text0=text0[:a]+text0[b:]
@lru_cache(None)
def windows(book,length):
 text=(G/f'books/PG{book}.txt').read_text()[:16000];out={}
 for t in range(len(text)-length+1):out.setdefault(tuple(ABC.index(c) for c in text[t:t+length]),t)
 return tuple(out),out
B=tuple(pow(a+1,5,83) for a in range(27));_CFG=None
def encode0(name,key,pt):return encode(_CFG,key,list(range(83)),pt)
def independent_encode(name,key,pt):return replay(_CFG,key,list(range(83)),pt)
def measures(ct):return {}
def checks(m):return {'unconditioned_dynamic_clock':True}
# Execute the inherited source routine only, avoiding legacy import writes.
# Bind its encoder name separately from the model module's encoder.
model_encode=encode
encode=encode0
exec(compile(text0,str(ROOT/'scripts/m101_1175_source.py'),'exec'),globals())
def encode0(name,key,pt):return model_encode(_CFG,key,list(range(83)),pt)
encode=encode0

def plant(cfg,seed,book,tag):
 global _CFG
 _CFG=cfg;key=draw(seed,cfg);sig=naming_draw(seed);base=G/f'answers/source_{tag}.json';rr=construct('PROUHET13',book,key,seed,90,str(base));assert rr['verdict']=='WITNESS',rr
 x=read(base);pp=G/f'answers/source_replay_{tag}.json';rr2=construct('PROUHET13',book,key,seed,90,str(pp));assert rr2['verdict']=='WITNESS';assert x['plaintext']==read(pp)['plaintext'] and x['windows']==read(pp)['windows']
 pt=x['plaintext'];ct=model_encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));metrics=dict(labels=len(c),doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()),forks=sum(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
 x.update(config=cfg,key=key,sigma=sig,ciphertext=ct,seed=seed,book=book,metrics=metrics,source='Inherited exact public4..7window GAC; plaintext opening/copy/neq geometry retained. No outputstructure or decoderoutcome conditioning.');ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,x);write(ip,dict(ct=ct));return dict(answer=pin(ap),input=pin(ip),seed=seed,book=book,metrics=metrics,seed_replayed=True)
if __name__=='__main__':write(sys.argv[2],plant(**read(sys.argv[1])))
