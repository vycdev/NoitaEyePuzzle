"""Authenticate earlier artifacts and exactly replay four historical puzzle calls."""
from fr1022_common import *
def main():
 clock('stage0_start');pins=read(OLD/'PINS1017.json');f=read(OLD/'GATE_FREEZE1017.json')
 files=['scripts/rf1017_relation.cpp','scripts/rf1017_relation.py','scripts/tf1016_relation.cpp','scripts/tf1016_relation.py','scripts/rf1017_physical.py','scripts/tq1011_certificate.py','scripts/m74g_1014_v3.py','scripts/rf1017_v3.py','scripts/rf1017_eye.py','scripts/rf1017_nulls.py','scripts/alph971_null959.py','scripts/efrt959_port_native.cpp','scripts/efrt959_port_models.py','scripts/jb1008_engine.cpp','results/relation_forms_1017_20261104/RELATION_FINITE1017.json','results/relation_forms_1017_20261104/EFFECTIVE_MENU1017.json','results/relation_forms_1017_20261104/EFFECTIVE_LABELS1017.json','results/relation_forms_1017_20261104/GATE1017.md','results/relation_forms_1017_20261104/GATE_FREEZE1017.json']
 rows=[]
 for n in files:
  p=ROOT/n;assert p.is_file(),n;h=sha(p)
  if n in pins['files']:assert h==pins['files'][n]
  if n in f['scripts']:assert h==f['scripts'][n]
  rows.append(dict(path=n,sha256=h,bytes=p.stat().st_size))
 assert sha(ROOT/'scripts/tq1011_certificate.py')==read(ROOT/'results/tolerant_forms_1016_20261104/PINS1016.json')['files']['scripts/tq1011_certificate.py']
 for src,dst,h in [(OG/'relation_engine',G/'baseline',f['engine_sha256']),(OG/'null1017.dylib',G/'null1022.dylib',f['null_sha256'])]+[(OG/'tables'/f'{A}_M61_A4.actions',G/'tables'/f'{A}_M61_A4.actions',f['tables'][str(A)])for A in[27,30]]:
  assert sha(src)==h;shutil.copy2(src,dst);assert sha(dst)==h;rows.append(dict(path=str(src),owned=str(dst.relative_to(ROOT)),sha256=h,bytes=src.stat().st_size))
 for A in[27,30]:
  p=OG/f'EFFECTIVE_A{A}.json';h=next(z['sha256']for z in read(OLD/'EFFECTIVE_MENU1017.json')['arms']if z['A']==A);assert sha(p)==h;shutil.copy2(p,G/p.name);rows.append(dict(path=str(p),sha256=h,bytes=p.stat().st_size))
 packet=OLDROOT/pins['packet933']['path'];assert sha(packet)==pins['packet933']['sha256'];rows.append(dict(path=str(packet),sha256=sha(packet),hashed_only=True,parsed=False))
 write(R/'PINS1022.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=rows,raw_eye_read=False,worker_limit=1,machine_minutes=200,closeout_reserved_minutes=20,input_scope='named 1016/1017 and 1008/1011/959 artifacts only; no 1019-1021 execution or content beyond reservation metadata; 933 hash only'))
 jobs=read(OG/'GATE_A27_rows.json');names=[next(z['name']for z in jobs if z['hits'])]+[z['name']for z in read(OG/'GATE_A30_rows.json')];replays=[]
 for name in names:
  ip=G/'inputs'/f'S0_{name}.in';shutil.copy2(OG/'inputs'/f'{name}.in',ip);A=30 if'A30'in name else 27
  s,hs=execute(f'S0_{name}',ip,A=A);prior=OG/'outputs'/f'{name}.jsonl';assert nonclock(records(prior))==nonclock(records(G/'outputs'/f'S0_{name}.jsonl')),name
  replays.append(dict(name=name,A=A,exact_nonclock=True,historical_output_sha256=sha(prior),**{k:s[k]for k in['input_sha256','output_sha256','seconds','nodes','hits']}))
 write(R/'REPLAY1022.json',dict(passed=True,calls=replays,gate_credit=False));clock('stage0_done',passed=True)
if __name__=='__main__':main()
