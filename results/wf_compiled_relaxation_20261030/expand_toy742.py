"""Pre-pilot expansion from three to all40 toy cells, within Stage2's 35m."""
from common742 import *
from check742 import *
from controls_b736 import toy_actions
from cp742 import solve as cp
from cnf742 import solve as cnf
from cp736 import solve as oldcp
from cnf736 import solve as oldcnf

def main():
 clock('stage2_all40_toy_before');z=read(D/'TOY_CONTROLS.json');done={r['cell'] for r in z['pattern_fixtures']};patterns=sorted({pattern(w) for w in itertools.product(range(4),repeat=4)})
 deadline=datetime.datetime.fromisoformat('2026-10-30T18:55:13+00:00').timestamp()
 for cell in [x['id'] for x in read(G/'geometry.json')]:
  if cell in done:continue
  assert time.time()<deadline,'Stage2 35-minute limit'
  for A in [3,4]:
   acts=toy_actions(cell,A);possible=set()
   for last in ([0] if A==3 else [0,1]):
    bits=[0]*A;bits[-1]=last;deck=list(range(11));random.Random(742040000+A).shuffle(deck)
    for w in itertools.product(range(A),repeat=4):
     pt=[list(w)];S,_=physical(pt,bits,acts,list(range(11)));other,_=physical(pt,bits,acts,deck);assert pattern(S[0])==pattern(other[0]);possible.add(pattern(S[0]))
     q={'N':11,'A':A,'actions':acts,'S':S,'gap':12,'pins':{'pt':pt,'bits':bits}}
     assert witness_extension(q)
     for f in [cp,cnf]:assert f(q,3)['status']=='SAT';z['compiled_pinned_calls']+=1
     z['all_legal_word_selector_checks']+=1
   for p in patterns:
    q={'N':11,'A':A,'cell':cell,'actions':acts,'S':[list(p)],'gap':12};expected='SAT' if p in possible else 'UNSAT'
    zs=[f(q,5)['status'] for f in [cp,cnf,oldcp,oldcnf]];assert zs==[expected]*4
    z['pattern_fixtures'].append({'cell':cell,'A':A,'pattern':p,'brute':expected,'statuses':zs})
  save(D/'TOY_CONTROLS.json',z);clock('stage2_all40_'+cell)
 assert z['all_legal_word_selector_checks']==23720 and len(z['pattern_fixtures'])==1200
 summary=read(D/'controls.json');summary['toy_word_keys']=23720;summary['toy_status_fixtures']=1200;summary['toy_all_40_cells']=True;save(D/'controls.json',summary)
 plan=read(D/'CONTROL_PLAN.json');plan['toy']['cells']=[x['id'] for x in read(G/'geometry.json')];save(D/'CONTROL_PLAN.json',plan)
 # The reproduction harness must match the final completed all40 scope.
 p=D/'controls742.py';s=p.read_text().replace(' for cell in CELLS:\n  for A in [3,4]:'," for cell in [x['id'] for x in read(G/'geometry.json')]:\n  for A in [3,4]:");p.write_text(s)
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for item in checklist['items']:
  if item['class']=='VERDICT':item['receipt_sha256']=sha(D/item['receipt'])
 save(D/'CONTROL_CHECKLIST.json',checklist);clock('stage2_all40_checkpoint')
if __name__=='__main__':main()
