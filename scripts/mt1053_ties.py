"""Unchanged 759/973 ciphertext-only detector and symmetric six-letter trim."""
from mt1053_common import *
class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def discover(ct):
 assert list(map(len,ct))==L
 lib=C.CDLL(str(G/'detect.dylib'));lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];cap=128
 flat=sum(ct,[]);arr=(C.c_int*len(flat))(*flat)
 while True:
  hits=(Hit*cap)();n=lib.discover881(arr,hits,cap)
  if n>=0:return[{k:getattr(h,k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for h in hits[:n]]
  cap=max(cap*2,-n);assert cap<100000
def ties(ct):
 hits=discover(ct);pairs=set()
 for h in hits:
  for k in range(6,h['n']-6):pairs.add(tuple(sorted((OFF[h['i']]+h['s']+k,OFF[h['j']]+h['u']+k))))
 return dict(m=6,passages=hits,pairs=[list(p)for p in sorted(pairs)],positions=len({p for ab in pairs for p in ab}),pair_count=len(pairs),ciphertext_sha256=digest(ct))
def main():
 clock('stage1_ties_before');subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/mtn973_detect.cpp'),'-o',str(G/'detect.dylib')],check=True)
 ns=dict(globals(),LENGTHS=L);definitions(ROOT/'scripts/mtn973_independent.py',{'pattern','equivalent','independent_blocks'},ns)
 rows=[]
 for c in read(R/'DEV_SEAL1053.json')['cases']:
  ct=read(c['input']['path'])['ct'];z=ties(ct);assert z['passages']==ns['independent_blocks'](ct)
  flat=sum(read(c['answer']['path'])['text'],[]);true=sum(flat[a]==flat[b]for a,b in z['pairs']);bad=[p for p in z['pairs']if flat[p[0]]!=flat[p[1]]]
  dest=G/f'inputs/dev{c["case"]}_ties.json';write(dest,z)
  rows.append(dict(case=c['case'],positions=z['positions'],pairs=z['pair_count'],true_pairs=true,false_pairs=len(bad),purity=true/z['pair_count']if z['pair_count']else None,passages=len(z['passages']),false_pair_examples=bad[:10],detector_independent_agreement=True,ties=pin(dest)))
 status='TIES_ABSENT_A4'if any(z['positions']==0 for z in rows)else'TIES_BELOW_COVERAGE'if any(z['positions']<250 for z in rows)else'TIES_SOFT_ONLY'if any(z['purity']<.99 for z in rows)else'TIES_DETECTED_A4'
 write(R/'TIES1053.json',dict(status=status,rows=rows,gate='At least250trimmed-tie positions per developmentplant;>=99percent purity for botharms;otherwiseSOFTonly whencoveragepasses.',trim=read(ROOT/'results/map_tied_naming_973_20261103/TIE_FREEZE.json'),detector=pin(ROOT/'scripts/mtn973_detect.cpp'),binary=pin(G/'detect.dylib'),stage2_admitted=status in ['TIES_SOFT_ONLY','TIES_DETECTED_A4']))
 clock('stage1_checkpoint',status=status,rows=rows)
if __name__=='__main__':main()
