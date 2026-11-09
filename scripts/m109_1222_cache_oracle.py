"""Independent complete reduced-source-class oracle for replay-cache search."""
from m109_1222_cache_v3_run import *
def literal(spec):
 cc=spec['classes'];classes=sorted(set(sum(cc,[])));out=set();pairs=spec['neq']
 for key in spec['keys']:
  for vals in itertools.product(spec['alphabet'],repeat=len(classes)):
   v=dict(zip(classes,vals))
   if any(v[a]==v[b]for a,b in pairs):continue
   pt=[[v[c]for c in r]for r in cc];sites=encode(spec['host'],key,list(range(83)),pt,cc);ff={};bb={};ok=True
   for r,s in zip(sites,spec['ct']):
    for z,g in zip(r,s):
     if(z in ff and ff[z]!=g)or(g in bb and bb[g]!=z):ok=False;break
     ff[z]=g;bb[g]=z
    if not ok:break
   if ok:out.add(str(key)+'|'+''.join(str(a)+','for row in pt for a in row))
 return out
def main():
 clock('cache_oracle');build=run(['clang++','-O2','-std=c++17','scripts/m109_1222_cache_v3.cpp','-o',str(G/'cache_v3_solver')],'cache_v3_oracle_compile',60);assert build['code']==0;rows=[]
 for j in range(8):
  d=design(0 if j%2==0 else 4);rng=random.Random(1234990000+j);cc=[[0,1,2,0,3,1],[4,0,1,2,0,3,1]];vals={a:rng.choice([0,16,23])for a in range(5)}
  if vals[4]==vals[0]:vals[4]=next(a for a in[0,16,23]if a!=vals[0])
  pt=[[vals[c]for c in r]for r in cc];k=rng.randrange(3);sig=rng.sample(range(83),83);ct=encode(d,k,sig,pt,cc)
  if j%3==2:ct[1][-1]=(ct[1][-1]+1)%83
  spec=dict(host=d,ct=ct,classes=cc,neq=[(0,4)],keys=[0,1,2],alphabet=[0,16,23],enumerate=True);expect=literal(spec);o=call(f'cache_oracle_{j}',spec,30);assert o['status']=='UNSAT'and set(o['projected_solutions'])==expect,(j,o,len(expect));rows.append(dict(case=j,context=d['context_law'],status='PASS',projected_classes=len(expect),literal_key_class_tuples=3*3**5,seconds=o['seconds']))
 dump('CACHE_ORACLE1222',dict(utc=utc(),rows=rows,complete_key_plaintext_projection_equal=True,active_and_inactive_letters=True,penultimate_residue2=True,code=pin(Path(__file__)),cpp=pin(ROOT/'scripts/m109_1222_cache_v3.cpp'),binary=pin(G/'cache_v3_solver')));checkpoint('stage5 independent complete replay-cache native oracle controls')
if __name__=='__main__':main()
