"""Read only historical inputs; compile and replay in step 1001 storage."""
from tol1001_common import *
def main():
 clock('stage0_before');pins=[];replays=[]
 specs=[(27,'free_prior_menu_991_20261104','d9a626ca6322ecdc1b33537b38f98d76b2eb22c0','fpm991','gatev2_M61_A4_0.json','GATEV2'),(30,'a30_free_naming_993_20261104','4819fec91500035a1856e1f990af02e9239fff84','a30fn993','gate_M61_A4_0.json','GATE')]
 for A,folder,commit,prefix,packet,tag in specs:
  for suffix in ['engine.cpp','models.py','physical.py','search.py','common.py']:
   p=f'scripts/{prefix}_{suffix}'
   filecommit=subprocess.check_output(['git','log','-1','--format=%H','--',p],text=True).strip()
   raw=subprocess.check_output(['git','show',filecommit+':'+p]);assert (ROOT/p).read_bytes()==raw,('PIN MISMATCH',p)
   frozen=read(ROOT/'results'/folder/('FREEZE991_V2.json'if A==27 else'FREEZE993.json'))
   assert sha(ROOT/p)==frozen['scripts'][p],('FREEZE PIN MISMATCH',p)
   pins.append(dict(path=p,commit=filecommit,sha256=sha(ROOT/p),byte_identical=True,frozen_hash_identical=True))
  old=LANE2/'results'/folder/'generated';answer=read(old/'answers'/packet)
  name=f'{tag}_M61_A4_p0_m{answer["hidden_index"]:04d}'
  ip=old/'inputs'/(name+'.in');op=old/'outputs'/(name+'.jsonl');table=old/'tables'/'M61_A4.actions'
  binary=G/f'exact{A}';subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/f'scripts/{prefix}_engine.cpp'),'-o',str(binary)],check=True,capture_output=True)
  out=subprocess.check_output([str(binary),str(table)],input=ip.read_bytes(),timeout=90)
  dest=G/'outputs'/f'pin{A}.jsonl';dest.write_bytes(out)
  original=op.read_bytes().splitlines();actual=out.splitlines();assert original[:-1]==actual[:-1],('WITNESS REPLAY',A)
  a=json.loads(original[-1]);b=json.loads(actual[-1]);a.pop('seconds');b.pop('seconds');assert a==b,('SUMMARY REPLAY',A,a,b)
  assert b['hits']>0
  replays.append(dict(A=A,input=str(ip),input_sha256=sha(ip),historical_output_sha256=sha(op),replay_output_sha256=sha(dest),witness_bytes_identical=True,summary_except_clock_identical=True,**b))
 write(R/'PINS1001.json',dict(pins=pins,replays=replays));clock('stage0_checkpoint',pins=len(pins),replays=len(replays))
if __name__=='__main__':main()
