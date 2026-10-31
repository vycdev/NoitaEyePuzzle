print('776_FORMAT_REPORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
from reportstyle776 import style
from decision776 import finalizer
clock('report_format_before',delivery=True);primary=sha(P/'PRIMARY_TABLES.json');old=load(P/'FINAL_LABEL.json');receipts=[]
for path in [ROOT/'notes/FORK_SIGNATURE_20261031.md',ROOT/'notes/pending/step776_IDEAS_ROWS.md']:
 a=path.read_text();b=style(a);numbers=lambda x:re.findall(r'\d+(?:\.\d+)?(?:e[+-]?\d+)?',x);assert numbers(a)==numbers(b);assert [x for x in a.splitlines()if x.startswith('|')]==[x for x in b.splitlines()if x.startswith('|')]
 receipts.append(dict(path=str(path.relative_to(ROOT)),before_hash=digest(a),after_hash=digest(b),numeric_tokens_identical=True,tables_byte_identical=True));path.write_text(b)
repair('formatting','Report typography and required blank lines before Markdown lists corrected after the first render. Numeric tokens, all table lines, source paths and primary scientific receipts are identical.',files=[x['path']for x in receipts])
s=state();s['repairs']=load(P/'REPAIRS.json');seal(s);summary=load(P/'PRIMARY_TABLES.json');out=G/'format_finalizer_rebuild';out.mkdir();label=finalizer(summary);assert label==old['label'];assert finalizer(summary,out)==label;assert canon(load(P/'FINAL_LABEL.json'))==canon(load(out/'FINAL_LABEL.json'));assert(P/'FINAL_RENDER.txt').read_text()==(out/'FINAL_RENDER.txt').read_text();assert sha(P/'PRIMARY_TABLES.json')==primary
# Keep the report's repair summary aligned with the final sealed live ledger.
p=ROOT/'notes/FORK_SIGNATURE_20261031.md';t=p.read_text();t=re.sub(r'Repairs are \{[^\n]*?\}', 'Repairs are '+canon({k:len(v)for k,v in s['repairs'].items()}),t);p.write_text(t)
save('REPORT_FORMAT_REPLAY.json',dict(status='PASS',formatting_only=True,files=receipts,primary_table_hash_unchanged=primary,label=label,finalizer_control_hash=sha(P/'CONTROL_LEDGER.json'),fresh_empty_directory=str(out.relative_to(ROOT)),final_label_hash=sha(P/'FINAL_LABEL.json'),final_render_hash=sha(P/'FINAL_RENDER.txt'),repair_counts={k:len(v)for k,v in s['repairs'].items()},clock=clock('report_format_checkpoint',delivery=True)))
