"""Authenticate exact puzzle assets; framed Eye packet is hashed, never parsed."""
from fl1024_common import *
def main():
 clock('stage0_pins_start');rows=[]
 roots=[ROOT/'results/finnish_relation_1022_20261104',ROOT/'results/hybrid_naming_1019_20261104',ROOT/'results/language_naming_1013_20261104',OLD]
 names=[['PRUNE1022.json','PINS1022.json','BUILD1022.json','GATE1022.json','GATE1022.md'],['HYBRID1019.json','PINS1019.json'],['MODELS1013.json'],['GATE1017.md','GATE_FREEZE1017.json','PINS1017.json']]
 for d,ns in zip(roots,names):
  for n in ns:
   p=d/n;rows.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for n in ['fr1022_relation.cpp','fr1022_prune.inc','hy1019_engine.cpp','hy1019_develop.py','alph971_null959.py','efrt959_port_native.cpp','efrt959_port_models.py','tq1011_certificate.py','rf1017_eye.py','rf1017_v3.py','rf1017_physical.py']:
  p=ROOT/'scripts'/n;rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
 f=read(OLD/'GATE_FREEZE1017.json');pr=read(roots[0]/'PRUNE1022.json')
 copies=[(roots[0]/'generated/engine_J',G/'engine_J',pr['engine_sha256']['J']),(roots[0]/'generated/baseline',G/'baseline',f['engine_sha256']),(roots[0]/'generated/null1022.dylib',G/'null1024.dylib',f['null_sha256'])]
 copies += [(roots[0]/'generated/tables'/f'{A}_M61_A4.actions',G/'tables'/f'{A}_M61_A4.actions',f['tables'][str(A)])for A in [27,30]]
 for A in [27,30]:
  p=roots[0]/'generated'/f'EFFECTIVE_A{A}.json';copies.append((p,G/p.name,sha(p)))
 for src,dst,h in copies:
  assert sha(src)==h;shutil.copy2(src,dst);rows.append(dict(path=str(src),sha256=h,owned=str(dst.relative_to(ROOT))))
 for m in read(roots[2]/'MODELS1013.json')['models']:
  p=Path(m['path']);assert sha(p)==m['sha256'];rows.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 p=OLDROOT/read(OLD/'PINS1017.json')['packet933']['path'];h=sha(p);assert h=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';rows.append(dict(path=str(p),sha256=h,hashed_only=True,parsed=False))
 write(R/'PINS1024.json',dict(start_utc=START.isoformat(),files=rows,worker_limit=1,conservative_machine_minutes=210,closeout_reserved_minutes=20,raw_eye_read=False,development_only_exposed_books=[52999,51790,74577,50443,78723]));clock('stage0_pins_done')
if __name__=='__main__':main()
