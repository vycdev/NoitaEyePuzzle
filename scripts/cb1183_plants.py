"""Fresh synthetic puzzle packet generation; answers separated from solver input."""
from cb1183_common import *
from cb1183_sources import source_packet
from cb1183_tmodels import key_draw,independent_encode
from cb1183_reference import encrypt,public_charts

def generate(seed):
 pt,prov=source_packet('EN',seed);key=key_draw('TOFFOLI19',seed);sigma=list(range(83));random.Random(seed^0x11830000).shuffle(sigma)
 ct=encrypt(pt,key,sigma,public_charts());assert [[sigma[g]for g in row]for row in independent_encode('TOFFOLI19',key,pt)]==ct
 answer=dict(seed=seed,plaintext=pt,key=key,sigma=sigma,ciphertext=ct,provenance=prov)
 return ct,answer

def matched_null(ct,seed):
 rng=random.Random(seed);out=[list(r)for r in ct]
 for b,row in enumerate(ct):
  chunks=[row[s:s+4]for s in range(49,len(row),4)];rng.shuffle(chunks);out[b][49:]=sum(chunks,[])
 assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(ct,out))
 changes=sum(x!=y for a,b in zip(ct,out)for x,y in zip(a,b));assert changes>=30
 return out,dict(seed=seed,changes=changes,law='Independent four-cell block shuffle after49 in each body; lengths, histogram, exact49-cell relation preserved. Source law does not impose no-adjacent-repeat condition; null law does not add it.')
if __name__=='__main__':
 seed=int(sys.argv[1]);ct,a=generate(seed);write(G/f'answers/plant_{seed}.json',a);write(G/f'inputs/plant_{seed}.json',dict(ct=ct,seed=seed))
 ns=int(sys.argv[2]);nu,cert=matched_null(ct,ns);write(G/f'inputs/null_{ns}.json',dict(ct=nu,seed=ns,certificate=cert))
