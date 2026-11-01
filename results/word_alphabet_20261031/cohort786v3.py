print('786_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import trial_for,separate_source_check
import cipher786 as C,reduce786 as V
SOURCES=[dict(id='WP41',law='BASELINE',V=41),dict(id='WF41',law='RECORD_LEMMA_FIELDS',V=41),dict(id='LP',law='BASELINE',V=0),dict(id='LF',law='RECORD_LEMMA_FIELDS',V=0)]
SPEC={'K41_WP':('WP41','K0'),'I41_WP':('WP41','IRREG_R6_3'),'K41_WF':('WF41','K0'),'I41_WF':('WF41','IRREG_R6_3'),'K0_LP':('LP','K0'),'I_LP':('LP','IRREG_R6_3'),'K0_LF':('LF','K0'),'I_LF':('LF','IRREG_R6_3')}

def run(stage,n,nulln):
 clock(stage+'_before');assert state()['controls_done'];C.init();folder=G/stage;folder.mkdir(exist_ok=False);counts=collections.Counter();bad=collections.Counter();attempts=0;whole_drops=0;no_value=[];killed=set();since=time.monotonic();trial_rows=[]
 with (folder/'packets.jsonl').open('w') as pf,(folder/'rows.jsonl').open('w') as rf,(folder/'sources.jsonl').open('w') as sf,(folder/'rejections.jsonl').open('w') as df:
  for begin in range(0,n,64):
   pending=list(range(begin,min(begin+64,n)));draws={i:0 for i in pending}
   while pending:
    accepted={}
    while pending:
     jobs=[dict(trial=trial_for(926000000 if stage=='pilot' else 946000000,i,draws[i]),index=i,sources=SOURCES) for i in pending];path=node('accepted',jobs,f'{stage}_sources_{begin}_{max(draws.values())}')
     retry=[]
     for obj in rows(path):
      i=obj['index'];attempts+=obj['internal_attempts'];whole_drops+=obj['internal_attempts']-1;bad.update(obj['internal_failures']);flags={a:ties(s['pt'])['no24'] for a,s in obj['sources'].items()}
      for a,s in obj['sources'].items():assert flags[a]==separate_source_check(s)
      if not all(flags.values()):
       whole_drops+=1;bad.update(a for a,ok in flags.items() if not ok);df.write(canon(dict(event='SOURCE_NO24',trial=obj['trial'],index=i,failed=[a for a,ok in flags.items() if not ok],hashes={a:digest(s) for a,s in obj['sources'].items()}))+'\n');draws[i]+=1;retry.append(i)
      else:accepted[i]=obj
     pending=retry;beat()
    keyjobs=[dict(trial=obj['trial'],index=i,alphabets=[41,obj['sources']['LP']['A']]) for i,obj in sorted(accepted.items())];kp=node('keys',keyjobs,f'{stage}_keys_{begin}_{max(draws.values())}')
    for ko in rows(kp):
     i=ko['index'];obj=accepted[i];assert ko['trial']==obj['trial'];qs=[];rs=[];error=None
     for a,(src,machine) in SPEC.items():
      s=obj['sources'][src];k=ko['keys'][str(s['A'])][machine];q=C.packet(s,k,a,obj['trial'],i,stage);r,H=V.measured(q);qs.append(q);rs.append(r)
      if r['doubles']:
       killed.add(a.split('_')[0]);df.write(canon(dict(event='NO_DOUBLE_KILL',trial=q['trial'],id=a,doubles=r['doubles']))+'\n')
     if i<nulln:
      for a in BUILT:
       parent=next(q for q in qs if q['id']==a);q,err=C.null_packet(parent)
       if err is not None:error=err;break
       q['parent_id']=a;r,H=V.measured(q);qs.append(q);rs.append(r)
     if error:
      no_value.append(error);df.write(canon(error)+'\n');draws[i]+=1;pending.append(i);continue
     for q,r in zip(qs,rs):pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[q['id']]+=1
     sf.write(canon(obj)+'\n');trial_rows.extend(rs)
    pf.flush();rf.flush();sf.flush();df.flush()
   elapsed=time.monotonic()-since;save(stage.upper()+'_PROGRESS.json',dict(clock=clock(stage+'_chunk',retained=begin+64,seconds=elapsed),counts=dict(counts),attempts=attempts,whole_source_drops=whole_drops,no_value=len(no_value),packets_per_second=sum(counts.values())/elapsed))
   # Global stop is wall-as-awake, preserving validation and delivery. A stage
   # allocation is not used as a cutoff while the total task budget remains.
   assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<11650,'validation and delivery reserve reached'
 expected={a:n for a in SPEC};expected.update({a+'_NULL':nulln for a in BUILT});assert dict(counts)==expected
 z=V.tables(trial_rows,stage,expected);save(stage.upper()+'_TABLES.json',z);(D/(stage.upper()+'_TABLES.md')).write_text(V.renderer(z,'WORD_NONE'))
 save(stage.upper()+'_COUNTS.json',dict(expected=expected,actual=dict(counts),attempts=attempts,whole_source_drops=whole_drops,source_failures=dict(bad),source_failure_rate={a:bad[a]/attempts for a in [s['id'] for s in SOURCES]},no_value=no_value,killed=sorted(killed),elapsed_seconds=time.monotonic()-since,retained=n,trial_hash=digest(sorted({r['trial'] for r in trial_rows}))))
 if stage=='pilot':
  s=state()
  s['no_value_rates']={stage+'/'+a:sum(e.get('id')==a+'_NULL' for e in no_value)/nulln for a in BUILT}
  for k in killed:
   if k in s['machines']:s['machines'][k]='KILLED'
  seal(s)
 checkpoint(stage,status='DONE',counts=dict(counts),seconds=time.monotonic()-since)
 return z
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
