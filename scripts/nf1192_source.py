"""Fresh finite public-window source, shared plaintext geometry; no decoder filter."""
from nf1192_common import *
physical_encode=encode
text0=(ROOT/'scripts/m101_1175_source.py').read_text();text0=text0[text0.index('class NatCap'):text0.index("if __name__=='__main__':")]
a=text0.index('        for b, row in enumerate(cc):\n            emit = []');b=text0.index('\n        def gac',a);text0=text0[:a]+text0[b:]
@lru_cache(None)
def windows(book,length):
 text=(G/f'books/PG{book}.txt').read_text()[:16000];out={}
 for t in range(len(text)-length+1):out.setdefault(tuple(ABC.index(c) for c in text[t:t+length]),t)
 return tuple(out),out
_M=_SIG=_H=None
def encode(name,key,pt):return physical_encode(_M,pt,_SIG,_H)
def independent_encode(name,key,pt):return replay(_M,pt,_SIG,_H)
def measures(ct):return {}
def checks(m):return {'unconditioned_dynamic':True}
exec(compile(text0,str(ROOT/'scripts/m101_1175_source.py'),'exec'),globals())
def plant(name,seed,book,tag,K=2):
 global _M,_SIG,_H
 _M=host(name)|dict(K=K);rng=random.Random(seed);_SIG=list(range(83));rng.shuffle(_SIG);_H=[rng.randrange(K) for _ in range(27)];ap=G/f'answers/{tag}.json';p2=G/f'answers/{tag}_replay.json'
 r=construct(name,book,dict(h=_H),seed,60,str(ap));assert r['verdict']=='WITNESS',r;r2=construct(name,book,dict(h=_H),seed,60,str(p2));assert r2['verdict']=='WITNESS';x=read(ap);assert x['plaintext']==read(p2)['plaintext'] and x['windows']==read(p2)['windows']
 x.update(model=_M,sigma=_SIG,h=_H,source='Same inherited finite4..7public windows and shared plaintext opening/copy/inequality geometry; no ciphertextstructure or decoderoutcome filter.',seed_replayed=True);write(ap,x);ip=G/f'inputs/packet_{tag}.json';write(ip,dict(ct=x['ciphertext']));return dict(answer=pin(ap),input=pin(ip),seed=seed,book=book,source_seconds=r['seconds']+r2['seconds'])
if __name__=='__main__':write(sys.argv[2],plant(**read(sys.argv[1])))
