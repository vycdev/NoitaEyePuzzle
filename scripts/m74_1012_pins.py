from m74_1012_common import *
import shutil,importlib.util

def main():
 clock('stage0_pins_before')
 p=read(ROOT/'results/finnish_natural_1004_20261104/PINS1004.json');rows={}
 for name,v in p['files'].items():
  path=ROOT/name;assert sha(path)==v['sha256'],name
  rows[name]=dict(sha256=sha(path),bytes=path.stat().st_size)
 cert=read(ROOT/'results/natural_redteam_1010_20261104/PINS1010.json')
 for name in ['scripts/fn1004_tree.py','scripts/kt1000_menu.py']:
  expected=cert['files'][str(ROOT/name)]['sha256'];assert sha(ROOT/name)==expected;rows[name]=dict(sha256=expected,bytes=(ROOT/name).stat().st_size)
 original=read(ROOT/'results/natural_redteam_1010_20261104/ORIGINAL_PINS1010.json')
 for v in original['files']:
  name=Path(v['path']).name
  if v['type']=='frozen original menu':continue
  path=Path(v['path']);assert sha(path)==v['sha256'],str(path)
  rows[str(path)]=dict(sha256=sha(path),bytes=path.stat().st_size)
  dest=G/('tables/'+name if name.endswith('.actions')else name);shutil.copyfile(path,dest)
  if name.startswith('engine'):dest.chmod(0o755)
 packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 assert sha(packet)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 rows[str(packet)]=dict(sha256=sha(packet),bytes=packet.stat().st_size,parsed=False)
 for src,dest in [('fpm991_engine.cpp','engine27.cpp'),('a30fn993_engine.cpp','engine30.cpp'),('m72_1002_physical.py','physical.py'),('fn1004_tree.py','tree.py'),('m72_1002_models.py','models.py')]:
  s=(ROOT/'scripts'/src).read_text();s=s.replace('from fn1004_common import *','from m74_1012_common import *').replace('from m72_1002_common import *','from m74_1012_common import *')
  (ROOT/'scripts'/('m74_1012_'+dest)).write_text(s)
 write(R/'PINS1012.json',dict(start_utc=START.isoformat(),files=rows,eye_packet_hashed_only=True,cert=sha(ROOT/'results/natural_redteam_1010_20261104/PIPELINE_CERT1010.md'),D1='m72_1002_counts.d1: alphabet bijection fixing space, preserve tree and equality pattern',D2='m72_1002_counts: natural-source canonical tree-compatible disjoint cribs, at least ceil(real/10)',workers=1))
 # Select a completed historical gate truth solely by its saved call metadata.
 old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/finnish_natural_1004_20261104/generated')
 row=next(json.loads(s)for s in(old/'calls1004.jsonl').read_text().splitlines()if json.loads(s)['name'].startswith('GATE_')and json.loads(s)['hits']==1 and json.loads(s)['exhaustive'])
 ip=old/'inputs'/(row['name']+'.in');op=old/'outputs'/(row['name']+'.jsonl');assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256']
 out=G/'outputs/STAGE0_REPLAY.jsonl';newip=G/'inputs/STAGE0_REPLAY.in';shutil.copyfile(ip,newip)
 with newip.open()as fi,out.open('w')as fo:subprocess.run([str(G/f'engine{row["A"]}'),str(G/'tables'/('M61_A4'+('_A27'if row['A']==27 else'')+'.actions'))],stdin=fi,stdout=fo,check=True,timeout=90)
 oldhits=[json.loads(s)for s in op.read_text().splitlines()][:-1];newrows=[json.loads(s)for s in out.read_text().splitlines()];assert newrows[:-1]==oldhits
 for k in ['words','nodes','branches','hits','prefix_rejected','exhaustive','status']:assert newrows[-1][k]==row[k],k
 from m74_1012_physical import replay
 vals=list(map(int,newip.read_text().split()));it=iter(vals);N,A,B,base=[next(it)for _ in range(4)];[next(it)for _ in range(5)]
 for _ in range(4):n=next(it);[next(it)for _ in range(n)]
 [next(it)for _ in range(83)];ct=[]
 for _ in range(B):n,c=next(it),next(it);ct.append([next(it)for _ in range(n)]);[next(it)for _ in range(c)]
 for h in oldhits:assert replay('M61_A4',h['w'],h['q'],h['text'],ct,A)==1027
 write(R/'REPLAY1012.json',dict(passed=True,historical_name=row['name'],input_sha256=sha(newip),output_sha256=sha(out),exact_witness_match=True,exact_counters=True,physical_characters=1027,summary=newrows[-1]))
 clock('stage0_pins_replay_pass')
if __name__=='__main__':main()
