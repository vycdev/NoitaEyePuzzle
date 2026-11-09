"""Parse the exact native input stream independently and compare every field."""
from cs1213_common import *
def verify(spec,path,cap):
 tokens=iter(Path(path).read_text().split());get=lambda:int(next(tokens));v=lambda:[get()for _ in range(get())]
 def rows():return[v()for _ in range(get())]
 assert float(next(tokens))==cap;assert get()==spec.get('frontier',0);c=spec['config']
 assert [get()for _ in range(5)]==[c['S'],c['contexts'],c['r'],c['initial'],int(c['copy_start_reset'])]
 for name in('steps','reset','context','resets'):assert v()==c[name],name
 for name in('trans_early','trans_late'):assert rows()==c[name],name
 for name in('periods','ranks','multipliers','powers','shifts'):assert v()==c[name],name
 assert[v()for _ in range(9)]==c['body_offsets'];assert rows()==spec['ct'];assert rows()==spec.get('crib',[]);assert v()==spec.get('sigma',[])
 given=get();assert given==int('supplied'in spec)
 if given:
  k=spec['supplied'];assert[get()for _ in range(14)]==[k[x]for x in('period','rank','multiplier','power','shift')]+k['offsets']
 tau=spec.get('tau',c.get('tau_fixed'));assert get()==int(tau is not None)
 if tau is not None:assert v()==tau
 assert get()==c['detent_law'];assert next(tokens,None)is None
 return True

def main():
 clock('native_input_replay');out=[]
 for p in sorted(R.glob('SEAL_*.json')):
  s=read(p);spec=read(ROOT/s['input']['path']);tag=p.stem[5:];native=G/f'tmp/{tag}.txt';assert native.exists();verify(spec,native,s['cap']);out.append(dict(tag=tag,native_input=pin(native),cells=sum(map(len,spec['ct'])),all_fields_equal=True))
 dump('INPUT_REPLAY1213',dict(utc=utc(),status='PASS',rows=out,method='Independent token parser, not serialize/modeltext. Compares cap, framing, state tables, allAF/offsetmenus, completeciphertext andcrib, naming/key/tau flags andvalues, andthepublicdetentlawID; rejects trailingtokens. No search, fitting, projection or new actual-input call.'))
if __name__=='__main__':main()
