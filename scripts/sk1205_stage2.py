"""Exact finite controls and all-host physical/symmetry checks."""
from sk1205_model import *
from sk1205_harness import *
from sk1205_stage1 import source_packet

def main():
 clock('stage2_start');workers('stage2');rows=[]
 for name in('m16','host'):
  m=child(['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/f'scripts/sk1205_{name}.cpp'),'-o',str(G/f'solver_{name}')],120,'build_'+name,native=True);assert m['reason']=='EXIT',m
 for host,src,flag in [('M1-6','m16',None),('CARRY','host','-DHOST_CARRY'),('A30','host','-DHOST_A30')]:
  binary=G/f'controls_{host}';flags=[f'-DSOLVER_FILE="sk1205_{src}.cpp"']+([flag]if flag else[])
  m=child(['/usr/bin/clang++','-O3','-std=c++17',*flags,str(ROOT/'scripts/sk1205_controls.cpp'),'-o',str(binary)],120,'compile_controls_'+host,native=True);assert m['reason']=='EXIT',m
  op=G/f'outputs/controls_{host}.json';m=child([binary,op],180,'finite_'+host,native=True);assert m['reason']=='EXIT',m;o=read(op);rows.append(dict(host=host,output=pin(op),summary=o))
 sk=read(R/'SKELETON1205.json')['levels'];sup=[];faults=[];sym=[]
 for j,host in enumerate(('M1-6','CARRY','A30')):
  c=config(host);pt,pr=source_packet('FI',1205201000+j,mode='A30'if host=='A30'else'A27');k,s=draw(c,1205202000+j);k['power']=1;ct=encode(c,k,s,pt)
  o=call(dict(config=c,ct=ct,supplied=k,sigma=s,tau=k['tau'],ties=sk['S2']),30,'supplied_'+host);check(o,c,ct,sk['S2']);assert o['status']=='SAT'and o['plaintext']==pt
  sup.append(dict(host=host,cells=1027,correct=1027,output=o['output']))
  for level in('WRONG_SHIFT_COPY','WRONG_SHIFT_OPEN'):
   assert not ties_hold(pt,sk[level]);bad=call(dict(config=c,ct=ct,supplied=k,sigma=s,tau=k['tau'],ties=sk[level]),30,'fault_'+host+'_'+level);assert bad['status']=='UNSAT';faults.append(dict(host=host,skeleton=level,status='UNSAT',true_key_lost=True,output=bad['output']))
  A=c['alphabet'];refk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+(A+1)*k['multiplier'])%83,tau=k['tau'][::-1]);refpt=[[A-1-a for a in row]for row in pt]
  assert legal(c,refk,s)and encode(c,refk,s,refpt)==ct and all(ties_hold(refpt,sk[level])for level in('S1','S2'))
  sym.append(dict(host=host,status='PASS',cells=1027,identity_reflection_legal=True,ties_invariant=True,proof='Any shared bijection of letter labels preserves equality. For e1 use a->A-1-a,u->-u,c->c+(A+1)u,tau reversed; all sites and glyphs fixed. No language enters search.'))
 write(R/'CONTROLS1205.json',dict(status='PASS',hosts=rows,reduced_per_host=12,cross49_per_host=6,supplied=sup,faults=faults,symmetry=sym,scope='2/3 active letters; two source shifts; unknown naming on observed glyphs, unused naming completions quotiented; all active tau values and all four free boundary cells exhausted. Finite controls, not full-family completeness proof.'))
 write(R/'BUILD_PINS1205.json',dict(files=[pin(ROOT/f'scripts/sk1205_{name}.cpp')for name in('m16','host','m16_afhost','host_afhost')]+[pin(G/f'solver_{name}')for name in('m16','host')],build_flags=['-O3','-std=c++17'],baseline='M1-6 pinned1202OLD; CARRY/A30 pinned1201; tie propagation, tie-state memo signatures and diagnostic clock/depth counters only.'))
 clock('stage2_complete');checkpoint('stage2 exact filtered-keyset controls all hosts and wrong-skeleton faults pass')
if __name__=='__main__':main()
