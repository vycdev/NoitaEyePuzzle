"""Independent reduced exhaustive checks and supplied-key puzzle controls."""
from jf1190_common import *
from jf1190_model import *
from jf1190_harness import call,child
from jf1190_independent import check,replay
from jf1190_sources import source_packet

def reduced():
 cases=[];rng=random.Random(1190001679)
 for z in range(12):
  kind=z%2;r=2;A=2;N=5;P=2;cc=[(a,b)for a in range(A)for b in range(A)];tau=[rng.randrange(r)for _ in cc];ss=list(range(N));rng.shuffle(ss);c=rng.randrange(2);pt=[[rng.randrange(A)for _ in range(3)]for b in range(2)]
  def enc(pt,c,tau,ss):
   out=[]
   for row in pt:
    hist=[];rr=[]
    for t,a in enumerate(row):
     v=tau[hist[-1]*A+hist[-2]]if len(hist)>=2 else 0;rr.append(ss[(a+(t+v)%P+c)%N]);hist.append(a)
    out.append(rr)
   return out
  ct=enc(pt,c,tau,ss);crib=[[a if rng.randrange(3)==0 else -1 for a in row]for row in pt];expected=set();obs=sorted(set(sum(ct,[])))
  for c in (0,1):
   for tau in itertools.product(range(r),repeat=4):
    for sig in itertools.permutations(range(N)):
     pp=[];ok=True
     for b,row in enumerate(ct):
      hist=[];rr=[]
      for t,g in enumerate(row):
       v=tau[hist[-1]*A+hist[-2]]if len(hist)>=2 else 0;aa=[a for a in range(A)if sig[(a+(t+v)%P+c)%N]==g and (crib[b][t]<0 or a==crib[b][t])]
       if not aa:ok=False;break
       a=aa[0];rr.append(a);hist.append(a)
      if not ok:break
      pp+=rr
     if ok:expected.add(str(c)+'|'+''.join(str(v)+','for v in tau)+'|'+''.join(map(str,pp))+'|'+''.join(f'{g}:{sig.index(g)},'for g in obs))
  ip=G/f'inputs/tiny{z}.json';op=G/f'outputs/tiny{z}.json';write(ip,dict(kind=kind,ct=ct,crib=crib));cpp=G/f'tmp/tiny{z}.cpp'
  # Actual production DFS with a5-card source table and2-letter alphabet.
  src='''#define JF1190_LIBRARY\n#include "jf1190_solver.cpp"\nint main(){Joint e;e.kind=KIND;e.r=2;e.A=2;e.tiny=5;e.enumerate=true;e.periods={2};e.ks={0};e.us={1};e.es={1};e.cs={0,1};for(auto&o:e.offsets)o={0};e.contexts={{0,0},{0,1},{1,0},{1,1}};e.deadline=chrono::steady_clock::now()+chrono::seconds(30);e.init();int best=0;Answer w;vector<int>wt;e.run(DATA,CRIB,false,best,w,wt);ofstream o("OUTPUT");o<<"[";bool first=true;for(auto&s:e.solutions){if(!first)o<<",";first=false;o<<"\\\""<<s<<"\\\"";}o<<"]";}'''
  cpp.write_text(src.replace('KIND',str(kind)).replace('DATA',str(ct).replace('[','{').replace(']','}')).replace('CRIB',str(crib).replace('[','{').replace(']','}')).replace('OUTPUT',str(op)))
  m=child(['clang++','-std=c++17','-O2','-DNDEBUG','-I',ROOT/'scripts',cpp,'-o',G/f'tmp/tiny{z}'],45,f'tiny_build{z}',native=True);assert m['reason']=='EXIT'
  m=child([G/f'tmp/tiny{z}'],35,f'tiny_run{z}',native=True);assert m['reason']=='EXIT';got=set(read(op));assert got==expected,(z,len(got),len(expected),list(got-expected)[:2],list(expected-got)[:2]);cases.append(dict(case=z,model='PAIR2'if kind==0 else'RESET2',solutions=len(got),exact_solution_set=True,input=pin(ip),output=pin(op)))
 write(R/'REDUCED_CONTROLS1190.json',dict(status='PASS',instances=12,independent='Python enumerates c,all2^4table assignments,all5!namings; decodes each ciphertext directly; exact normalized complete solution sets compared to production chronological DFS.',rows=cases))

def full():
 selected=read(R/'SELECTION1190.json')['selected'];rows=[]
 for z,name in enumerate(selected):
  cfg=config(name);pt,_=source_packet('EN',1190109000+z);key,sig=draw(1190109100+z,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
  o=call(dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sig),60,f'control_full_{name}');check(o,cfg,ct);assert o['status']=='SAT'and o['plaintext']==pt;rows.append(dict(name=name,status='PASS',correct=1027,cells=1027))
  zero=key|dict(tau=[0]*cfg['table_entries']);mutct=encode(cfg,zero,sig,pt);assert ct!=mutct
  reject=call(dict(config=cfg,ct=mutct,crib=pt,supplied=key,tau=key['tau'],sigma=sig),60,f'control_memory_reject_{name}');accept=call(dict(config=cfg,ct=mutct,crib=pt,supplied=zero,tau=zero['tau'],sigma=sig),60,f'control_memory_mutant_{name}');assert reject['status']=='UNSAT'and accept['status']=='SAT';check(accept,cfg,mutct)
 for z,(ct,cr,premise)in enumerate([([[0],[1]],[[0],[0]],'Same plaintext letter at same reset clock must emit equal glyphs under common injective naming.'),([[0],[0]],[[0],[1]],'Different plaintext letters at same reset clock must emit different glyphs under injective AF source and naming.')]):
  cfg=config(selected[0]);o=call(dict(config=cfg,ct=ct,crib=cr),60,f'fault{z}');assert o['status']=='UNSAT';rows.append(dict(fault=z,status='UNSAT',independent_premise=premise))
 write(R/'FULL_CONTROLS1190.json',dict(status='PASS',rows=rows,memory_mutant='Removed memory accepts supplied fixed-component packet production rejects for both designs. The fixed-key premise is essential; hidden all-zero tables remain legal production keys.'))
if __name__=='__main__':
 clock('stage2_controls_start');reduced();full();clock('stage2_controls_complete')
