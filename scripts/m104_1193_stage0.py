"""Pins and reachable synthetic controls; no Eye byte access."""
from m104_1193_harness import *
from m104_1193_model import *
def bookids(x):
 out=set()
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ('book','book_id','pg')and isinstance(v,int):out.add(v)
   if k in ('books','used_books','reserved_books')and isinstance(v,list):out.update(z for z in v if isinstance(z,int))
   out.update(bookids(v))
 elif isinstance(x,list):
  for v in x:out.update(bookids(v))
 return out

def main():
 clock('stage0_before')
 meta=subprocess.check_output(['git','ls-files','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 meta=[p for p in meta if any(re.search(rf'(?:RESERVATIONS?|SOURCES){k}\.json$',p)for k in range(1180,1193)if k not in (1190,1192))]
 used=set();rows=[]
 for p in meta:
  x=read(ROOT/p);bs=bookids(x);used.update(bs);rows.append(dict(pin=pin(p),books=sorted(bs)))
 print('USED_BOOKS',sorted(used),flush=True)
 books=[dict(book=145,language='EN'),dict(book=11170,language='FI'),dict(book=219,language='EN',role='ranking_training')]
 assert all(x['book']not in used for x in books),('choose fresh book',used)
 write(R/'RESERVATIONS1193.json',dict(books=books,power_plants=list(range(1193500000,1193500004)),decoys_start=1193550000,parent_nulls=list(range(1193300000,1193300004)),random_start=1193600000,metadata=rows,forbidden_metadata_not_read=[1190,1192],freshness_scope='All accessible committed1180-1192reservation metadata except expressly forbidden1190/1192outputs. Their disjointness cannot be certified under the no-read rule; selected IDs are prospectively reserved here.'))
 old=ROOT/'results/coldecay_1186_20261108';prior=ROOT/'results/m1gate_1189_20261108'
 pins=[pin(old/n)for n in ('DECODER_FREEZE1186.json','GATE_FREEZE1186.json','OWNER_GATE1186.json','FREEZE1186.json')]+[pin(prior/n)for n in ('FREEZE1189M.json','MENU1189.json','PREFILTER_VALIDATION1189.json','FORM_BIGRAM_CERTIFICATE1189.json')]
 write(R/'PINS1193.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),prior=pins,packet_sha_metadata_only=SHA,engine=pin(ROOT/'generated/cd1186/cd1186_solver'),engine_source=[pin(ROOT/'scripts'/s)for s in ('cd1186_solver.cpp','cd1186_solver_fullfirst.cpp','cd1186_afhost.cpp')],prefilter=pin(ROOT/'scripts/mg1189_prefilter.py'),public_tree=TREE,mask=MASK,Eye_bytes_read=False))
 # Three independent own children prove exit, timeout and RSS kill paths.
 m0=child(['-c','import time; time.sleep(.6)'],3,'dummy_exit')
 m1=child(['-c','import time; time.sleep(10)'],.8,'dummy_timeout')
 rp=G/'logs/dummy_memory.monitor.json';lp=G/'logs/dummy_memory.log'
 with lp.open('w')as f:subprocess.run([PY,str(ROOT/'scripts/m104_1193_limit.py'),'--mode','libproc','--cap','5','--memory',str(32*1024**2),'--receipt',str(rp),'--','-c','import time; x=bytearray(80*1024**2); time.sleep(3)'],stdout=f,stderr=subprocess.STDOUT)
 mm=read(rp)
 with(R/'CHILDREN1193.jsonl').open('a')as f:f.write(json.dumps(mm|dict(tag='dummy_memory'))+'\n')
 assert m0['reason']=='EXIT'and m1['reason']=='TIME'and mm['reason']=='MEMORY'
 cfg=config(6);key,sig=draw(1193600000,cfg);rng=random.Random(1193600001);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 s=dict(config=cfg,ct=ct,supplied=key,sigma=sig,tau=key['tau'],crib=pt)
 o=call(s,120,'control_supplied');check(o,cfg,ct);assert o['status']=='SAT'and o['plaintext']==pt
 wrong=[0]*27;bad=replay(cfg,key|dict(tau=wrong),sig,pt);assert bad!=ct
 fault=call(s|dict(tau=wrong),120,'control_fault');assert fault['status']=='UNSAT'
 write(G/'answers/control.json',dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct))
 write(R/'CONTROLS1193.json',dict(status='PASS',supplied_correct=1027,proved_wrong_tau='UNSAT',wrong_tau_mismatch_cells=sum(a!=b for r,s in zip(ct,bad)for a,b in zip(r,s)),cap_each=120,supervisor=dict(exit=m0['reason'],timeout=m1['reason'],memory=mm['reason']),independent_physical_replay=True))
 Path(ROOT/'notes/MARATHON104_20261108.md').write_text('# MARATHON104 — step1193, lane3\n\nStarted '+START.isoformat()+'. Stage0 pins and reachable synthetic controls pass. No Eye bytes have been read.\n')
 clock('stage0_complete');checkpoint('stage0 pins reservations supervisor and supplied controls')
if __name__=='__main__':main()
