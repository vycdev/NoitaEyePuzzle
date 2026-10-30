from common737 import *
import outputs737 as O
import finalize737 as F
import machines737 as M
import shutil

clock('outputs_before',delivery=True);checkseal('STAGE2_FREEZE.json')
f=O.write_outputs(G)
(ROOT/'notes/MARATHON36_20261030.md').write_text((G/'REPORT.md').read_text())
p=ROOT/'notes/pending/step737_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text((G/'PENDING.md').read_text())
save('REPORT_FACTS.json',f);save('QUEUE.json',O.QUEUE)
empty=G/'empty_rebuild';empty.mkdir(exist_ok=True)
f2=O.write_outputs(empty);assert f==f2
for n in ('REPORT_FACTS.json','QUEUE.json'):assert load(empty/n)==load(D/n)
assert (empty/'REPORT.md').read_bytes()==(ROOT/'notes/MARATHON36_20261030.md').read_bytes()
assert (empty/'PENDING.md').read_bytes()==p.read_bytes()
rows=F.derived_eligibility();menu=F.menu_finalizer(rows)
save('TABLES.json',dict(rows=rows,menu=menu,cohort_fields='NOT_APPLICABLE'),empty)
(empty/'TABLES.md').write_text(F.render(rows,menu))
assert load(empty/'TABLES.json')==load(D/'TABLES.json')
assert (empty/'TABLES.md').read_bytes()==(D/'TABLES.md').read_bytes()
cat=load(D/'CATALOG.json')
lines=['|ID / persona|Predicted gaps FIRST|Mechanism and trade|Scoped novelty / nearest prior|','|---|---|---|---|']
for x in cat:lines.append('|'+ '|'.join([x['id']+' / '+x['persona'],x['predicted_gap_spectrum'],x['rule']+' Lateness: '+x['lateness_purchase']+' Map: '+x['passage_preservation'],str(x['scoped_new'])+' / '+', '.join(x['nearest_IDEAS_rows'])])+'|')
(empty/'CATALOG.md').write_text('\n'.join(lines)+'\n')
assert (empty/'CATALOG.md').read_bytes()==(D/'CATALOG.md').read_bytes()
replayed=[]
for r in load(D/'PRIME_CENSUS.json')['rows'][:8]:
    k=M.key(r['id'],r['N'],r['A'],r['mode'],r['key_pin']['seed'])
    digest=hashlib.sha256(json.dumps(k,sort_keys=True).encode()).hexdigest()
    assert digest==r['key_pin']['sha256']
    replayed.append(dict(id=r['id'],mode=r['mode'],seed=k['fixture_seed'],sha256=digest))
# Check the original authenticated inputs at this pre-rebase checkout; no
# equality claim is extended to later externally updated shared-ledger bytes.
auth=load(D/'AUTHENTICATION.json')
for x in auth['files']+auth['persona_review']:assert pin(ROOT/x['path'])==x
save('DELIVERY_VALIDATION.json',dict(status='PASS',canonical_JSON_rebuild=['REPORT_FACTS.json','QUEUE.json','TABLES.json'],byte_identical_tables_and_reports=['TABLES.md','CATALOG.md','notes/MARATHON36_20261030.md','notes/pending/step737_IDEAS_ROWS.md'],empty_directory=str(empty.relative_to(ROOT)),mechanical_replay='MECHANICAL_REPLAY.json: all six original mechanical receipts byte-identical',eight_fixture_key_seed_regenerations=replayed,natural_source_block_seed_regenerations='NOT_APPLICABLE_EMPTY_MENU',original_authenticated_inputs_unchanged_before_rebase=True,scientific_seals_checked=['STAGE1_FREEZE.json','PRE_TOY_SEAL.json','STAGE2_FREEZE.json']))
checkseal('STAGE1_FREEZE.json');checkseal('PRE_TOY_SEAL.json');checkseal('STAGE2_FREEZE.json')
clock('outputs_checkpoint',delivery=True)
