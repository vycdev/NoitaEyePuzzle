import json, pathlib, sys, shutil
from workflow import fixture, observe, calculate, digest, legal, orbit, make, EDGE

def create(spec,dest):
 p=pathlib.Path(dest);p.mkdir(parents=True,exist_ok=False);rows=[];keys=[]
 for n,a,lf,seed in spec:
  if 2*a>n:
   o={'n':n,'a':a,'lf':lf,'cipher':[[0]],'edges':[]};c=calculate(o);assert c['K']==0;f=None;rr=[{'input':o,'input_hash':digest(o),'counts':c,'orbit':0,'complete':True} for _ in range(2)]
  else:f,rr=fixture(n,a,lf,seed)
  keys.append(f)
  for ix,r in enumerate(rr):r['id']=f'{n}-{a}-{lf}-{seed}-{ix}';rows.append(r)
 payload={'spec':spec,'keys':keys,'rows':rows};(p/'table.json').write_text(json.dumps(payload,sort_keys=True,indent=2)+'\n');(p/'report.txt').write_text(render(payload));return payload

def render(p):
 lines=['Physical count census','id K C0 CE CEI iso orbit frame_factor complete']
 for r in p['rows']:
  c=r['counts'];lines.append(' '.join(map(str,[r['id'],c['K'],c['C0'],c['CE'],c['CEI'],c['isomorph'],r['orbit'],c['frame_factor'],r['complete']])))
 return '\n'.join(lines)+'\n'
def verify(p):
 spec=p['spec'];assert len(p['keys'])==len(spec) and len(p['rows'])==2*len(spec);ids=set()
 for i,(n,a,lf,seed) in enumerate(spec):
  f=p['keys'][i]
  if 2*a>n:assert f is None;orb=0
  else:
   assert [f['n'],f['a'],f['lf'],f['seed']]==[n,a,lf,seed] and legal(f);assert json.loads(json.dumps(f))==json.loads(json.dumps(make(n,a,lf,seed)));orb=orbit(f)
  for j in range(2):
   r=p['rows'][2*i+j];name=f'{n}-{a}-{lf}-{seed}-{j}';assert r['id']==name and name not in ids;ids.add(name)
   expected=observe(f,bool(j)) if f is not None else {'n':n,'a':a,'lf':lf,'cipher':[[0]],'edges':[]}
   assert r['input']==expected and r['input_hash']==digest(r['input']) and r['orbit']==orb and r['complete'] is True
   assert calculate(r['input'])==r['counts']
 return True
if __name__=='__main__':
 if sys.argv[1]=='create':create(json.loads(pathlib.Path(sys.argv[2]).read_text()),sys.argv[3])
 elif sys.argv[1]=='verify':
  p=json.loads(pathlib.Path(sys.argv[2]).read_text());verify(p);print('verified')
 elif sys.argv[1]=='rebuild':
  p=json.loads(pathlib.Path(sys.argv[2]).read_text());verify(p);create(p['spec'],sys.argv[3]);assert pathlib.Path(sys.argv[2]).read_bytes()==(pathlib.Path(sys.argv[3])/'table.json').read_bytes()
