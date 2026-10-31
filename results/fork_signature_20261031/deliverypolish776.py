print('776_DELIVERY_POLISH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
from decision776 import finalizer
clock('delivery_polish_before',delivery=True)
primary=sha(P/'PRIMARY_TABLES.json');old=load(P/'FINAL_LABEL.json');p=ROOT/'notes/FORK_SIGNATURE_20261031.md';before=p.read_text();t=before
t=t.replace('Num Py','NumPy').replace('generated/watch 776','`results/fork_signature_20261031/generated/watch776`').replace('QT-vs 759','QT-vs-759')
repair('formatting','Final prose spacing and exact reproduction launcher path corrected. Primary tables and all measurement receipts remain byte-identical.',files=[str(p.relative_to(ROOT))])
audit=load(P/'STAGE_BUDGET_AUDIT.json');s2=audit['stages']['2']['overrun_seconds'];s3=audit['stages']['3']['overrun_seconds']
anchor='Key-generation cost and final validation are reported separately; no hit count stopped a cell.'
assert t.count(anchor)==1
t=t.replace(anchor,anchor+f' Stage 2 exceeded its nominal limit by {s2:.1f} seconds and Stage 3 by {s3:.1f} seconds, funded from unspent stage time and overall slack. All primary and report-only cells finished; no final cell was cut. Detailed elapsed times are in STAGE_BUDGET_AUDIT.')
anchor='The denominator is the larger K0/K0_LOW held-out rate at its own selected S.'
assert t.count(anchor)==1
t=t.replace(anchor,'The joint lower bound exceeds 100, but MASK2\u2019s lower bound 2.58228 is below the required 3. The frozen first-match rule therefore yields SIGNATURE_WEAK and no weight change. '+anchor)
repair('bookkeeping','Final note now states already-sealed stage overruns and the exact separate MASK2 threshold that yields SIGNATURE_WEAK. Measurements and scientific decisions are unchanged.',source_receipts=['STAGE_BUDGET_AUDIT.json','PRIMARY_TABLES.json','FINAL_LABEL.json'])
s=state();s['repairs']=load(P/'REPAIRS.json');seal(s);out=G/'delivery_finalizer_rebuild';out.mkdir();summary=load(P/'PRIMARY_TABLES.json');label=finalizer(summary);assert label==old['label'];assert finalizer(summary,out)==label;assert canon(load(P/'FINAL_LABEL.json'))==canon(load(out/'FINAL_LABEL.json'));assert(P/'FINAL_RENDER.txt').read_text()==(out/'FINAL_RENDER.txt').read_text();assert sha(P/'PRIMARY_TABLES.json')==primary
t=re.sub(r'Repairs are \{[^\n]*?\}','Repairs are '+canon({k:len(v)for k,v in s['repairs'].items()}),t);assert[x for x in before.splitlines()if x.startswith('|')]==[x for x in t.splitlines()if x.startswith('|')];p.write_text(t)
save('DELIVERY_REPLAY.json',dict(status='PASS',report_before_hash=digest(before),report_after_hash=digest(t),primary_table_hash_unchanged=primary,tables_byte_identical=True,label=label,repair_counts={k:len(v)for k,v in s['repairs'].items()},control_ledger_hash=sha(P/'CONTROL_LEDGER.json'),fresh_empty_directory=str(out.relative_to(ROOT)),clock=clock('delivery_polish_checkpoint',delivery=True)))
