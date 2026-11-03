"""Generate only after protocol freeze. Recovery receives arm inputs, no answers."""
from jl964_common import *
import jl964_source as S
import jl964_independent as I
from jl964_smt import encrypt
import random,copy,subprocess

def main():
 assert not(G/'inputs/plant0.json').exists(),'Existing formal cohort preserved; reproduce in fresh generated root'
 clock('stage2_generation_before');tic=time.monotonic();proto=read(D/'JOINT_LONG_PROTOCOL.json');assert proto['before_generation']
 jobs=[];fr=[];packets=[];truths=[]
 for i,seed in enumerate(proto['seeds']):
  name=['plant0','plant1','null'][i];src=S.draw(i,seed);k=KEY.build_key(seed+100000);rng=random.Random(proto['naming_seeds'][i]);a=rng.randrange(1,83);b=rng.randrange(83)
  if i<2:k['D']=[(a*q+b)%83 for q in range(83)]
  ct=encrypt(k,src['pt']);p=dict(id=name,N=83,A=27,K=3,cipher=ct,tree=FORM['tree'],passages=FORM['passages'],full_size=True,solver_seed=964120000+i,language='en',crib=[[-1]*n for n in L]);p['class_digest']=digest(S.input_plan(p));t=dict(source=src,key=k,affine=[a,b],input_digest=digest(p))
  assert I.physical(k,src['pt'])==ct;geo=I.geom(p);flat=sum(src['pt'],[])
  for group in I.groups(p,3):assert len({flat[q]for q in group})==1
  replay=I.regenerate_source(p,t)
  independent=I.keyseed(seed+100000);assert all(k[x]==independent[x]for x in ['read','swaps']);assert i<2 or k['D']==independent['D']
  ip=G/'inputs'/f'{name}.json';ap=G/'answers'/f'{name}.json';write(ip,p);write(ap,t);packets.append(p);truths.append(t)
  jobs.append(dict(id=name,input=pin(ip),answer=pin(ap)));fr.append(dict(id=name,**geo,context3=True,source_seed_replay=True,key_seed_replay=True,affine_initial_deck=i<2,physical_roundtrip=True))
 arms=[]
 for tag in proto['arms']:
  arm=tag.split('_')[0];idx=0 if tag.endswith('plant0')else 1
  if tag.startswith('NULL'):idx=2;arm=tag[-1]
  p=copy.deepcopy(packets[idx]);t=truths[idx];p['arm']=tag;p['fixed']={}
  if arm in ['K','KL']:p['crib']=copy.deepcopy(truths[0]['source']['pt']if idx==2 else t['source']['pt'])
  if arm=='KL':p['affine_prior']=True
  if arm=='L':
   dd=t['key']['D']
   if idx==2:
    rr=random.Random(964191000);aa=rr.randrange(1,83);bb=rr.randrange(83);dd=[(aa*q+bb)%83 for q in range(83)]
   p['fixed']['D']=dd
  fp=G/'inputs'/f'{tag}.json';write(fp,p);arms.append(dict(id=tag,input=str(fp.relative_to(ROOT)),input_sha256=pin(fp)['sha256'],answer=str((G/'answers'/f'{p["id"]}.json').relative_to(ROOT)),null=idx==2,partition='actions'if arm=='L'else'labels'))
 write(D/'INPUTS.json',dict(jobs=jobs,arms=arms));write(D/'PLANT_FRAMING.json',dict(passed=True,rows=fr,protocol_sha256=pin(D/'JOINT_LONG_PROTOCOL.json')['sha256'],before_solving=True))
 subprocess.run(['clang++','-O2','-std=c++17','scripts/jl964_native.cpp','-o',str(G/'native')],check=True)
 charge('fresh_generation_and_compile',time.monotonic()-tic);clock('stage2_generated')
if __name__=='__main__':main()
