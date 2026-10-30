import json,random,sys,time
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'language_prior_rung_c_n7_exhaustive_20261030'))
from source_probability import old
sys.path.insert(0,str(P))
import pipeline,tiny_physical as tiny,audit_route as route

def main():
 st=time.monotonic();p=old.params(5,3);p.update(f=3,m=1,lengths=[13,13,13,13,21,13,13,13,13],motif_min=3,motif_max=3,motif_offsets=[3,4])
 rng=random.Random(53310001);key=old.make_key(p,rng)
 for i in range(10000):
  src=old.source(p,rng)
  if src is not None:break
 truth=route.canonical([x for row in src['pt'] for x in row]);ct=old.encode(key,src['pt']);packet={'params':p,'ciphertext':ct}
 literal,visits=tiny.oracle(ct)
 def rebuild():
  classes,witnesses=pipeline.enumerate_packet(packet,P/'generated/incremental_census')
  route.compare({'seed':literal},{'seed':classes})
  reduced=pipeline.reduce_source(packet,classes,lambda _:Fraction(1))
  grade=route.grade(reduced,truth)
  return pipeline.serialise(classes,reduced),route.report(grade),len(witnesses)
 first=rebuild();second=rebuild();assert first==second
 try:pipeline.saved_census_authorized()
 except RuntimeError as e:gate=str(e)
 else:raise AssertionError('saved census gate missing')
 print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','empty_rebuild_equal':True,'physical_witnesses':first[2],'classes':len(first[0]),'literal_keys_visited':visits,'numerical_prose':first[1],'saved_gate':gate,'elapsed_seconds':time.monotonic()-st},indent=2))
if __name__=='__main__':main()
