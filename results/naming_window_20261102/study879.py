from source879 import source,A870,T
from common879 import *
from laws879 import tape,configure,keybatch
from pipeline879 import *
BASES={'controls':879030000,'pilotA':879100000,'pilotB':879110000,'mainA':879200000,'grid':879300000,'confirmation':879400000}

def anchor(base,t):
 k=A870.A788.P787.makekey('I_ARC',{'IRREG_R6_3':base['ir']},t)
 k.update(tape_route='I_ARC',tape_hash=digest([k['S'],k['read'],k['actions'],k['tapes']]),naming=1)
 return k

def run(stage,n,slot=0,slots=1):
 checkpoint(stage+'_before_'+str(slot),n=n);tic=time.monotonic();folder=G/stage/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True)
 if stage in ['mainA','grid','confirmation']:
  try:
   with(D/'MAIN_START.json').open('x')as f:f.write(canon(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat())))
  except FileExistsError:pass
  main_start=datetime.datetime.fromisoformat(read(D/'MAIN_START.json')['utc'])
  assert(datetime.datetime.now(datetime.timezone.utc)-main_start).total_seconds()<2700,'combined main time limit'
  alloc=read(D/'ALLOCATION.json');assert alloc['A_powered']if stage=='mainA'else alloc['B_powered']or(stage=='grid'and not alloc['reachable'])
 selected=read(D/'SELECTION.json')['selected']if stage=='confirmation'else[]
 if stage in ['controls','pilotA','mainA']:arms=[c+'_'+t for c in ACELLS for t in TEXTS]
 elif stage in ['pilotB','grid']:arms=[c+'_SB3L'for c in GRID]+[c+'_SB3L'for c in ['WSUM','TABLE','OLD']]
 else:arms=[c+'_'+t for c in selected+['G3W3']for t in TEXTS]+[c+'_IARC'for c in selected+['G3W3']]
 if stage=='grid':arms=[a for a in arms if a.split('_')[0]not in alloc.get('cuts',[])]
 if stage=='confirmation'and'I_ARC'in alloc.get('cuts',[]):arms=[a for a in arms if not a.endswith('_IARC')]
 null_n=4 if stage=='controls'else 64 if stage=='pilotA'else 32 if stage=='pilotB'else 512 if stage in ['mainA','confirmation']else 0
 null_arms=[a for a in arms if 'K1_'in a]if stage in ['controls','pilotA','mainA']else[a for a in arms if not a.endswith('_IARC')and not a.startswith(('WSUM','TABLE','OLD'))]
 counts=collections.Counter();dropped=[];attempted=accepted=0
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n//slots:
   assert elapsed()<11600,'global research budget'
   batch=[]
   while len(batch)<min(8,n//slots-accepted):
    i=slots*(accepted+len(batch))+slot;t=BASES[stage]+slots*attempted+slot;attempted+=1
    try:ss={text:source(t,i,text)for text in TEXTS}
    except AssertionError as e:
     if 'no24'not in str(e):raise
     dropped.append(dict(trial=t,reason=str(e)));continue
    batch.append((t,i,ss))
   bb=keybatch([dict(trial=t,index=i,A=ss['SB3L']['A'])for t,i,ss in batch],folder/('keys'+str(accepted)))
   for base,(t,i,ss)in zip(bb,batch):
    tapes={(F,r):tape(base,F,r)for F in([0,1]if stage in ['controls','pilotA','mainA']else[1])for r in(['K','W']if stage in ['controls','pilotA','mainA']else['W'])}
    if stage=='confirmation':tapes[1,'IARC']=anchor(base,t)
    pairhash={}
    for arm in arms:
     c,text=arm.rsplit('_',1)
     if c.startswith('A'):
      k=configure(tapes[int(c[1]),c[2]],3,3*int(c[3]));group=c[:3]+text
      h=digest([k['S'],k['read'],k['actions'],k['tapes']]);assert group not in pairhash or pairhash[group]==h,'paired tapes changed';pairhash[group]=h
     else:
      k0=tapes[1,'IARC'if text=='IARC'else'W']
      k=configure(k0,int(c[1]),int(c[3]))if c.startswith('G')else configure(k0,3,3,{'WSUM':1,'TABLE':2,'OLD':3}[c])
     assert not k.get('not_built'),('NOT_BUILT',arm,k)
     p=packet(ss['SB3L'if text=='IARC'else text],k,arm,stage);validate_packet(p,full=stage=='controls')
     pf.write(canon(p)+'\n');rf.write(canon(row(p))+'\n');counts[arm]+=1
     if accepted<null_n//slots and arm in null_arms:
      q=null(p);validate_packet(q,full=stage=='controls');pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');counts[arm+'_NULL']+=1
    for s in ss.values():sf.write(canon(s)+'\n')
    accepted+=1
   for f in [pf,rf,sf]:f.flush()
   write(D/(stage.upper()+'_PROGRESS'+str(slot)+'.json'),dict(accepted=accepted,counts=dict(counts),seconds=time.monotonic()-tic,dropped=dropped))
   print('PROGRESS',stage,slot,accepted,round(time.monotonic()-tic,1),flush=True)
   limit=1500 if stage=='controls'else 1800 if stage.startswith('pilot')else 2700
   assert time.monotonic()-tic<limit,'stage time limit'
   if stage in ['mainA','grid','confirmation']:assert(datetime.datetime.now(datetime.timezone.utc)-main_start).total_seconds()<2700,'combined main time limit'
 write(D/(stage.upper()+'_RUN'+str(slot)+'.json'),dict(counts=dict(counts),n=n,seconds=time.monotonic()-tic,dropped=dropped))
 checkpoint(stage+'_complete_'+str(slot),seconds=time.monotonic()-tic,counts=dict(counts))
 if stage=='controls':write(D/'SOURCE_IMPORTS.json',dict(reads=sorted(__import__('source879')._reads),raw_eye_reads=0,raw_eye_hashes=0))
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else 0,int(sys.argv[4])if len(sys.argv)>4 else 1)
