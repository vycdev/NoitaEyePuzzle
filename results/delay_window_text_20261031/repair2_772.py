print('772_NO_VALUE_FIX2_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
clock('no_value_fix2_before');pins=read(D/'PRECOHORT_SEAL.json')['code'];checks=[]
for _,w,d,sh,mode in SPECS.values():
 h=digest(plan(w,d,sh,mode));assert V.expected_plan_hash(w,d,sh,mode)==h;checks.append(dict(context=[w,d,sh,mode],hash=h))
paths=[G/s/(kind+'.jsonl')for s in['pilot','main']for kind in['rows','sources','packets']];before={str(p.relative_to(G)):sha(p)for p in paths};oldlabel=read(D/'FINAL_LABEL.json')['label'];fix=dict(kind='no_value',ordinal=2,issue='Invariant ~165KB plan digests were recomputed per validation row; measured .0075-.0105seconds/hash, threatening the20minute validation reserve.',change='Memoize only the expected validation-plan digest by frozen(w,d,short,mode). Source/key/counter/gate/model/framing/budget/rows unchanged.',values_changed=False,redraw=False,files=[dict(name='reduce772.py',frozen_before_sha256=pins['reduce772.py'],after_sha256=sha(D/'reduce772.py'))],plan_hash_checks=checks,raw_file_hashes=before)
fixes=read(D/'NO_VALUE_FIXES.json');assert len(fixes)==1;fixes.append(fix);save('NO_VALUE_FIXES.json',fixes);rep=read(D/'REPAIRS.json');rep['no_value_repairs']=2;rep['postcohort_no_value'].append(fix);save('REPAIRS.json',rep);s=state();s['no_value_repairs']=2;seal(s)
out=G/'no_value_fix2_rebuild';out.mkdir(exist_ok=False);rebuilt=[]
for stage in['pilot','main']:
 rr=list(rows(G/stage/'rows.jsonl'));expected=read(G/'pilot/TIMING.json')['counts']if stage=='pilot'else read(D/'COHORT_COUNTS.json')['actual'];actual=dict(collections.Counter(r['id']for r in rr));assert expected==actual;z=V.tables(rr,stage)
 if stage=='main':
  av,bv=V.join(rr,'R63_B3','R63_W2');diff={f:sum(x['gates'][f]for x in av)/len(av)-sum(x['gates'][f]for x in bv)/len(bv)for f in['bin1','S2_band']};z.update(cost_paired_share_differences=diff,cost_label='COST_NONE'if all(abs(v)<=.03 for v in diff.values())else'COST_SOME')
 assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));save(stage+'.json',z,out);label='PILOT_DESCRIPTIVE'if stage=='pilot'else V.finalizer(z['decision']);assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text();rebuilt.append(dict(stage=stage,input_counts=actual,canonical_hash=digest(z),label=label))
after={str(p.relative_to(G)):sha(p)for p in paths};assert before==after;assert V.finalizer(read(D/'MAIN_TABLES.json')['decision'])==oldlabel
save('NO_VALUE_FIX2_REPLAY.json',dict(byte_identical_raw_files=True,raw_hashes_before=before,raw_hashes_after=after,canonical_tables_identical=True,rebuilt=rebuilt,final_label_identical=True,cache_info=str(V.expected_plan_hash.cache_info()),all_pass=True));checkpoint('no_value_fix2')
