"""Extra physical reset and lock checks using only saved synthetic packets."""
import collections,json
from pathlib import Path
from redteam import graph, physical
R=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
O=Path(__file__).resolve().parent
qs=[json.loads(s) for s in (R/'generated/reference.jsonl').open()]
blocks=collections.defaultdict(list)
for q in qs:blocks[q['block']].append(q)
chosen=[blocks[i] for i in sorted(blocks) if i<8 or 32<=i<40]
assert len(chosen)==16
assert set(q['id'] for b in chosen for q in b)==set(q['id'] for q in qs)
assert set((q['language'],q['replica']) for b in chosen for q in b)=={(l,i) for l in ('en','fi') for i in range(4)}
replays=0
for b in chosen:
 for q in b:
  if q['id'] in ('DICE24','HARP83','R_BATCH_SUM'):
   assert physical(q);replays+=1
   v,e,u=graph(q['S']);assert u<=({'DICE24':11,'HARP83':27,'R_BATCH_SUM':0}[q['id']])
   k=q['key']
   if q['id']=='R_BATCH_SUM':
    assert sorted(k['L'])==list(range(83)) and k['phase0']==0
    inv={value:i for i,value in enumerate(k['L'])}
    assert all(inv[x]%2==t%2 for body in q['S'] for t,x in enumerate(body))
   else:
    assert sorted(k['D'])==list(range(83)) and all(x==0 for x in k['initial'])
    inv={value:i for i,value in enumerate(k['D'])}
    for body in q['S']:
     for t,x in enumerate(body):
      pos=inv[x]
      for g in k['voices']:
       if not g['offset']<=pos<g['offset']+g['n']:continue
       el=g['elements'][pos-g['offset']]
       if g['kind']=='S4':
        sign=sum(el[i]>el[j] for i in range(4) for j in range(i+1,4))%2
        assert sign==t%2
       if q['id']=='HARP83' and g['kind']=='D16':assert el[0]==t%2
q=next(x for x in qs if x['id']=='DICE24'); k=q['key']; a=next(a for a in range(k['A']) if k['voices'][k['route'][a]]['kind']=='S4')
def emit(state,word):
 out=[]
 for a in word:
  j=k['route'][a];g=k['voices'][j];out.append(k['D'][g['offset']+g['mul'][state[j]][k['read'][a]]])
  state=[g['mul'][state[j]][k['steps'][a][j]] for j,g in enumerate(k['voices'])]
 return out
first=emit(k['initial'][:],[a]);start=[g['inv'][k['steps'][a][j]] for j,g in enumerate(k['voices'])];second=emit(start,[a,a]);assert first[0]==second[1]
assert graph([first,second])[2]>=1
result={'blocks':len(chosen),'languages':dict(collections.Counter(b[0]['language'] for b in chosen)),'prototype_indices':sorted(set(q['replica'] for b in chosen for q in b)),'arms':sorted(set(q['id'] for b in chosen for q in b)),'locked_packet_replays':replays,'different_reset_counterexample':{'first_body':first,'second_body':second,'alternate_initial_state':start},'result':'PASS'}
(O/'MECHANICS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result))
