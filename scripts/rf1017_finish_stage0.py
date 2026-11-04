"""Complete pre-gate provenance and machine-price receipts."""
from rf1017_common import *
def main():
 clock('stage0_complete_before');pins=read(R/'PINS1017.json');pins['pre_final_wrapper_sha256']=pins['files']['scripts/rf1017_relation.py'];pins['files']['scripts/rf1017_relation.py']=sha(ROOT/'scripts/rf1017_relation.py');pins['final_wrapper_note']='Removed unused old power campaign and updated comments only; run/finite/known/make_return executable bodies unchanged except original finite replay seed retained.'
 p=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json';assert sha(p)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';pins['packet933']=dict(path=str(p.relative_to(ROOT)),sha256=sha(p),hashed_only=True,parsed=False);write(R/'PINS1017.json',pins)
 write(R/'EFFECTIVE_LABELS1017.json',{str(A):[dict(rank=z['rank'],labels=z['labels'])for z in read(G/f'EFFECTIVE_A{A}.json')]for A in[27,30]})
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'STAGE0_MANIFEST1017.json',dict(files=files,stage='before plants',reservation_metadata_sha256=sha(G/'RESERVATION_METADATA1017.json')));clock('stage0_checkpoint',books=[b['book']for b in read(R/'RESERVATIONS1017.json')['books']])
if __name__=='__main__':main()
