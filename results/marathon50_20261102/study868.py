from common868 import *
from metrics868 import measure,detect
from recount868 import check,recount
from codec868 import make_key,encode
from decoder868 import decode
from generator868 import draw as potts
from source868 import generate,plan,BOOKPATH
from null868 import draw as null
from report868 import reduce,render
import copy

def observe(S,trial,arm,stage,extra=None):
 r,H=measure(S);fields=check(S,r,H)
 return dict(trial=trial,arm=arm,stage=stage,recount_fields=fields,**r,**(extra or {})),H

def save_result(rows,screen,stage,n):
 result=reduce(rows,screen,stage,n);write(D/f'{stage.upper()}_{screen}.json',result);(D/f'{stage.upper()}_{screen}.md').write_text(render(result));return result

def controls():
 clock('controls_before');checks=[];rows=[]
 for t in range(8):
  A=27 if t%2==0 else 30;k=make_key(seed('controls',t),A);rng=random.Random(seed('controls-text',t));pt=[rng.randrange(A)for _ in range(136)]
  for flag in [False,True]:
   ct,_=encode(pt,k,flag);assert decode(ct,k,flag)==pt;assert all(a!=b for a,b in zip(ct,ct[1:]));checks.append('roundtrip')
   rho=list(range(83));rng.shuffle(rho);kk=copy.deepcopy(k);kk['deck']=[rho[c]for c in k['deck']]
   assert encode(pt,kk,flag)[0]==[rho[c]for c in ct];checks.append('label_covariance')
 for t in range(2):
  S=potts(seed('control-potts',t),bool(t));r,H=observe(S,t,'POTTS','control');rows.append(r);checks.append('independent_full_count')
  S2,nul=null(S,H,t,'control');rr,hh=observe(S2,t,'POTTS_NULL','control',dict(null=nul));rows.append(rr);checks.append('real_null_path')
 # A complete report fixture with the actual source->codec->observer->recount.
 for t in range(2):
  source=generate(seed('control-source',t),t);assert not source['reject_no24'];k=make_key(seed('control-key',t),source['A'])
  for flag,a in [(True,'QUARANTINE'),(False,'I_ARC')]:
   S=[encode(p,k,flag)[0]for p in source['pt']];assert [decode(c,k,flag)for c in S]==source['pt']
   r,H=observe(S,t,a,'control');rows.append(r)
   nn,nul=null(S,H,t,a);rr,hh=observe(nn,t,a+'_NULL','control',dict(null=nul));rows.append(rr)
 ar=[r for r in rows if r['arm'].startswith(('QUARANTINE','I_ARC'))];z=reduce(ar,'A','control',2);text=render(z);assert text.count('\n')==6
 assert z['groups']['QUARANTINE']['n']==2;checks.append('full_actual_report')
 # Functional faults must be rejected by the actual observers/reducer, not a hash.
 faults=[]
 bad=copy.deepcopy(ar);bad[0]['gap_counts'][0]+=1
 try:
  # Validate changed measurement using an actual independent full packet recount.
  r0=next(r for r in ar if r['arm']=='QUARANTINE'and r['trial']==1)
  ct=[encode(p,k,True)[0]for p in source['pt']];r,H=measure(ct);r['gap_counts'][0]+=1;check(ct,r,H)
 except AssertionError:faults.append('gap_counter_plus_one')
 try:reduce(ar[:-1],'A','control',2)
 except AssertionError:faults.append('missing_null_row')
 try:
  wrong=copy.deepcopy(ar);wrong[0]['stage']='wrong';reduce(wrong,'A','control',2)
 except AssertionError:faults.append('stage_misjoin')
 # Decoder must reject or disagree after one physical read mapping is corrupted.
 mutated=copy.deepcopy(k);mutated['read'][0],mutated['read'][1]=mutated['read'][1],mutated['read'][0]
 try:wrongpt=[decode(c,mutated,True)for c in ct];caught=wrongpt!=source['pt']
 except(ValueError,KeyError):caught=True
 assert caught;faults.append('physical_reader_swap')
 assert len(faults)==4
 write(D/'CONTROLS.json',dict(status='PASS',checks=dict(collections.Counter(checks)),faults_rejected=faults,report_fixture=z))
 checkpoint('controls_complete',checks=len(checks),faults=4)

def run(screen,stage):
 P=read(D/'PROTOCOL.json');spec=P['screen_'+screen];n=spec['pilot_n'if stage=='pilot'else'main_n'];clock(stage+'_'+screen+'_before',n=n)
 assert read(D/'CONTROLS.json')['status']=='PASS'
 if stage=='main':assert read(D/('PILOT_'+screen+'.json'))['pilot_pass']
 folder=G/(stage+'_'+screen);folder.mkdir(exist_ok=True);packetpath=folder/'packets.jsonl';rowpath=folder/'rows.jsonl'
 assert not packetpath.exists()and not rowpath.exists(),'preserve prior cohort'
 base=P['seed_namespaces'][stage]+(0 if screen=='A'else 10000);start=time.monotonic();rows=[];attempt=accepted=0;drops=[]
 with packetpath.open('x')as pf,rowpath.open('x')as rf:
  while accepted<n:
   assert time.monotonic()-start<3500,'screen time limit'
   trial=base+attempt;index=accepted;attempt+=1
   if screen=='A':
    # Redraw within the same language/book index, before any key/score use.
    source=generate(trial,index)
    if source['reject_no24']:drops.append(trial);continue
    k=make_key(trial,source['A']);packets=[]
    for flag,a in [(True,'QUARANTINE'),(False,'I_ARC')]:
     enc=[encode(p,k,flag)for p in source['pt']];S=[p[0]for p in enc];assert[decode(c,k,flag)for c in S]==source['pt'];assert all(a!=b for s in S for a,b in zip(s,s[1:]));packets.append((a,S,dict(language=source['language'],book=source['book'],evictions=sum(p[1]for p in enc))))
   else:packets=[(a,potts(trial,flag),{})for a,flag in [('POTTS',True),('UNIFORM',False)]]
   for a,S,extra in packets:
    r,H=observe(S,trial,a,stage,extra)
    Sn,nul=null(S,H,trial,a);rn,Hn=observe(Sn,trial,a+'_NULL',stage,dict(null=nul,**extra))
    for body,row,hs in [(S,r,H),(Sn,rn,Hn)]:
     pf.write(canon(dict(trial=trial,arm=row['arm'],stage=stage,S=body,H=hs,row=row))+'\n');rf.write(canon(row)+'\n');rows.append(row)
   accepted+=1
   if accepted%16==0:
    pf.flush();rf.flush();clock(stage+'_'+screen+'_progress',accepted=accepted,n=n,seconds=time.monotonic()-start)
 z=save_result(rows,screen,stage,n);write(D/f'{stage.upper()}_{screen}_RUN.json',dict(accepted=accepted,attempted=attempt,drops_no24=drops,seconds=time.monotonic()-start,packet_path=str(packetpath.relative_to(ROOT)),row_path=str(rowpath.relative_to(ROOT)),recount_packets=len(rows),field_checks=sum(r['recount_fields']for r in rows)))
 checkpoint(stage+'_'+screen+'_complete',pilot_pass=z['pilot_pass'],label=z['label'],seconds=time.monotonic()-start)
 print(canon(z['comparisons']),flush=True)

def replay():
 clock('validation_before');results={}
 for screen in ['A','B']:
  for stage in ['pilot','main']:
   folder=G/(stage+'_'+screen);saved=[json.loads(s)for s in(folder/'rows.jsonl').open()];fresh=[];fields=0
   for line in(folder/'packets.jsonl').open():
    p=json.loads(line);r,H=recount(p['S']);assert H==p['H'];assert all(p['row'][k]==v for k,v in r.items());fields+=len(r);fresh.append(p['row'])
   assert saved==fresh
   result=reduce(fresh,screen,stage,64 if stage=='pilot'else 256);assert result==read(D/f'{stage.upper()}_{screen}.json');assert render(result)==(D/f'{stage.upper()}_{screen}.md').read_text();results[stage+'_'+screen]=dict(packets=len(fresh),fields=fields,report_equal=True)
 write(D/'VALIDATION.json',dict(status='PASS',groups=results));checkpoint('validation_complete',packets=sum(v['packets']for v in results.values()))

if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='replay':replay()
 else:run(sys.argv[1],sys.argv[2])
