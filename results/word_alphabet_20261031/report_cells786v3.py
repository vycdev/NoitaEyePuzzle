print('786_REPORT_CELLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import trial_for,separate_source_check
import cipher786 as C,reduce786 as V

def run():
 clock('stage4_report_before');folder=G/'report';folder.mkdir(exist_ok=False);rr=[];counts=collections.Counter();attempts=0;failures=collections.Counter()
 with (folder/'packets.jsonl').open('w') as pf,(folder/'sources.jsonl').open('w') as sf:
  for start in range(0,256,64):
   specs=[dict(id='WP41',law='BASELINE',V=41),dict(id='WF41',law='RECORD_LEMMA_FIELDS',V=41),dict(id='WP83',law='BASELINE',V=83),dict(id='WF83',law='RECORD_LEMMA_FIELDS',V=83)]
   jobs=[dict(trial=trial_for(966000000,i),index=i,sources=specs,alphabets=[41]) for i in range(start,start+64)];path=node('accepted',jobs,f'report_{start}');
   for obj in rows(path):
    sf.write(canon(obj)+'\n');attempts+=obj['internal_attempts'];failures.update(obj['internal_failures'])
    for id,src in [('R41_WP','WP41'),('R41_WF','WF41'),('CODE_WP','WP83'),('CODE_WF','WF83')]:
     s=obj['sources'][src];assert separate_source_check(s)
     if id.startswith('R'):
      q=C.packet(s,obj['keys']['41']['R_6_3'],id,obj['trial'],obj['index'],'report')
     else:
      q=dict(trial=obj['trial'],index=obj['index'],id=id,stage='report',control=False,book=s['book'],language=s['language'],pt=s['pt'],S=s['pt'],source_hash=digest(s['pt']),V=83,law=s['law']);q['packet_hash']=digest(q)
     r,H=V.measured(q);rr.append(r);pf.write(canon(q)+'\n');counts[id]+=1
   clock('stage4_report_chunk',trials=start+64)
 with (folder/'rows.jsonl').open('w') as f:
  for r in rr:f.write(canon(r)+'\n')
 groups={a+'/'+lang:V.summary([r for r in rr if r['id']==a and(lang=='all' or r['language']==lang)]) for a in REPORT for lang in ['all','en','fi']};z=dict(stage='report',row_counts=dict(counts),groups=groups,comparisons={});V.export_tables(z,'REPORT_TABLES');save('REPORT_COUNTS.json',dict(counts=dict(counts),attempts=attempts,failures=dict(failures),weight=0));checkpoint('stage4_report',status='DONE',counts=dict(counts))
if __name__=='__main__':run()
