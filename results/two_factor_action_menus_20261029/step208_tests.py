import itertools,json,pathlib,sys,tempfile
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from step208_finish import action,scatter,observe,validate,finish,auc,ba
R=pathlib.Path(__file__).parent; G=R/'generated'
# Exhaust all pairs in a five-site two-factor analog, retaining ordered actions.
pairs=list(itertools.combinations(range(5),2))
def small(p,q):
 u=list(range(5))
 for x,y in [p,q]:u[x],u[y]=u[y],u[x]
 return tuple(u)
recipes=[(p,q,small(p,q)) for p in pairs for q in pairs]
assert all(small(p,p)==tuple(range(5)) for p in pairs)
assert len({u for _,_,u in recipes})<len(recipes)
assert small((0,1),(1,2))!=small((1,2),(0,1))
legal=lambda u:all(u[x]!=0 for x in [0,1])
assert any(legal(u) for _,_,u in recipes) and any(not legal(u) for _,_,u in recipes)
op,oq=(0,1),(1,2); sl1={small(p,oq) for p in pairs};sl2={small(op,p) for p in pairs};assert any(legal(u) and u not in sl1|sl2 for _,_,u in recipes)
# Independent five-site physical and relative recursion over all recipes and sources.
for p,q,u in recipes:
 acts=[u,(1,2,0,3,4)];read=[0,1]
 for suffix in itertools.product(range(2),repeat=4):
  msgs=[[0,0,*suffix[:2]],[0,1,*suffix[2:]]];decks=[list(range(5)),list(range(5))];delta=list(range(5))
  for x,y in zip(*msgs):
   assert (decks[0][read[x]]==decks[1][read[y]])==(delta[read[x]]==read[y])
   decks=[[d[v] for v in acts[z]] for d,z in zip(decks,[x,y])]
   inv=[0]*5
   for i,v in enumerate(acts[y]):inv[v]=i
   delta=[inv[delta[acts[x][i]]] for i in range(5)]
assert auc([1,0],[.5,.5])==.5 and auc([1,1],[0,1]) is None and ba([0,1],[.4,.6])==1
# Real format mock: identity-padded transcripts and two complete named outputs.
def mk():
 n=2; base=list(range(83));read=[0,1]; f=[[[0,2],[0,3]]+[[4,5]]*14,[[1,2],[1,3]]+[[4,5]]*14]
 q=dict(n=n,a=0,base=base,deck=list(range(83)),read=read,factors=f,acts=[],pt=[[0,0,1,0,1],[0,1,0,0],[],[],[],[],[],[],[]],orig=[])
 q['acts']=[action(dict(q,a=i),*f[i][:2]) for i in range(n)]
 _,q['orig']=scatter(q,*f[0][:2]);return q
q=mk();target=observe(q,q['orig']); assert '-' in target
# Search legal synthetic alternatives for equal return/different ciphertext, and one distinct return.
options=[]
for p in itertools.combinations(range(8),2):
 for s in itertools.combinations(range(8),2):
  u,c=scatter(q,p,s)
  if all(u[r]!=q['read'][0] for r in q['read']):options.append((p,s,u,c,observe(q,c)))
assert any(o[4]==target and o[3]!=q['orig'] for o in options)
assert any(o[4]!=target for o in options)
original=next(o for o in options if o[2]==q['acts'][0]);wrong=next(o for o in options if o[4]!=target)
def row(o,full=None):return (*o[0],*o[1],1,1,1,int(o[3]==q['orig']) if full is None else full,o[4])
r=row(original);validate(q,r,target)
corrupt=list(r);corrupt[8]=('1' if target[0]!='1' else '0')+target[1:]
try:validate(q,tuple(corrupt),target);raise AssertionError('corrupt return accepted')
except ValueError:pass
corrupt=list(r);corrupt[:4]=row(wrong)[:4]
try:validate(q,tuple(corrupt),target);raise AssertionError('corrupt transcript accepted')
except ValueError:pass
# Exercise both full-C alternative export paths using a label-unobservable action.
q['pt']=[[0]]*9;_,q['orig']=scatter(q,*q['factors'][0][:2]);target=observe(q,q['orig'])
options=[(p,s,action(q,p,s),scatter(q,p,s)[1],observe(q,scatter(q,p,s)[1])) for p,s,_,_,_ in options]
original=next(o for o in options if o[2]==q['acts'][0]);wrong=next(o for o in options if o[2]!=q['acts'][0]);alt=wrong
def run(rows):
 p=G/'mock_rows.txt';p.write_text('TARGET '+target+'\n'+''.join(' '.join(map(str,r))+'\n' for r in rows));return finish(q,p)
absent,w0=run([row(original)]);present,w1=run([row(original),row(alt),row(wrong)])
assert w0['all_full_C'] is None and w1['all_full_C'] is not None
# A mock comparison checks both blocked and mismatching references.
def compare(new,old):
 if old is None:return 'blocked input'
 return 'match' if new==old else 'mismatch'
assert compare(absent['slice1'],None)=='blocked input' and compare(absent['slice1'],{})=='mismatch' and compare(absent['slice1'],absent['slice1'])=='match'
(R/'REHEARSAL.json').write_text(json.dumps({'small_recipes':len(recipes),'small_unique':len({u for _,_,u in recipes}),'identity_cancellation':True,'genuine_joint':True,'noncommuting':True,'legal_illegal':True,'equal_R_different_C':True,'missing_positions':True,'tied_and_one_class':True,'corrupt_transcript_rejected':True,'corrupt_return_rejected':True,'full_C_alternative_absent_present':True,'mock_comparison_blocked_mismatch_match':True},indent=2)+'\n')
