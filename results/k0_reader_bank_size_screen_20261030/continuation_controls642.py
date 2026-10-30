import json,pathlib,hashlib,copy,subprocess
import report642 as R
from inverse642 import forward
from reducers642 import returns,structure,EDGES
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';C=G/'continuation/controls'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(C/'toys.jsonl')==sha(G/'toys.jsonl')
n=chars=guards=0
for line in (C/'toys.jsonl').open():
 q=json.loads(line);s,t=forward(q['k'],q['w'],q['r']);assert s==q['out'] and t==q['trace'];n+=1;chars+=len(s);guards+=sum(x[2] for x in t)
assert (n,chars,guards)==(49984,286506,57216)
subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python',str(D/'control642.py')],check=True)
packets=R.read(C/'packets.jsonl');scores=[]
for q in packets:
 assert sum(map(len,q['S']))==1027 and len(q['S'])==9 and len(q['H'])>=1
 z=returns(q['S']);z.update(structure(q['S'],q['H']));scores.append(z)
assert sum(scores[0]['lag_counts'][:8])-sum(scores[1]['lag_counts'][:8])==8
assert sum(scores[1]['lag_counts'][16:24])-sum(scores[0]['lag_counts'][16:24])==8
rows=[]
for trial in range(32):
 for arm in R.CELLS:
  z=copy.deepcopy(scores[0 if arm=='K0' else 1])
  if arm=='R21':
   z['lag_counts'][16:24]=[0]*8;z['S2']=sum(z['lag_counts'][:32]);z['E8']=sum(z['lag_counts'][:8])/z['S2'] if z['S2'] else None
  z.update(id=arm,trial=trial,language='en' if trial%2==0 else 'fi',book={'id':trial%3},occ=[sum(z['lag_counts'][a:b])/sum(z['opportunities'][a:b]) if sum(z['opportunities'][a:b]) else None for a,b in EDGES],doubles=0,corner=False,ineligible=0,hidden_forks=0,selected_sites={},guard_sites={});rows.append(z)
R.writers(rows,C/'writer_fixture');report=json.loads((C/'writer_fixture/summary.json').read_text());assert report['K0_all']['S2_total']-report['R21_all']['S2_total']==256
assert report['K0_all']['occupancy'][0]['hits']-report['R10_all']['occupancy'][0]['hits']==128
for name in ('EMPTY_INPUT','MISSING_INPUT','FAILED_CONTROL'):
 R.writers([],C/name,name);assert json.loads((C/name/'status.json').read_text())['status']==name;assert (C/name/'report.md').exists()
print(json.dumps({'toy_words':n,'characters':chars,'guard_hits':guards,'independent_discovery_packets':2,'detected_passages':[len(q['H']) for q in packets],'early_late_shift':8,'serialized_blocks':32,'serialized_S2_shift':256,'serialized_early_occupancy_shift':128,'writer_branches':'PASS'}))
