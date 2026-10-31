print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
from run753 import *
from consumers753 import *
def main():
 rows=read('STAGE1_ROWS.json');assert len(rows)==20;sealed_prefix=json.dumps(rows,sort_keys=True);rs=read('N9A5_INPUT_SEAL.json')['rows']
 for r in rs:r.update(status='NOT_RUN',classes=None,first_class=None,complete=False,blocker='Stage1 time limit: interrupted third launch after two recorded STARTUP_STALL attempts; no complete frozen cap could be granted' if r['index']==0 else 'Stage1 time limit: full frozen120s cap unavailable')
 partial=read('generated/solver/stage1_753100500_attempt2.progress.json');assert not partial['classes']
 save('STAGE1_INTERRUPTED_ATTEMPT.json',dict(tag=753100500,status='NOT_RUN',partial_uncredited=dict(seconds=partial['seconds'],cpu=partial['cpu'],conflicts=partial['stats']['conflicts']),output_sealed=False,excluded_from_labels=True,stop='Owned tool session75068 interrupted through its process-group control',deadline_violation='Stage1 exceeded35minutes while the pre-extension controller retried startup stalls; partial third launch excluded. Global4h cap unchanged.',measurements_of_20_sealed_packets_unchanged=True))
 rows+=rs;assert json.dumps(rows[:20],sort_keys=True)==sealed_prefix;validate_rows(rows)
 save('N9A5_ROWS.json',rs);save('N9A5_OUTPUT_SEAL.json',dict(sealed=True,ended_tags=[r['tag'] for r in rs],outputs=[],no_outputs=True));save('STAGE1_ROWS.json',rows);save('STAGE1_TABLE.json',table(rows));save('UNICITY.json',dict(label=unicity(rows),scope='Anonymous toy with strong source law; no Eye statement'))
 repairs=read('REPAIR_LOG.json');repairs.append(dict(phase='production',kind='no_value',counted=True,event='The running Stage1 controller had been loaded before the stage-deadline guard was added. Two startup stalls on its final N9/A5 packet allowed an overrun beyond35minutes. Stopped its owned process group, preserved all20 sealed packet values exactly, and marked the interrupted launch plus remaining three packets NOT_RUN. Current and later controllers enforce the stage deadline before every relaunch. No interrupted value receives cap, label or catalogue credit.'))
 save('REPAIR_LOG.json',repairs);save('STAGE1.json',dict(rows=24,interrupted_time_limit=True,checkpoint=clock('stage1_checkpoint')))
if __name__=='__main__':main()
