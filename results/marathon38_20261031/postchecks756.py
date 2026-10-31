import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finalize756 import *
clock('postchecks_before',True)
for name in('VALIDATION.json','STAGE1_REBUILD.json','PRIME_INDEPENDENT_REPLAY.json','FINAL_CONTROL_AUDIT.json','J_GAP_OPENING_AWARE_REBUILD.json'):assert load(P/name)['status']=='PASS',name
assert load(G/'standalone_reproduction/REPRODUCTION.json')['status']=='PASS'
# Derive the number of rows from the actual sealed row stream, never a fixture default.
p=P/'J_GAP_OPENING_AWARE_REBUILD.json';z=load(p);n=sum(1 for _ in stream(G/'opening_gap_rows.jsonl'))
if z['rows']!=n:
 save('opening_gap_initial_row_metadata.json',z,G);z['rows']=n;save(p.name,z)
 r=load(P/'REPAIRS.json');r['bookkeeping'].append('Opening-aware rebuild receipt row total corrected from a hardcoded4096 to the actual2048 saved packets; numerical attribution, arrays and labels are identical.');save('REPAIRS.json',r)
p=P/'opening_gap756.py';s=p.read_text().replace('rows=4096','rows=sum(1 for _ in stream(G/\'opening_gap_rows.jsonl\'))');p.write_text(s)
full=load(P/'J_GAP_OPENING_AWARE.json');initial=load(P/'J_GAP.json');label=full['label']
r=load(P/'REPAIRS.json');r['bookkeeping'].append('Opening-aware placement attribution completed as a late descriptive table, retaining the earlier map/site-only scope; all source/cipher measurements and menu selection unchanged.');save('REPAIRS.json',r);seal()
save('DESCRIPTIVE_ORDER_QUALIFICATION.json',dict(status='LATE_DESCRIPTIVE',cluster_order='CLUSTERS known_plaintext_split_before_eye describes its own table order only. The earlier EVENTS ancillary cluster columns preceded power and are preserved in generated/EVENTS_before_column_separation.json; final prose explicitly qualifies that leak.',opening_attribution='Primary explanation now includes every opening/map/site equality; initial map/site-only accounting remains immutable with its own successful rebuild.',initial_gap_label=initial['label'],full_source_gap_label=label,new_draws=0,selection_influence=False))
save('ALGORITHM_WORDING_CLARIFICATION.json',dict(status='DESCRIPTIVE',model_code_unchanged=True,reader_register='r=sum(0 if a<0 else a+1 for a in FIFO3). PAIR_QUEUE and RECOIL_HOLD3 use floor(a/2)+1 instead. Missing entries contribute0.',nested_commutator='SLIDING_COMM3 outer factor is older of the last2 letters; inner is most recent, then current. The encoder/independent decoder are the exact algorithms.',SIGNED_WALK='Its +/-1 steps never trigger the guard; exact phase-free translation proof in COVARIANCE.',key_bits='Added relative to replacement inherited action/deck representation; no inferred or removed Eye bits.'))
p=P/'report756.py';s=p.read_text();s=s.replace("j=load(P/'J_GAP.json')","j=load(P/'J_GAP_OPENING_AWARE.json')").replace('../results/marathon38_20261031/J_GAP.json','../results/marathon38_20261031/J_GAP_OPENING_AWARE.json')
s=s.replace('All16 saved Stage4 cells are decomposed before any new cipher block.','All16 saved Stage4 cells are decomposed with the complete opening/map/site equality graph. The opening-aware completion is late descriptive, uses no new draws, and preserves the initial map/site-only accounting and its successful canonical rebuild.')
s=s.replace('No one term carries at least70% of the median gap in every required w4 contrast on both machines, hence WHY_MIXED.',"The full-source contribution rule gives '+j['label']+'.")
p.write_text(s)
from report756 import build
build()
p=ROOT/'notes/MARATHON38_20261031.md';s=p.read_text();s=s.replace('Scalar guarded covariance is conditional, and the clocked law has a phase counterexample; no unconditional scalar guarantee was used.','EDGE_RECOIL3 and BIRESIDUE guarded covariance have explicit counterexamples. SIGNED_WALK has an exact translation proof: its +/-1 phase steps never trigger the guard. The clocked law has an explicit phase counterexample. The supplemental proof/witness completion is late descriptive and changes no selection.')
s=s.replace('Native packets independently replay by inverse label locations.','Native packets and every16,896 prime word independently replay by inverse label locations (152,064 prime characters).')
s += '\nThe separate full64-block/384-packet seed regeneration also reproduces packet/row SHA-256 and all2000 resamples byte-for-byte: [standalone replay receipt](../results/marathon38_20261031/GENERATED_MANIFEST.json). The opening-aware table independently rebuilds in empty storage: [receipt](../results/marathon38_20261031/J_GAP_OPENING_AWARE_REBUILD.json). [Ordering qualifications](../results/marathon38_20261031/DESCRIPTIVE_ORDER_QUALIFICATION.json) and [precise register wording](../results/marathon38_20261031/ALGORITHM_WORDING_CLARIFICATION.json) preserve all caveats.\n'
# Readability edits affect prose only, preserving file links, law IDs and all numbers.
for a,b in [('The750','The 750'),('Start2026','Start 2026'),('by181','by 181'),('saved752','saved 752'),('regenerate48','regenerate 48'),('recount32','recount 32'),('Stage4','Stage 4'),('Stage5','Stage 5'),('Stage6','Stage 6'),('Stage3','Stage 3'),('Stage1','Stage 1'),('a64-block','a 64-block'),('32EN/32FI','32 EN/32 FI'),('three64-block','three 64-block')]:s=s.replace(a,b)
p.write_text(s)
# Keep the source scope and label synchronized in the ledger/map; no weights change.
p=ROOT/'notes/IDEAS.md';s=p.read_text();lines=s.splitlines()
for i,line in enumerate(lines):
 if '/756-Jgap|'in line:lines[i]='|2026-10-31 /Tier1 /756-Jgap|Saved w2/w4 SITES-minus-BIN/SHIFT/PERMUTED; full opening/map/site graph; exact represented+split−merge identity.|'+label+' on complete source constraints; initial map/site-only '+initial['label']+' preserved. Late descriptive, no new draws; w4 S2=107–116 aboveband; w2 gaps4.5–9.5 vsBIN/SHIFT, reversed vsPERMUTED.|'
p.write_text('\n'.join(lines)+'\n')
p=ROOT/'data/research-map.json';m=load(p);node=next(x for x in m['nodes']if x['id']=='k0-source-side-lateness');node['observed']=node['observed'].replace('saved752 placement attribution WHY_MIXED','saved752 full-source placement attribution '+label);node['limits']+=' The opening-aware attribution is a late descriptive completion; earlier map/site-only tables remain preserved.';node['evidence'].append(dict(path='results/marathon38_20261031/J_GAP_OPENING_AWARE_REBUILD.json',label='Full imposed source-equality attribution, canonical empty rebuild'));p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
z=finalizer(list(stream(G/'menu/rows.jsonl')),None,expected=load(G/'menu/expected.json'));assert z['label']=='NO_ELIGIBLE_ARM';save('VERDICT.json',z);(P/'VERDICT.txt').write_text(render(z))
for a,v in load(P/'REPORT_FACTS.json')['cells'].items():print(a,'S2',v['S2'],'E8',v['E8']['median'],'bins',[x['median']for x in v['bins']],'J',v['J']['median'],'floors',[v['floors'][f]['count']for f in FLOORS],'joint',v['joint']['count'],flush=True)
print('GAP_LABEL',label,flush=True);clock('postchecks_checkpoint',True)
