print('768_COHORT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from io768 import *
from kernel768 import *
import random,subprocess
BOOKS=None;CHANNEL=None
def books():
 global BOOKS
 if BOOKS is None:
  BOOKS=read('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
  for b in BOOKS:
   lookup={x:i for i,x in enumerate(b['alphabet'])};b['seq']=[lookup[c] for c in b['text']]
   seq=np.array(b['seq'],np.int32);prefix=np.r_[0,np.cumsum(seq[1:]==seq[:-1])];b['valid_starts']={n:np.flatnonzero(prefix[n-1:]-prefix[:len(seq)-n+1]==0).tolist() for n in set(L)}
   assert all(b['valid_starts'].values()),(b['book'],{n:len(x) for n,x in b['valid_starts'].items()})
 return BOOKS
def book_for(index):
 lang='en' if index%2==0 else 'fi';bs=[b for b in books() if b['language']==lang];return bs[(index//2)%len(bs)]
def source(trial,index):
 b=book_for(index);rng=random.Random(int(digest([768000000,'source',trial]),16));v=b['seq']
 for attempt in range(10000):
  starts=[rng.choice(b['valid_starts'][n]) for n in L];pt=[v[s:s+n] for s,n in zip(starts,L)];opening=pt[6][:20];pt[7][:20]=opening;pt[8][:20]=opening
  pt[7][67:110]=pt[6][64:107];pt[8][57:100]=pt[6][56:99]
  if all(x!=y for s in pt for x,y in zip(s,s[1:])):break
 else:raise RuntimeError('source joins rejected10000')
 assert pt[6][64:107]==pt[7][67:110] and pt[6][56:99]==pt[8][57:100]
 return dict(trial=trial,index=index,book=b['book'],language=b['language'],A=len(b['alphabet']),pt=pt,attempt=attempt+1,starts=starts)
def edited(s,h):
 rng=random.Random(int(digest([768000000,'edits',s['trial'],h]),16));pt=[x[:] for x in s['pt']];state=[x[:] for x in pt];fresh={};edits=[]
 if h=='H0':return pt,state,fresh,edits
 n=5 if h=='ISLAND' else 1 if h=='I1' else int(h[-1]);body=rng.choice([6,7,8]);lo,hi={6:(56,107),7:(67,110),8:(57,100)}[body];margin=math.ceil((hi-lo)/8);positions=list(range(lo+margin,hi-margin))
 if h=='ISLAND':
  p=rng.choice([x for x in positions if x+4<hi-margin]);pos=list(range(p,p+5))
 else:pos=rng.sample(positions,n)
 if h=='I1':
  p=pos[0];a=rng.choice([a for a in range(s['A']) if a not in pt[body][p-1:p+1]]);pt[body]=pt[body][:p]+[a]+pt[body][p:-1];edits=[dict(body=body,position=p,insertion=a)]
 else:
  for p in sorted(pos):
   old=pt[body][p];a=rng.choice([a for a in range(s['A']) if a not in [old,pt[body][p-1],pt[body][p+1]]]);pt[body][p]=a;edits.append(dict(body=body,position=p,old=old,new=a))
  if h.startswith('FM'):
   for p in pos:
    perm=list(range(83));rng.shuffle(perm);fresh[body,p]=perm
 if not h.startswith('NS'):state=[x[:] for x in pt]
 assert all(x!=y for seq in pt for x,y in zip(seq,seq[1:]))
 return pt,state,fresh,edits
def encode(k,pt,state,fresh):
 global CHANNEL
 if CHANNEL is None:
  CHANNEL=C.CDLL(str(G/'channel768.dylib'));CHANNEL.channel768.argtypes=[C.c_void_p]*2+[C.c_int]+[C.c_void_p]*4+[C.c_int]*3+[C.c_void_p]*2
 ct=[]
 for body,seq in enumerate(pt):
  if seq==state[body] and not any(b==body for b,p in fresh):ct.append(codec(k,seq));continue
  fs=[-1]*(83*len(seq))
  for (b,p),perm in fresh.items():
   if b==body:fs[83*p:83*(p+1)]=perm
  out=ints([0]*len(seq));CHANNEL.channel768(ints(seq),ints(state[body]),len(seq),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),k['d'],int(k['kind']=='RAIL'),ints(fs),out);ct.append(list(out))
 return ct
def make_keys(stage,n,base):
 folder=G/stage;folder.mkdir(exist_ok=True);jobs=[dict(trial=base+i,index=i,A=len(book_for(i)['alphabet'])) for i in range(n)];jobfile=folder/'key_jobs.json';jobfile.write_text(canon(jobs));out=folder/'keys.jsonl'
 if not out.exists():
  # Unedited pinned constructor; single Node worker, awaited, pipe stdin.
  cmd=['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(G/'tmp'),str(OLD/'keys759.cjs'),str(jobfile),str(out),str(folder/'key_pins.json')]
  p=subprocess.run(cmd,input='',text=True,capture_output=True);(folder/'keys.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-1000:]
 return {q['trial']:q for q in rows(out)}
def physical_control(k,pt,state,fresh,ct):
 # Independent inverse-label path, plus unedited759 inverse-location one-step
 # decode at each nonstandard channel transition. Fixtures are not legal machines.
 chars=0
 for body,(seq,acts,cipher) in enumerate(zip(pt,state,ct)):
  if seq==acts and not any(b==body for b,p in fresh):assert codec(k,seq)==cipher and codec(k,cipher,True)==seq;chars+=len(seq);continue
  pos=[k['deck'].index(x) for x in range(83)];q=[-1]*k['d'];inverse=[[U.index(x) for x in range(83)] for U in k['actions']+[k['S']]]
  for t,(a,c) in enumerate(zip(seq,cipher)):
   shift=sum(x+1 for x in q if x>=0);sites=[2*((z+shift)%41) for z in range(len(k['read']))] if k['kind']=='RAIL' else k['read'];assert pos[c]==sites[a];assert sites.index(pos[c])==a
   deck=[pos.index(p) for p in range(83)];one={**k,'deck':deck,'read':sites,'d':0,'kind':'K0'};assert codec(one,[c],True)==[a] and codec(one,[a])==[c]
   old=q[0] if q else acts[t];pos=[inverse[len(k['read']) if old<0 else old][p] for p in pos]
   if (body,t) in fresh:
    inv=[fresh[body,t].index(x) for x in range(83)];pos=[inv[p] for p in pos]
   if q:q=q[1:]+[acts[t]]
   chars+=1
 return chars
def controls():
 clock('stage2_kernel_precohort_controls_start');keys=make_keys('precohort',2,768010000);checks=[]
 for i,t in enumerate(keys):
  s=source(t,i)
  for m,h in itertools.product(MACHINES,HYP):
   pt,acts,fresh,ed=edited(s,h);ct=encode(keys[t]['keys'][m],pt,acts,fresh);n=physical_control(keys[t]['keys'][m],pt,acts,fresh,ct);r=analyze(ct);checks.append(dict(trial=t,machine=m,hypothesis=h,characters=n,stats=digest(r)))
 save('CODEC_SOURCE_CONTROLS.json',dict(all_pass=True,checks=checks,source_geometry=True,no_doubles=True,NS_FM_nonmachine_channels=True,separate759_one_step_physical=True))
 names=['source_copy_geometry_and_no_doubles','key_constructor_and_book_rotation','all11_channels_physical_reencrypt_and759_decode'];checklist=[x for x in read(D/'CONTROL_CHECKLIST.json') if x['name'] not in names];checklist.extend([dict(name=n,role='VERDICT',status='DONE',receipt='CODEC_SOURCE_CONTROLS.json',sha256=sha(D/'CODEC_SOURCE_CONTROLS.json')) for n in names]);save('CONTROL_CHECKLIST.json',checklist)
 save('PRE_COHORT_SEAL.json',dict(utc=clock('stage2_precohort_seal')['utc'],checklist=sha(D/'CONTROL_CHECKLIST.json'),ledger=sha(D/'CONTROL_LEDGER.json'),code={p.name:sha(p) for p in [D/'io768.py',D/'kernel768.py',D/'cohort768.py',D/'channel768.cpp']},protocol=sha(D/'PROTOCOL.json'),forecast=sha(D/'FORECAST_BEFORE_PILOT.json')))
def run(stage,n,base):
 clock(stage+'_start');assert (D/'PRE_COHORT_SEAL.json').exists();keys=make_keys(stage,n,base);folder=G/stage;timing=collections.Counter();start=time.monotonic();rs=[]
 with (folder/'rows.jsonl').open('x') as rf,(folder/'packets.jsonl').open('x') as pf:
  for index in range(n):
   trial=base+index;t=time.monotonic();s=source(trial,index);timing['source']+=time.monotonic()-t
   for h in HYP:
    pt,acts,fresh,ed=edited(s,h)
    for m in MACHINES:
     key=keys[trial]['keys'][m];t=time.monotonic();ct=encode(key,pt,acts,fresh);timing['encode']+=time.monotonic()-t;t=time.monotonic();r=analyze(ct);timing['analyze']+=time.monotonic()-t
     q=dict(trial=trial,index=index,machine=m,hypothesis=h,stage=stage,language=s['language'],book=s['book'],source_hash=digest(s),key_hash=digest(key),cipher_hash=digest(ct),edit_hash=digest(ed),object_hash=digest([s,key,pt,acts,[[b,p,v] for (b,p),v in fresh.items()],ed,ct]));row={**{k:v for k,v in q.items() if k not in ['source_hash','key_hash','cipher_hash','edit_hash']},**r};rs.append(row);rf.write(canon(row)+'\n');pf.write(canon(q)+'\n')
   if (index+1)%16==0:rf.flush();pf.flush();clock(stage+'_checkpoint',blocks=index+1,rows=len(rs),elapsed=time.monotonic()-start)
 table=tables(rs,n,stage);save(stage.upper()+'_TABLES.json',table);save(stage.upper()+'_TIMING.json',dict(n=n,seconds=time.monotonic()-start,components=dict(timing),rows=len(rs)));clock(stage+'_complete',n=n,rows=len(rs));return rs,table
def pilot_gate(rs):
 out={};active=[]
 for m in MACHINES:
  values=lambda h,k:[r[k] for r in rs if r['machine']==m and r['hypothesis']==h and r[k] is not None]
  ax=auc(values('H0','X'),values('S2','X'));rv=[values(h,'rho') for h in ['S2','FM2']];ar=auc(*rv) if all(rv) else None;passed=ax>=.8 and ar is not None and ar>=.8
  out[m]=dict(X_AUC=ax,rho_AUC=ar,rho_counts={h:len(values(h,'rho')) for h in ['S2','FM2']},pass_gate=passed,compatibility='RUN' if passed else 'NOT_RUN')
  if passed:active.append(m)
 save('PILOT_POWER.json',dict(cells=out,active=active,label='UNPOWERED' if not active else 'POWERED',gate='Both >=.80, no rare-count gate'))
 st=state();st.update(active=active,complete=not bool(active));seal_state(st)
 timing=read(D/'PILOT_TIMING.json');save('MAIN_FORECAST.json',dict(pilot_seconds=timing['seconds'],components={k:v*8 for k,v in timing['components'].items()},forecast_total_seconds=timing['seconds']*8,allocation=1024,active=active))
 clock('pilot_gate_complete',power=out,active=active)
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='pilot':
  rs,table=run('pilot',128,768040000);pilot_gate(rs)
 elif sys.argv[1]=='main':
  assert state()['active'];run('main',int(sys.argv[2]) if len(sys.argv)>2 else 1024,768200000)
