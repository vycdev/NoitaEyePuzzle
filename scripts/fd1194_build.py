"""Synthetic fixture creator: export ciphertext/allowed cribs separately."""
from fd1194_model import *
from fd1194_sources import source_packet

def spec(m,ct,pt,rung):
 cr=[[a if (rung=='NH24'and t<24)or(rung=='C12'and t<12)or(rung=='G12'and b<3 and t<12)else-1 for t,a in enumerate(row)]for b,row in enumerate(pt)]
 return dict(model=m,ct=ct,**(dict(crib=cr)if rung!='R'else{}))

def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert all(collections.Counter(r)==collections.Counter(s)and r[:49]==s[:49]for r,s in zip(ct,out));assert ct!=out
 return out

def build(phase,names,rungs,cases,with_nulls):
 seedbase={'dev':1194100000,'fresh':1194200000,'gate':1194400000,'tail':1194500000}[phase];nullbase={'dev':1194150000,'fresh':1194250000,'gate':1194450000,'tail':1194550000}[phase]
 catalog={m['name']:m for m in designs()};rows=[]
 for hi,name in enumerate(names):
  m=catalog[name]
  for i in range(cases):
   seed=seedbase+hi*10+i;keyseed=seedbase+50+hi*10+i;lang='EN'if i%2==0 else'FI';pt,prov=source_packet(lang,seed);key=draw(m,keyseed);ct=encode(m,key,pt);assert independent(m,key,pt)==ct
   tag=f'{phase}_{name}_{i}';ap=G/f'answers/{tag}.json';assert not ap.exists();write(ap,dict(model=m,key=key,plaintext=pt,ct=ct,provenance=prov,source_seed=seed,key_seed=keyseed,language=lang));nr=null(ct,nullbase+hi*10+i)if with_nulls else None
   for rung in rungs:
    ip=G/f'inputs/packet_{tag}_{rung}.json';assert not ip.exists();write(ip,spec(m,ct,pt,rung));rows.append(dict(name=name,case=i,kind='plant',rung=rung,input=pin(ip),answer=pin(ap)))
    if with_nulls:
     np=G/f'inputs/packet_{tag}_{rung}_null.json';assert not np.exists();write(np,spec(m,nr,pt,rung));rows.append(dict(name=name,case=i,kind='null',rung=rung,input=pin(np),parent=pin(ap),null_seed=nullbase+hi*10+i))
 write(R/f'{phase.upper()}_INPUT_SEAL1194.json',dict(rows=rows,procedural_blinding='Fixture creator writes answers and ciphertext exports. Evaluator does not open answer files until all outputs in a batch are sealed. Same executor, no OS-enforced independent evaluator.'))

if __name__=='__main__':
 x=read(sys.argv[1]);build(x['phase'],x['names'],x['rungs'],x['cases'],x['with_nulls'])
