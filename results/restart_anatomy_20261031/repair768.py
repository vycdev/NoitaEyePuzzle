print('768_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from io768 import *
import cohort768 as W
def repair():
 clock('source_logic_repair_start');assert not (D/'SOURCE_REPAIR.json').exists();st=state();assert st['eye_reads']==0 and st['logic_repairs']==0
 names=['PILOT_TABLES.json','PILOT_POWER.json','PILOT_TIMING.json','PILOT_VALIDATION.json','PILOT_EMPTY_REBUILD.json','FROZEN_CODE_AUDIT.json','PRE_COHORT_SEAL.json','MAIN_FORECAST.json','CODEC_SOURCE_CONTROLS.json']
 record=dict(kind='LOGIC_REPAIR_1',reason='Initial generator compressed adjacent equal book characters, rather than sampling unedited contiguous book windows conditional on no doubles. All pilot values retired, never pooled. Replacement uses uniform eligible unedited starts and rejects copied joins.',retired={n:dict(sha256=sha(D/n),value=read(D/n)) for n in names},fresh_pilot_base=768040000,fresh_main_base=768200000,raw_eye_reads=0)
 for folder in ['pilot','replay_pilot','empty_pilot']:(G/folder).rename(G/('retired_compressed_'+folder))
 save('RETIRED_COMPRESSED_PILOT.json',record)
 for n in names:(D/n).unlink()
 # Freeze a complete inventory of the eligible unedited windows, not their outcomes.
 availability={str(b['book']):dict(language=b['language'],normalized_text_sha256=hashlib.sha256(b['text'].encode()).hexdigest(),eligible_starts={str(n):len(v) for n,v in b['valid_starts'].items()}) for b in W.books()}
 save('SOURCE_AVAILABILITY.json',availability)
 p=read(D/'PROTOCOL.json');p['source']='759 book rotation; uniformly sampled unedited contiguous public normalized book windows conditional on no adjacent equal letters, then reject copied joins with equal neighbors. No corpus character deletion. Trio opening20, E4[56:107] template, W4[67:110]=E4[64:107], E5[57:100]=E4[56:99], independent other6 filler.';p['source_repair']=1;p['fresh_pilot_base']=768040000;p['fresh_main_base']=768200000;save('PROTOCOL.json',p)
 r=read(D/'REPAIRS.json');r['logic_repairs']=1;r['events'].append(dict(kind='LOGIC_REPAIR_1',utc=clock('source_logic_repair_logged')['utc'],reason=record['reason'],fresh_pilot_base=768040000));save('REPAIRS.json',r)
 st.update(logic_repairs=1,complete=False,active=[],controls_done=True);seal_state(st);save('SOURCE_REPAIR.json',dict(status='DONE_BEFORE_REPLACEMENT_COHORT',logic_repairs=1,retired_sha256=sha(D/'RETIRED_COMPRESSED_PILOT.json'),source_availability_sha256=sha(D/'SOURCE_AVAILABILITY.json'),no_eye_read=True))
 clock('source_logic_repair_complete',books=len(availability))
if __name__=='__main__':repair()
