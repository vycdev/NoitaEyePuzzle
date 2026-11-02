"""Two disjoint serial numerical slots, paired sources before any key draw."""
from adapter866 import *
from law866 import audit,geometry
from decision866 import validate,finalizer,render
def run(slot,stage,n):
 checkpoint(stage+f'_before_part{slot}',n=n);start=time.monotonic()
 if stage not in ['rehearsal']:assert read(D/'CONTROLS.json')['passed']
 if stage=='main':assert read(D/'POWER.json')['pass']
 folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True)
 assert not(folder/'rows.jsonl').exists(), 'preserve rows'
 report=stage=='report';arms=REPORT if report else PRIMARY+(REPORT if stage=='rehearsal' else [])
 nulln=8 if stage=='rehearsal' else 64 if stage=='pilot' else 1024 if stage=='main' else 0
 base={'rehearsal':866010000,'pilot':866100000,'main':866200000,'report':866400000}[stage]
 counts=Counter();accepted=attempted=0;drops=[];timing=Counter();caps=[]
 with(folder/'rows.jsonl').open('x') as rf,(folder/'packets.jsonl').open('x') as pf,(folder/'sources.jsonl').open('x') as sf,(folder/'geometry.jsonl').open('x') as gf:
  while accepted<n//2:
   assert C866.elapsed()<13900, 'time limit'
   batch=[]
   while len(batch)<min(32,n//2-accepted):
    i=2*attempted+slot;t=base+i;ss={};tic=time.monotonic()
    for a in arms:
     if kind(a) not in ss:ss[kind(a)]=source(t,i,a)
    timing['source']+=time.monotonic()-tic;attempted+=1
    bad={name:T.no24(s['pt']) for name,s in ss.items() if T.no24(s['pt']) is not None}
    if bad:drops.append(dict(trial=t,index=i,reasons=bad,all_cells=True,encoder_calls=0));continue
    batch.append((t,i,ss))
   tic=time.monotonic()
   kk=keys([dict(trial=t,index=i,A=next(iter(ss.values()))['A'],pc=report or stage=='rehearsal') for t,i,ss in batch],folder/f'keys{accepted}')
   timing['keys']+=time.monotonic()-tic
   for t,i,ss in batch:
    basekeys=kk[t]['keys']
    for a in arms:
     k=makekey(a,basekeys,t)
     if k.get('not_built'):
      caps.append(dict(trial=t,id=a,key=k));write(D/(stage.upper()+f'_CAPS_PART{slot}.json'),caps);raise RuntimeError('capped key: no missing-as-zero or key redraw')
     if a.startswith('K0P'):
      audit(k)
      if a.endswith('F1L'):gf.write(canonical(dict(trial=t,id=a,language='en' if slot==0 else 'fi',**geometry(k)))+'\n')
     tic=time.monotonic();p=packet(ss[kind(a)],k,a,stage);r=measure(p);timing['encode_detect_reduce']+=time.monotonic()-tic
     assert r['doubles']==0
     pf.write(canonical(p)+'\n');rf.write(canonical(r)+'\n');counts[a]+=1
     if a in NULL_PARENTS and accepted<nulln//2:
      tic=time.monotonic();pn=null(p);rn=measure(pn);timing['null']+=time.monotonic()-tic
      assert rn['doubles']==0;pf.write(canonical(pn)+'\n');rf.write(canonical(rn)+'\n');counts[a+'_NULL']+=1
    for s in ss.values():sf.write(canonical(s)+'\n')
    accepted+=1
   rf.flush();pf.flush();gf.flush();sf.flush()
   write(D/(stage.upper()+f'_PROGRESS_PART{slot}.json'),dict(accepted=accepted,attempted=attempted,counts=dict(counts),seconds=time.monotonic()-start,timing=dict(timing)))
   print('866_PROGRESS',stage,slot,accepted,round(time.monotonic()-start,2),flush=True)
 expected={a:n//2 for a in arms};expected.update({a+'_NULL':nulln//2 for a in NULL_PARENTS if a in arms})
 rr=[json.loads(l) for l in(folder/'rows.jsonl').open()];plans={kind(a):digest(B782.plan782(sourcearm(a))) for a in PRIMARY}
 validate(rr,expected,stage,plans)
 if stage=='rehearsal':
  pp=[json.loads(l) for l in(folder/'packets.jsonl').open()];result=finalizer(rr,expected,stage,plans,pp);assert result['label']!='FAILED_CONTROL';assert json.loads(render(result))==result
 write(D/(stage.upper()+f'_COUNTS_PART{slot}.json'),dict(expected=expected,actual=dict(counts),seconds=time.monotonic()-start,timing=dict(timing),attempted=attempted,drops=drops,cap_hits=len(caps)))
 checkpoint(stage+f'_complete_part{slot}',counts=dict(counts),seconds=time.monotonic()-start)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
