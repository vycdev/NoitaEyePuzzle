import sys,copy
from common876 import *
from generators876 import quota,tracker
from pipeline876 import *
BOOKPATH=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
BOOKS=None
def books():
 global BOOKS
 if BOOKS is None:
  BOOKS=read(BOOKPATH)
  write(D/'PUBLIC_BOOK_PIN.json',dict(path=str(BOOKPATH),bytes=BOOKPATH.stat().st_size,sha256=sha(BOOKPATH),books=[dict(book=b['book'],language=b['language'],A=len(b['alphabet']))for b in BOOKS]))
 return BOOKS
def reference():
 path=G/'reference_rows.jsonl'
 if path.exists():return list(lines(path))
 clock('reference_before');folder=ROOT/'results/gap_miss_redteam_20261102/generated/rebuild'
 rows={r['trial']:r for q in range(2)for r in lines(folder/f'rows{q}.jsonl')};out=[];pins=[]
 for part in range(2):
  for name in [f'rows{part}.jsonl',f'packets{part}.jsonl']:
   p=folder/name;pins.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
  for p in lines(folder/f'packets{part}.jsonl'):
   r=copy.deepcopy(rows[p['trial']]);S=p['ct']
   if 'lag'not in r:r['lag']=__import__('observer876').returns(S)[0]
   assert recount_gaps(S)==r['gaps'];out.append(supplement(S,r))
 out.sort(key=lambda r:r['index']);assert len(out)==1024
 with path.open('x')as f:
  for r in out:f.write(canon(r)+'\n')
 write(D/'REFERENCE.json',dict(n=len(out),JOINT51=sum(r['JOINT51']for r in out),LATE5=sum(r['LATE5']for r in out),CMm5=sum(r['CMm5']for r in out),inputs=pins,summary=summarize(out)))
 checkpoint('reference_complete',n=1024,JOINT51=sum(r['JOINT51']for r in out));return out
def make_packet(screen,trial,index,stage):
 if screen=='A':s=quota(trial);language='none';book=None
 else:
  language='en'if index%2==0 else'fi';bs=[b for b in books()if b['language']==language];b=bs[(index//2)%len(bs)]
  lookup={c:i for i,c in enumerate(b['alphabet'])};text=[lookup[c]for c in b['text']];s=tracker(trial,len(lookup),text);book=b['book']
 S=[x[:n]for x,n in zip(s['streams'],L)]
 p=dict(trial=trial,index=index,stage=stage,arm='QUOTA'if screen=='A'else'TRACKER',language=language,book=book,S=S,site_free=s['site_free'],provenance=s['provenance'],carries_message=s['carries_message'])
 if s['carries_message']:p.update(pt=[x[:n]for x,n in zip(s['pt'],L)],keys=s['keys'])
 p['row']=observe(S);check_packet(p);return p
def save_report(z,text,tag):write(D/(tag+'.json'),z);(D/(tag+'.md')).write_text(text)
def controls():
 clock('controls_before');reference();checks=[];receipts=[]
 # A real >69-closure synthetic packet exercises the observer cap fault.
 folder=ROOT/'results/gap_miss_redteam_20261102/generated/rebuild';want=next(r['trial']for r in reference()if r['closures']>69)
 witness=next(p for q in range(2)for p in lines(folder/f'packets{q}.jsonl')if p['trial']==want)
 p=dict(trial=want,index=0,stage='control',arm='QUOTA',language='fixture',S=witness['ct'],site_free=False,provenance=[dict(origin='synthetic_reference',kind='observer_fixture')],carries_message=False)
 p['row']=observe(p['S']);q=own_null(p);z,md=finalize([p,q],'A','control',[],1,1,full=True)
 assert z['label']=='CONTROL_BASELINE_PASS';save_report(z,md,'CONTROL_BASELINE');checks.append('baseline_actual_report')
 def fault(name,pair,screen='A'):
  z,md=finalize(pair,screen,'control',[],1,1,full=True)
  assert z['label']=='FAILED_CONTROL',(name,z);assert 'FAILED_CONTROL'in md
  save_report(z,md,'CONTROL_'+name.upper());receipts.append(dict(fault=name,label=z['label'],reason=z['error']))
 a,b=copy.deepcopy(p),copy.deepcopy(q);a['row']['gaps'][0]+=1;fault('gap_plus_one',[a,b])
 a,b=copy.deepcopy(p),copy.deepcopy(q);assert a['row']['closures']>69;a['row']['closures']=69;fault('closure_capped',[a,b])
 # The actual allowed site receipt supplies this deliberately tainted canary.
 site=read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites'][0]
 leaked=quota(876010001,injected_site=site);clean=quota(876010001)
 assert leaked['streams']!=clean['streams'],'leak canary must affect output'
 a=make_packet('A',876010001,0,'control');b=own_null(a)
 a['S']=[s[:n]for s,n in zip(leaked['streams'],L)];a['provenance']=leaked['provenance'];a['row']=observe(a['S']);fault('site_free_leak',[a,b])
 a,b=copy.deepcopy(p),copy.deepcopy(q)
 # Break an asserted parent isomorph at an actual protected suffix face.
 h=a['row']['windows'][0];body=h[0];t=h[3]+3;face=(b['S'][body][t]+1)%83
 while face in (b['S'][body][t-1],b['S'][body][t+1]):face=(face+1)%83
 b['S'][body][t]=face;b['row']=observe(b['S']);fault('null_structure_break',[a,b])
 a=make_packet('B',876010002,0,'control');b=own_null(a);a['keys'][0]['shifts'][0][0]=(a['keys'][0]['shifts'][0][0]+1)%a['keys'][0]['A'];fault('decoder_failure',[a,b],'B')
 # Both actual factories and their nulls reach the same baseline consumer.
 for screen in ['A','B']:
  for index in range(2):
   a=make_packet(screen,876010010+index,index,'control');b=own_null(a);z,md=finalize([a,b],screen,'control',[],1,1,full=True)
   assert z['label']=='CONTROL_BASELINE_PASS';checks.append(screen+'_roundtrip_null_recount_report')
 write(D/'CONTROLS.json',dict(status='PASS',baseline_checks=checks,faults=receipts,decoder_scope='Every TRACKER parent carries a supplied-key message; QUOTA and residual nulls carry none. No false plaintext claim.'))
 checkpoint('stage2_complete',controls=5,pilots_next=True)
def run(screen,stage):
 spec=read(D/'PROTOCOL.json');assert read(D/'CONTROLS.json')['status']=='PASS'
 assert sha(D/'PROTOCOL.json')==read(D/'PROTOCOL_PIN.json')['sha256']
 if stage=='main':assert read(D/f'PILOT_{screen}.json')['pilot_pass']
 n=128 if stage=='pilot'else 1024;nn=128 if stage=='pilot'else 512
 clock(stage+'_'+screen+'_before',n=n,null_n=nn);folder=G/(stage+'_'+screen);folder.mkdir(exist_ok=True)
 assert not(folder/'packets.jsonl').exists(),'preserve prior scientific draws'
 trialbase=(876100000 if stage=='pilot'else 876300000)+(0 if screen=='A'else 10000)
 t0=time.monotonic();records=[];recounts=[]
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf:
  for i in range(n):
   assert time.monotonic()-t0<2700,'45-minute per-screen main limit'
   p=make_packet(screen,trialbase+i,i,stage);pair=[p]
   if i<nn:pair.append(own_null(p))
   for packet in pair:
    if i<16 or packet['row']['CMm5']:
     check_packet(packet,full=True);recounts.append(dict(index=i,trial=packet['trial'],arm=packet['arm'],language=packet['language'],corner=packet['row']['CMm5']))
    pf.write(canon(packet)+'\n');rf.write(canon(dict(trial=packet['trial'],index=i,arm=packet['arm'],stage=stage,language=packet['language'],row=packet['row']))+'\n');records.append(packet)
   if(i+1)%64==0:pf.flush();rf.flush();clock(stage+'_'+screen+'_progress',completed=i+1,seconds=time.monotonic()-t0)
 z,md=finalize(records,screen,stage,reference(),n,nn);save_report(z,md,stage.upper()+'_'+screen)
 write(D/(stage.upper()+'_'+screen+'_RUN.json'),dict(seconds=time.monotonic()-t0,n=n,nn=nn,decoded_parents=n if screen=='B'else 0,recounts=recounts,all_CMm5_recounted=True,null_changed=desc([p['null_changed']for p in records if 'null_changed'in p]),null_free=desc([p['null_free']for p in records if 'null_free'in p])))
 checkpoint(stage+'_'+screen+'_complete',label=z['label'],pilot_pass=z['pilot_pass'],seconds=time.monotonic()-t0)
 print(md,flush=True)
def validate():
 clock('validation_before');out={};ref=reference()
 for stage in ['pilot','main']:
  for screen in ['A','B']:
   folder=G/(stage+'_'+screen);packets=list(lines(folder/'packets.jsonl'));rows=list(lines(folder/'rows.jsonl'));selected=[];chars=0
   assert len(packets)==len(rows)
   for p,r in zip(packets,rows):
    assert all(p[k]==r[k]for k in ['trial','index','arm','stage','language','row'])
    check_packet(p,full=p['index']<16 or p['row']['CMm5'])
    if p['index']<16 or p['row']['CMm5']:selected.append((p['trial'],p['arm']))
    if p['carries_message']:chars+=sum(map(len,p['pt']))
   n=128 if stage=='pilot'else 1024;nn=128 if stage=='pilot'else 512
   z,md=finalize(packets,screen,stage,ref,n,nn)
   assert z==read(D/(stage.upper()+'_'+screen+'.json'))
   assert md==(D/(stage.upper()+'_'+screen+'.md')).read_text()
   # Rebuild reducer from saved rows alone, with no observer or generator call.
   minimal=[dict(arm=r['arm'],trial=r['trial'],row=r['row'])for r in rows]
   assert reduce_rows(minimal,screen,stage,ref,n,nn)==z
   out[stage+'_'+screen]=dict(records=len(packets),independent_recounts=len(selected),decoded_characters=chars,report_rebuilt=True,rows_only_rebuilt=True)
 # Recount the reference's16 balanced packets and every one of its45 corners.
 by={r['trial']:r for r in ref};selection={r['trial']for r in ref if r['index']<16 or r['CMm5']};done=[]
 folder=ROOT/'results/gap_miss_redteam_20261102/generated/rebuild'
 for part in range(2):
  for p in lines(folder/f'packets{part}.jsonl'):
   if p['trial']not in selection:continue
   z=recount_all(p['ct']);r=by[p['trial']]
   for k,v in z.items():assert canon(sorted(v)if k=='windows'else v)==canon(sorted(r[k])if k=='windows'else r[k]),(p['trial'],k)
   done.append(p['trial'])
 assert set(done)==selection
 write(D/'VALIDATION.json',dict(status='PASS',groups=out,reference_recounts=len(done),reference_corners=sum(r['CMm5']for r in ref),all_fresh_corners=True,limitations='One author, shared published definitions and inherited observer recipes; separately written decoder/recount, not a blind human review.'))
 checkpoint('validation_complete',records=sum(x['records']for x in out.values()),reference_recounts=len(done))
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='validate':validate()
 else:run(sys.argv[1],sys.argv[2])
