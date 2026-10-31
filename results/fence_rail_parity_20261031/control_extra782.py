print('782_CONTROL_EXTRA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def run():
 import controls782 as T,reduce782 as V
 folder=G/'control_extra_ledger';folder.mkdir(exist_ok=True);rr=T.fixture_rows('K0_BEHIND');z=T.adapted(rr);s=T.ledger();s['dropped_trials']={'main':15};seal(s,folder);correct=V.finalizer(z,folder)
 wrong=copy.deepcopy(s);wrong['no_value_rate_failed']=15/1000>.01;seal(wrong,folder);bad=V.finalizer(z,folder);assert correct['K0']!='INCOMPLETE'and bad['K0']=='INCOMPLETE'
 save('SOURCE_FAILURE_WRONG_CONSUMER.json',dict(passed=True,correct=correct,wrong=bad,source_failures=15,attempted=1000,wrong_code='source_failures used as no_value_rate_failed',serialized_rows_hash=digest(rr)))
 c=read(D/'CONTROL_CHECKLIST.json')
 for r in c['items']:
  if r['name']=='source1.5pct finalizer fixture':r['receipt']='SOURCE_FAILURE_WRONG_CONSUMER.json'
 c['items'].append(dict(name='masked Pearson b and B15 authorized-target availability',classification='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt='DESCRIPTIVE_LIMIT.json'))
 save('CONTROL_CHECKLIST.json',c);save('DESCRIPTIVE_LIMIT.json',dict(status='LATE_DESCRIPTIVE_UNAVAILABLE',missing='Eye masked Pearson b target in the four allowlisted committed receipts',effect='synthetic b is counted; Eye placement and B15 unavailable; zero effect on either verdict',no_nonallowlisted_Eye_value_consumed=True));checkpoint('stage0_extra',passed=True)
