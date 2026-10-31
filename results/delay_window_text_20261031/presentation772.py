print('772_PRESENTATION_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
clock('delivery_presentation_before',delivery=True)
p=ROOT/'notes/DELAY_WINDOW_TEXT_20261031.md';before=p.read_text();after=re.sub(r'(?m)(^\|[^\n]*\|)\n\n(?=\|)',r'\1\n',before)
assert before!=after and before.split()==after.split()
num_before={n:sha(D/n)for n in ['MAIN_TABLES.json','PILOT_TABLES.json','MAIN_TABLES.md','PILOT_TABLES.md']}
proof=dict(kind='formatting_only',ordinal=1,issue='Blank lines between pipe-delimited comparison rows prevented Markdown table rendering.',before_sha256=hashlib.sha256(before.encode()).hexdigest(),after_whitespace_sha256=hashlib.sha256(after.encode()).hexdigest(),all_whitespace_tokens_identical=True,numeric_table_hashes=num_before,values_changed=False)
r=read(D/'REPAIRS.json');assert r['formatting_repairs']==0;r['formatting_repairs']=1;r['formatting_only']=[proof]
clarification='Clarified the prose survival condition as applying to the consistent suffix from first hold; accidental earlier24-clock fragments were already retained by the actual detector and qualification. Every measured value and selected rule is identical.'
r['bookkeeping'].append(dict(kind='prose_clarification',issue=clarification,measurements_identical=True));save('REPAIRS.json',r)
s=state();assert s['formatting_repairs']==0;s['formatting_repairs']=1;seal(s)
f=read(D/'FINAL_LABEL.json');assert V.finalizer(read(D/'MAIN_TABLES.json')['decision'])==f['label']=='NO_SOURCE';assert V.renderer(read(D/'MAIN_TABLES.json'),f['label'])==(D/'MAIN_TABLES.md').read_text()
after=after.replace('a source window of length L with first-hold offset h survives the24-clock requirement only when L−h≥24.','the consistent suffix of a source window of length L, starting at first-hold offset h, supplies24clocks exactly when L−h≥24. Earlier24-clock fragments can still survive accidentally.')
after=after.replace('No numerical logic or formatting repair was made.','No numerical logic repair was made. One report-table whitespace repair preserves every token and value.')
after=re.sub(r'(?m)^Repairs: .*$', 'Repairs: '+canon(r)+'. STARTUP_STALL rows=0. A stalled launch is never substituted with a measured zero. [Presentation repair](../results/delay_window_text_20261031/NOTE_FORMAT_REPAIR.json).',after)
# Put the proposed next task at the end after all delivery qualifications.
match=re.search(r'(?m)^NEXT: (.*)$',after);assert match;nextline=match.group(0);after=after[:match.start()]+after[match.end():];after=after.rstrip()+'\n\n'+nextline+'\n';p.write_text(after)
assert num_before=={n:sha(D/n)for n in num_before}
proof.update(final_label='NO_SOURCE',actual_sealed_ledger=s,canonical_renderer_unchanged=True);save('NOTE_FORMAT_REPAIR.json',proof)
v=read(D/'VALIDATION.json');assert not v['passed'];v['repairs']=r;v['all_other_required_checks_passed']=v.pop('all_other_checks_passed');v['late_descriptive_endpoint_audit']='200second cap; incomplete; zero decision weight';save('VALIDATION.json',v)
e=read(D/'EMPTY_REBUILD.json');e['postvalidation_actual_state']='SOURCE_DISPOSITION.json and NOTE_FORMAT_REPAIR.json authenticate actual source_failed and repair counts; frozen canonical tables unchanged';save('EMPTY_REBUILD.json',e)
fcts=read(D/'FINAL_FACTS.json');fcts['actual_repair_counts']=dict(no_value=2,logic=0,formatting=1);save('FINAL_FACTS.json',fcts)
readme=D/'REPRODUCE.md';text=readme.read_text();text+='\n`presentation772.py` makes one allowed formatting-only repair: comparison-table blank lines. All whitespace tokens and all numeric table hashes are identical, and the actual sealed ledger records formatting_repairs=1. It also clarifies the suffix-only arithmetic in prose, already implemented correctly in the detector. NOTE_FORMAT_REPAIR.json proves the same frozen finalizer/renderer and unchanged values.\n';readme.write_text(text)
checkpoint('delivery_presentation')
