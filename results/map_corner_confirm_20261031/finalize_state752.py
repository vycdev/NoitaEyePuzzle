from core752 import *

def main():
 clock('final_state_audit_before');r=load(P/'REPAIRS.json');nv='A read-only summary-helper launcher stalled without output after main sealing; its own tool session was interrupted and the same sealed JSON was read through command output. No scientific helper code, data, test, table or measurement changed.';r['postblock_no_value'] += [] if nv in r['postblock_no_value'] else [nv]
 fix='Conservative control-only logic-fix accounting: before the first main block, a native half-map fixture exposed map-side histogram membership using the variable test map instead of the fixed original map. The wrapper was corrected and128 fresh full/half-map controls replayed exactly. MERGES and all actual full-map study values were unchanged; the original Python powercheck was retained. Count this as one logicfix, despite no wrong published study value.'
 if fix not in r['wrong_value_logic']:r['wrong_value_logic'].append(fix)
 book='Before Stage4, an exact native feasibility filter and cache for the identical deterministic w2PERMUTED plan replace repeated arithmetic only.32 full-size Python and2 full-size unedited750 comparisons match every accepted/rejected site and reason. No source law, machine, score, threshold, sample or measurement changes.'
 if book not in r['bookkeeping']:r['bookkeeping'].append(book)
 r['bookkeeping'].append('Environment deviation: standalone shell/clang launches lacked explicit temporary-directory routing; compiler/shell internal temp locations not verified and may have used system defaults. Explicit outputs stay local; remaining shell commands export task-local temp variables. SeeENVIRONMENT_DEVIATION.json.');save('REPAIRS.json',r);seal()
 old=load(P/'MAIN_TABLES.json');rows=list(stream(G/'main/rows.jsonl'));actual=finalizer(rows,arms=load(P/'MAIN_ALLOCATION.json')['arms'],expected=load(G/'main/expected.json'));new=copy.deepcopy(old)
 for k in ('label','state','tests','validation'):new[k]=actual[k]
 assert old['label']==new['label'];a=copy.deepcopy(old);b=copy.deepcopy(new);a.pop('state');b.pop('state');assert objsha(a)==objsha(b)
 save('FINAL_STATE_ACCOUNTING.json',dict(status='PASS',prior_state=old['state'],corrected_state=new['state'],all_measurements_tests_labels_identical=True,reason='Late conservative bookkeeping classification of a pre-main control-only fix; not a study-value repair. Finalizer reads corrected sealedledger.'))
 save('MAIN_TABLES.json',new);assert renderer(new)==(P/'MAIN_TABLES.md').read_text()
 pre=load(P/'PRE_MAIN_SEAL.json');critical=['core752.py','main752.py','site752.py','place752.py','native752.py']
 checks={n:sha(P/n)==pre['code'][n] for n in critical};assert all(checks.values()),checks
 pins=load(P/'AUTHENTICATION.json')['files'];assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins)
 save('FROZEN_SCIENCE_AUDIT.json',dict(status='PASS',critical_owned_code_unchanged=checks,unedited750_and_inherited_files=len(pins),nativefilter='new equal-output execution helper with32+2 controls; placement geometry rule unchanged',all_earlier_pins_preserved=True));clock('final_state_audit_checkpoint')
if __name__=='__main__':main()
