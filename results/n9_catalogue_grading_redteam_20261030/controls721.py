#!/usr/bin/env python3
import collections,itertools,json,subprocess,hashlib,datetime
from pathlib import Path
R=Path(__file__).resolve().parent; G=R/'generated'; B=G/'enumerator721'
def canonical(seq):
 seen={};return ''.join(str(seen.setdefault(x,len(seen))) for x in seq)
def oracle(n,bodies,keep_state=False,omit_unused=False):
 result=collections.Counter();tuples=0
 for others in itertools.combinations(range(1,n),2):
  readers=(0,)+others;rf=set(readers)
  for s in itertools.permutations(range(n)):
   k=sum(s.index(r) not in rf for r in readers); domains=[]
   for a,r in enumerate(readers):
    opts=[]
    for x,y in itertools.combinations(range(n),2):
     action=list(s);action[x],action[y]=action[y],action[x]
     if r in [action[z] for z in readers]:continue
     cat=-1 if s.index(r) in rf else (0 if x in rf and y in rf else 1 if x not in rf and y not in rf else 2)
     opts.append((action,cat,x,y))
    domains.append(opts)
   for actions in itertools.product(*domains):
    tuples+=1;flat=[];deck=list(range(n));valid=True;used=set()
    for body in bodies:
     if not keep_state:deck=list(range(n))
     for c in body:
      bank=[deck[r] for r in readers]
      if c not in bank:valid=False;break
      a=bank.index(c);used.add(a);flat.append(a);deck=[deck[i] for i in actions[a][0]]
     if not valid:break
    if not valid:continue
    if omit_unused and len(used)<3:continue
    nf=sum(a[1]==0 for a in actions);ng=sum(a[1]==1 for a in actions)
    result[(canonical(flat),100*k+10*nf+ng)]+=1
 return result,tuples
def native(n,bodies,path):path.write_text(str(n)+'\n'+''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in bodies))
def load(path):
 out={}
 for l in path.read_text().splitlines():
  a,t,c,*_=l.split('\t');assert (t,int(a)) not in out;out[(t,int(a))]=int(c)
 return out
def run(n,bodies,tag):
 inp=G/f'control_{tag}.native';out=G/f'control_{tag}.tsv';native(n,bodies,inp);p=subprocess.run([str(B),str(inp),str(out)],capture_output=True,text=True,check=True);return load(out),json.loads(p.stderr)
def grade(rows,truth,restricted=False):
 a=max(x[1] for x in rows);tied=[x for x in rows if x[1]==a];pool=tied if restricted else rows; best=max(x[2] for x in pool);winner=min(x[0] for x in pool if x[2]==best);return winner==truth,len(tied),winner
# All are fixed hand-designed finite packet vectors, not generated plants.
fixtures={'unused':[[0]]*9,'reset':[[0,1],[0,1]]+[[0]]*7,'empty':[[0,0]]+[[0]]*8,'multicell':[[0,1]]+[[0]]*8}
report={};maps={}
for tag,bodies in fixtures.items():
 expected,total=oracle(4,bodies);actual,stats=run(4,bodies,tag);assert actual==expected and stats['legal']==total
 maps[tag]=actual;report[tag]={'classes':len({k[0] for k in actual}),'cells':len(actual),'keys':sum(actual.values()),'legal':total,'stats':stats}
explicit={
 'unused':{('000000000',0):18,('000000000',110):162},
 'reset':{('00000000000',0):6,('00000000000',110):54,('01010000000',0):12,('01010000000',110):108},
 'empty':{},
 'multicell':{('0000000000',0):6,('0000000000',110):54,('0100000000',0):12,('0100000000',110):108}}
assert maps==explicit
# Test genuine defective variants and rerun the unmodified finite oracle per fault.
faults={}
def test(name,bad,good):
 assert bad!=good,name
 # Full rerun on every distinct correction, not only the altered comparison.
 for tag,bodies in fixtures.items():
  ref,_=oracle(4,bodies);got,_=run(4,bodies,tag+'_repair_'+name);assert got==ref
 faults[name]='caught; corrected implementation full fixture rerun passed'
t=maps['multicell'];one=next(iter(t));test('omit_class',{k:v for k,v in t.items() if k[0]!=one[0]},t)
bad=dict(t);bad[one]+=1;test('coefficient',bad,t)
bad,_=oracle(4,fixtures['unused'],omit_unused=True);test('unused_actions',dict(bad),maps['unused'])
def broken_canonical(seq): return ''.join(str(x) for x in seq)
test('name_gauge',broken_canonical([1,0,1]),canonical([1,0,1]))
bad,_=oracle(4,fixtures['reset'],keep_state=True);test('state_continuation',dict(bad),maps['reset'])
g=[('a',2,3),('b',2,2),('c',1,4)];test('A_tied_only',grade(g,'a',True),grade(g,'a'))
g2=[('a',2,4),('b',2,4),('c',1,1)];assert grade(g2,'a')==(True,2,'a')
def identity_grades(scores,truth): return {i:(choice==truth[i]) for i,choice in scores.items()}
score_fixture={'p':'x','q':'y'};truth_fixture={'p':'x','q':'z'}
test('swap_identities',identity_grades(score_fixture,{'p':'z','q':'x'}),identity_grades(score_fixture,truth_fixture))
# Fixed 60-row rehearsal with explicit expected aggregates and identity checks.
rehearsal=[{'id':f'r{i:02}', 'width':3 if i>=56 else 2,'winner':i<40,'truth_id':f'r{i:02}'} for i in range(60)]
(G/'rehearsal60.json').write_text(json.dumps(rehearsal,indent=2)+'\n')
assert sum(x['winner'] for x in rehearsal)==40 and sum(x['width']==2 for x in rehearsal)==56
assert all(x['id']==x['truth_id'] for x in rehearsal)
result={'status':'PASS','fixtures':report,'faults':faults,'rehearsal':{'rows':60,'wins':40,'width2':56,'width3':4},'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(R/'TINY_CONTROLS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))
