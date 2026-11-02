from common904 import *
import subprocess
checkpoint('stage0_before');t=time.monotonic();files=[]
for base,names in [(S,['independent898.py','search898.cpp','checker898.py','source759_898.cpp','detect759_898.cpp']), (OLD,['BOOKS.json','common902.py','source902.py','books902.py','PINS.json']), (ROOT/'results/k0_redteam_dose_20261102',['reuse881.py','plans881.py','common881.py','pretext881.py']), (ROOT/'results/grammar_map_20261102',['anchors_sb871.py','sb871.py'])]:
 for name in names:
  p=base/name;rel=str(p.relative_to(ROOT));b=p.read_bytes();assert b==subprocess.check_output(['git','show','HEAD:'+rel]);files.append(dict(path=rel,bytes=len(b),sha256=sha(p),committed_byte_match=True))
for name in [f'pg{bid}.txt' for a,sets in SETS.items() for ids in sets.values() for bid in ids]+['REAL27.json','REAL30.json','NONE.json','lm27.npy','lm30.npy','lex27.json','lex30.json']+[f'{kind}{bid}.{ext}' for a,sets in SETS.items() for ids in sets.values() for bid in ids for kind,ext in [('text','txt'),('seq','npy')]]:
 p=O/name;files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),reuse='unchanged902'))
for n in ['REAL27','REAL30','NONE']:write(G/(n+'.json'),read(O/(n+'.json')))
write(R/'PINS.json',dict(base_commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),files=files,raw_eye_reads=0,private_reads=0,historical_answers=0,plan_reuse='902 serialized plans built by unchanged881/871 builders; no raw site receipts reopened',owner_gate='98% plus proven ciphertext equivalence; 3/4; every message re-encrypts; matched nulls unreadable',books_manifest_sha256=sha(OLD/'BOOKS.json')))
charge('stage0_pins',time.monotonic()-t);checkpoint('stage0_complete',files=len(files))
