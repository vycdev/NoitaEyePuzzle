"""Pin and replay relation puzzle consumer; deduplicate immutable menus."""
from rf1017_common import *
from rf1017_relation import run,finite,known
from rf1017_freeze import entries
import shutil
OLD=ROOT/'results/tolerant_forms_1016_20261104'
def main():
 clock('stage0_before');build=read(OLD/'RELATION_BUILD1016.json');assert sha(G/'relation_engine')==build['binary_sha256'];assert sha(ROOT/'scripts/rf1017_relation.cpp')==sha(ROOT/'scripts/tf1016_relation.cpp')==build['source_sha256']
 files=['scripts/tf1016_relation.cpp','scripts/tf1016_relation.py','results/tolerant_forms_1016_20261104/RELATION_FINITE1016.json','results/marathon74_1012_20261104/MENU_FREEZE1012.json','scripts/rf1017_relation.cpp','scripts/rf1017_relation.py','scripts/rf1017_profile.cpp']
 write(R/'PINS1017.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files={n:sha(ROOT/n)for n in files},consumer_binary_sha256=sha(G/'relation_engine'),packet_sha256=read(OLD/'PINS1016.json')['packet_sha256'],packet_read=False,tables={str(A):sha(G/'tables'/f'{A}_M61_A4.actions')for A in[27,30]},null_sha256=sha(G/'null1017.dylib')))
 effective=[]
 for A in[27,30]:
  es=entries(A);groups={}
  for i,e in enumerate(es):groups.setdefault(canon(known(e,A)),[]).append(dict(rank=i,id=e['id'],kind=e['kind'],family=e['family']))
  rows=[dict(rank=i,known=json.loads(k),labels=v)for i,(k,v)in enumerate(groups.items())]
  write(G/f'EFFECTIVE_A{A}.json',rows);effective.append(dict(A=A,original=len(es),effective=len(rows),labels=dict(collections.Counter(z['kind']for row in rows for z in row['labels'])),by_label_presence={k:sum(any(z['kind']==k for z in row['labels'])for row in rows)for k in['real','D1','D2']},sha256=sha(G/f'EFFECTIVE_A{A}.json')))
 write(R/'EFFECTIVE_MENU1017.json',dict(arms=effective,free_positions={'0':list(range(24,28)),'1':list(range(24,28)),'2':list(range(24,30))},ordering='first original union occurrence; all original labels retained'))
 n='REL_POWER_A30_p0_00';ip=OLD/'generated/inputs'/(n+'.in');op=OLD/'generated/outputs'/(n+'.jsonl');dst=G/'outputs/REPLAY1016.jsonl';shutil.copy2(ip,G/'inputs/REPLAY1016.in')
 with ip.open()as fi,dst.open('w')as fo:subprocess.run([str(G/'relation_engine'),str(G/'tables/30_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=320)
 a=[json.loads(s)for s in op.read_text().splitlines()];b=[json.loads(s)for s in dst.read_text().splitlines()];assert [{k:v for k,v in z.items()if not k.endswith('seconds')}for z in a]==[{k:v for k,v in z.items()if not k.endswith('seconds')}for z in b]
 write(R/'REPLAY1017.json',dict(passed=True,name=n,input_sha256=sha(ip),historical_output_sha256=sha(op),output_sha256=sha(dst),exact_nonclock=True,gate_credit=False))
 finite();clock('stage0_profile_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rf1017_profile.cpp'),'-o',str(G/'profile_engine')],check=True)
 z=(OLD/'generated/inputs/REL_POWER_A27_p1_00.in').read_text().split();assert z[4]=='300';z[4]='900';p=G/'inputs/PROFILE78723.in';p.write_text(' '.join(z)+'\n')
 with p.open()as fi,(G/'outputs/PROFILE78723.jsonl').open('w')as fo,(G/'outputs/PROFILE78723.stderr').open('w')as fe:subprocess.run([str(G/'profile_engine'),str(G/'tables/27_M61_A4.actions')],stdin=fi,stdout=fo,stderr=fe,check=True,timeout=930)
 words=[];depth=[]
 for line in(G/'outputs/PROFILE78723.stderr').read_text().splitlines():
  x=line.split()
  if x[0]=='WORD':words.append(dict(w=list(map(int,x[1:3])),seconds=float(x[3]),nodes=int(x[4])))
  else:depth.append(dict(named=int(x[1]),nodes=int(x[2]),choices=int(x[3])))
 raw=[json.loads(t)for t in(G/'outputs/PROFILE78723.jsonl').read_text().splitlines()]
 write(R/'CAP_ANATOMY1017.json',dict(book=78723,development_only=True,cap_seconds=900,summary=raw[-1],keywords=words,depth=depth,profile_source_sha256=sha(ROOT/'scripts/rf1017_profile.cpp'),profile_binary_sha256=sha(G/'profile_engine'),input_sha256=sha(p),output_sha256=sha(G/'outputs/PROFILE78723.jsonl'),diagnostic='same traversal with counters by number of bound naming entries; no heuristic change; timing overhead disclosed'))
 clock('stage0_profile_done')
if __name__=='__main__':main()
