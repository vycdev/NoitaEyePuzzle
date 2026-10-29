"""Clean-directory deterministic regeneration check after the output seal."""
import hashlib,json,pathlib,sys
A=pathlib.Path(sys.argv[1]);B=pathlib.Path(sys.argv[2]);seal=json.loads((A/'OUTPUT_SEAL.json').read_text());assert seal['status']=='SEALED'
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
files={}
for n in ('main.jsonl','main_summary.json'):
 a=pin(A/n);b=pin(B/n);assert a==b,(n,a,b);files[n]=a
(B/'REGEN_CHECK.json').write_text(json.dumps(dict(status='PASS',files=files),indent=2)+'\n');print('clean-directory cohort and table match',files)
