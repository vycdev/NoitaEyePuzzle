"""Conditional W(5) adapter; exact1261 law/encoder, owned storage only."""
from nh1266_layered import *
import types
from pysat.card import CardEnc,EncType

def wide_module():
 ns=dict(model.__dict__);defs('scripts/wf1261_model.py',{'wide_local','wide_legal','wide_key','plant','verify'},ns);ns['corpus']=corpus
 m=types.ModuleType('nh1266_wide_model');m.__dict__.update(ns);m.legal=lambda T,n,a,d:m.wide_legal(T,n,a,5);return m

def activate():
 import nh1266_layered as layer,nh1266_convert as conv
 m=wide_module();layer.model=m;conv.model=m
 base=layer.MatrixWords
 class WideWords(base):
  def count_support(self,M):
   c=CardEnc.equals([-M[i][i] for i in range(self.n)],bound=5,vpool=self.ids,encoding=EncType.seqcounter);self.s.append_formula(c.clauses);self.nc+=len(c.clauses)
 layer.MatrixWords=WideWords
 # Copy only frozen1261 assignment/converter definitions, no original writes.
 ns=dict(conv.__dict__);ns.update(model=m,linear_sum_assignment=linear_sum_assignment);defs('scripts/wf1261_solver.py',{'murty','candidates'},ns)
 layer.candidates=lambda prob,j,rs,limit=RANK,exhaustive=False:ns['candidates'](prob,j,rs,limit,exhaustive,support=5)
 return m

def run_width():
 from nh1266_campaign import run_cases,grade
 clock('stage4_conditional_W5');m=wide_module();cases=[]
 for i,lang in enumerate(('EN','FI')):
  p,ans=m.plant(lang,1266000060000+i,role='pilot',kind='S3',support=5);p.update(crib=ans['plaintext'],fixed_actions={'0':ans['T'][0]},cap=600,support=5);tag='W5_'+lang;write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);c=dict(tag=tag,type='plant',k=26,language=lang,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),seed=1266000060000+i);cases.append(c)
  text=[rr[:] for rr in p['crib']];rng=random.Random(1266000070000+i)
  for rr in text:rng.shuffle(rr)
  tag2=tag+'_shuffle';write(G/'inputs'/(tag2+'.json'),dict(p,crib=text,copies=[]));cases.append(dict(c,tag=tag2,type='shuffle',reference=c['input'],input=pin(G/'inputs'/(tag2+'.json'))))
 dump('INPUTS_W5',dict(cases=cases,before_calls=True));rows=[]
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(max_workers=2) as ex:
  for beg in range(0,4,2):
   pair=cases[beg:beg+2];fs=[ex.submit(launch,c['tag'],read(ROOT/c['input']['path']),'width') for c in pair]
   for c,f in zip(pair,fs):o,r=f.result();rows.append(dict(r,type=c['type'],k=26))
 # Seal before grading; exact1261 verifier replaces only the law in this scope.
 seal=[]
 for r in rows:
  seal.append(dict(r,arrays=[pin(Path(str(ROOT/r['output']['path'])+s)) for s in ('.names.npy','.marginals.npy','.layers.json') if Path(str(ROOT/r['output']['path'])+s).exists()]))
 dump('SEAL_W5',dict(before_answer_reveal=True,rows=seal));import nh1266_campaign as campaign
 old=campaign.model;campaign.model=m
 try:g=grade('W5',cases,rows)
 finally:campaign.model=old
 checkpoint('Conditional names-unknown W5 pilot');return dict(certified=g['certified'],plants=g['plants'])
