"""One logged wrong-value correction; preserves first attempt and redraws all affected sources/blocks."""
from common745 import *
import shutil

def run():
 assert (P/'STAGE4.json').exists(),'Let the first own producer and seed replay finish before changing its source implementation.'
 archive=G/'initial_donor_alias_attempt';archive.mkdir(exist_ok=False)
 names=['source745.cjs','source_audit745.py','controls745.py','preflight745.py','run745.py','SETTINGS.json','SOURCE_AUDIT.json','FRONTIER.json','FRONTIER_TABLES.json','FRONTIER_TABLES.md','BOOTSTRAP.json','CONTROL_LEDGER.json','CONTROL_STATE_SEAL.json','CONTROL_CHECKLIST.json','CONTROLS.json','CONTROL_SUPPLEMENT.json','PRE_FRONTIER_SEAL.json','STAGE4.json','RESULT_STATE.json']
 preserved=[]
 for name in names:
  src=P/name
  if src.exists():shutil.copyfile(src,archive/name);preserved.append(pin(src))
 save('INITIAL_DONOR_ALIAS_ATTEMPT.json',dict(status='INVALID_SOURCE_BUDGET; all cipher values preserved but no selection/inference credit',preserved_files=preserved,source_rows=pin(G/'source_audit.jsonl'),frontier_rows=pin(G/'frontier/rows.jsonl'),audit=pin(P/'DONOR_ALIAS_AUDIT.json')))
 x=load(P/'REPAIRS.json');x['wrong_value_logic'].append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),issue='Inherited source tokens were relabeled by current clock rather than original public donor coordinates;664/768 rewritten source objects violate original-coordinate budget or degree. First independent witness: source claimed519 repeated positions vs568; clock aliasing also hid degree3 under cap2.',fix='Retain original book:start+t provenance for unchanged master tokens; unique per-body labels for independent substitutions; apply original motif-coordinate events then latest TB3 edits. Use these actual donor tags for caps and retain-site auditing. No dial, machine, statistic, rank or verdict threshold changes.',fresh_source_namespace=745011000,fresh_frontier_namespace=745061000,originals_preserved='generated/initial_donor_alias_attempt plus original source_audit/frontier directories'))
 x['postblock_no_value'].append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),issue='A read-only rg query named one nonexistent guessed vendor script; no research value was produced or changed. Followed the exact import to mixing_dial_confirmation_20261029.cjs instead.'))
 save('REPAIRS.json',x)
 p=P/'source745.cjs';s=p.read_text();s=s.replace("function make(law,trial,b=null){",'''function inheritedProvenance(b,book,i,t){
 let a=b.pt[i][t],p=book.alphabet.indexOf(book.text[b.book.start+t])===a?book.id+':'+(b.book.start+t):'independent-substitution:'+i+':'+t;
 for(const e of b.baseline_events||[])if(e.body===i&&e.at<=t&&t<e.at+e.tokens.length)p=book.id+':'+(e.source+t-e.at);
 for(const e of b.edits||[])if(e.members.includes(i)&&e.at<=t&&t<e.at+e.tokens.length)p=book.id+':'+(e.start+t-e.at);
 return p;
}
function make(law,trial,b=null){''')
 old="v[i][t]={a:b.pt[i][t],p:'inherited-clock:'+t+':'+b.pt[i][t]};"
 assert old in s;s=s.replace(old,"v[i][t]={a:b.pt[i][t],p:inheritedProvenance(b,book,i,t),retained:true};")
 s=s.replace("plan:{dials:a,tiles,bodyOrder,quotePlans,offered,selected_before_caps:selected,nominal_retention:a.q,repeated_positions:budget,scope:","plan:{dials:a,tiles,bodyOrder,quotePlans,offered,selected_before_caps:selected,retained_sites:v.flatMap((s,i)=>s.flatMap((z,t)=>z.retained?[[i,t]]:[])),nominal_retention:a.q,repeated_positions:budget,scope:")
 s=s.replace('module.exports={...S,make,audit,rng,settings};','module.exports={...S,make,audit,rng,settings,inheritedProvenance};');p.write_text(s)
 p=P/'source_audit745.py';s=p.read_text().replace('745010000','745011000').replace('source_audit.jsonl','source_audit_redraw.jsonl')
 s=s.replace("sum(tag.startswith('inherited-clock:') for i,s in enumerate(r['provenance']) for tag in s[OPEN[i]+1:])","len(r['plan']['retained_sites'])")
 s=s.replace("conditional_rank=C.qs([sum(len(s)-1 for s in (lambda m:list(m.values()))({})) for r in []])","conditional_rank=C.qs([sum(n-1 for n in collections.Counter(tag for i,s in enumerate(r['provenance']) for tag in s[OPEN[i]+1:]).values() if n>1) for r in v])")
 p.write_text(s)
 p=P/'controls745.py';s=p.read_text().replace('serialized_controls_attempt2','serialized_controls_attempt3').replace('adapter_controls_attempt2','adapter_controls_attempt3').replace('745041000','745042000').replace('controls_empty_rebuild_attempt2','controls_empty_rebuild_attempt3').replace('source_audit.jsonl','source_audit_redraw.jsonl');s=s.replace("\n rows=[derive(r) for r in cohort(cells,n=16)];report(rows,cells,allocation=al)","\n seal_control_state()\n rows=[derive(r) for r in cohort(cells,n=16)];report(rows,cells,allocation=al)");p.write_text(s)
 p=P/'preflight745.py';s=p.read_text().replace("G/'state_controls'","G/'state_controls_redraw'").replace('source_audit.jsonl','source_audit_redraw.jsonl').replace('source_eight_regenerated.jsonl','source_eight_regenerated_redraw.jsonl').replace('sealed_state_empty_rebuild','sealed_state_empty_rebuild_redraw');p.write_text(s)
 p=P/'run745.py';s=p.read_text().replace("jobs('frontier',64,cells,0,745060000,True)","jobs('frontier_redraw',64,cells,0,745061000,True)").replace("produce('frontier',js,1200)","produce('frontier_redraw',js,1200)").replace("audit('frontier',","audit('frontier_redraw',").replace("G/'frontier_empty_rebuild'","G/'frontier_redraw_empty_rebuild'").replace("G/'frontier/rows.jsonl'","G/'frontier_redraw/rows.jsonl'")
 s=s.replace("save('FIRST_STUDY_CIPHER_BLOCK.json'","save('REDRAW_STUDY_CIPHER_BLOCK.json'").replace('namespace=745060000','namespace=745061000');p.write_text(s)
 x=load(P/'SETTINGS.json');x['logic_correction']='Original donor coordinates restored; unchanged dial settings and predictions, fresh sources745011000+, cipher frontier745061000+. Original settings/code preserved in initial_donor_alias_attempt.';save('SETTINGS.json',x)
 clock('logic_repair1_checkpoint')
if __name__=='__main__':run()
