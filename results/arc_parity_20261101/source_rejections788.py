print('788_SOURCE_REJECTIONS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
def run():
 path=G/'report_source_rejections.jsonl';counts=Counter();accepted=Counter();base_attempts=Counter()
 with path.open('w')as f:
  for slot in [0,1]:
   for line in(G/'report'/f'part{slot}'/'sources.jsonl').open():
    s=json.loads(line)
    if s.get('mode')!='mapfree':continue
    q=s['source_object'];key=s['law'],s['language'];accepted[key]+=1;base_attempts[key]+=q.get('baseline_attempts',1)
    for r in q.get('dropped',[]):counts[key]+=1;f.write(canonical(dict(parent_trial=s['trial'],law=s['law'],language=s['language'],book=s['book'],rejected_source=r))+'\n')
 summary={}
 for key,n in accepted.items():k=counts[key];summary['/'.join(key)]=dict(accepted=n,internal_no24_rejections=k,attempts=n+k,rejection_fraction=k/(n+k),baseline_structural_attempts=base_attempts[key])
 write(D/'REPORT_SOURCE_REJECTIONS.json',dict(groups=summary,total_internal_no24_rejections=sum(counts.values()),paired_main_trial_drops=0,path=str(path.relative_to(ROOT)),sha256=filehash(path),bytes=path.stat().st_size,scope='The unchanged781 source recipe draws a source conditional on no24 before the key is constructed; these generator-internal rejected proposals are retained and distinguished from global paired main-trial drops. Both map-free machine dials receive the identical accepted source. Books are fixed by759 rotation; retries advance by9 within that book. These report-only source counts gate nothing.'))
 checkpoint('source_rejections_complete')
if __name__=='__main__':run()
