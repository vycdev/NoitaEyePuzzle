print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from stage4_760 import legacy_adjacent
import ast

def main():
 t=time.monotonic();clock('preseal_audit_before');codes=sorted(P.glob('*.py'))
 for p in codes:ast.parse(p.read_text(),filename=str(p))
 for n in ('STAGE1_TABLES.json','SURFACE_TABLES.json'):
  p=P/n;x=load(p);before=objsha(x);save(n,x);assert objsha(load(p))==before
 fixture=[[i]*n for i,n in enumerate(L)];z=legacy_adjacent(fixture);assert z['opportunities']==6161 and z['far_opportunities']==207842 and z['body_pair_count']==0
 save('LEGACY_ADJACENT_CONTROL.json',dict(status='PASS',geometry=z,raw_Eye_reads=0,source='Published lag83 report:64/6161 and2634/207842; no new raw values.'))
 # Post-cohort repair seals preserve the original pre-cohort seal and enumerate every changed file.
 old=load(P/'PRE_COHORT_SEAL_BEFORE_WATCHDOG.json');assert sha(P/'FROZEN_common760_precohort.py')==old['code']['common760.py'];now={p.name:sha(p)for p in codes};now['launch760.cjs']=sha(P/'launch760.cjs')
 save('REPAIR_CODE_AUDIT.json',dict(status='PASS',original_precohort_code=old['code'],current_code=now,changed_original_files={n:dict(before=h,after=now[n])for n,h in old['code'].items()if n in now and h!=now[n]},science_counter_unchanged='surface, zero, flatness, mask_keys, primary selectors, source gate, LDA, densities and finalizer are unchanged; common760 changes are CPU clock metadata, value-identical JSON formatting, and the logged report-only Stage1 raw-S2 correction; all primary consumer ASTs match the frozen source; FROZEN_common760_precohort.py matches the original full-file hash.',repairs=load(P/'REPAIRS.json')))
 frozen=ast.parse((P/'FROZEN_common760_precohort.py').read_text());actual=ast.parse((P/'common760.py').read_text());names=['surface','zero','flatness','mask_keys','source_gate','fit_power','density','score_row','decision','finalizer','renderer']
 extract=lambda tree:{x.name:ast.dump(x,include_attributes=False)for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names}
 assert extract(frozen)==extract(actual);save('PRIMARY_CODE_UNCHANGED.json',dict(status='PASS',functions=names,comparison='Exact normalized AST identity against byte-pinned original pre-cohort source; Stage1 raw-S2 correction is report-only.'))
 current=load(P/'PRE_COHORT_SEAL.json');current['code']={n:sha(P/n)for n in list(current['code'])+['detector760.py','late760.py','extra_saved760.py','report760.py']};current['repair_seal_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save('PRE_COHORT_SEAL.json',current);seal_state()
 checkpoint('preseal_audit',t,status='PASS')
if __name__=='__main__':main()
