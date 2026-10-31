"""One value-preserving publication-format repair and sealed-state refinalization."""
from core752 import *
import re

def main():
 clock('delivery_format_before',True);r=load(P/'REPAIRS.json');reason='One publication formatting pass adds ordinary word/number spacing in report prose and makes the five daily-summary sentences non-specialist. Scientific table text, measurements, tests, labels and draws are unchanged; finalizer repair-count metadata is updated from the sealedledger.'
 if reason not in r['formatting']:r['formatting'].append(reason)
 save('REPAIRS.json',r);seal();before=load(P/'MAIN_TABLES.json');rows=list(stream(G/'main/rows.jsonl'));actual=finalizer(rows,arms=load(P/'MAIN_ALLOCATION.json')['arms'],expected=load(G/'main/expected.json'));after=copy.deepcopy(before)
 for k in('state','label','tests','validation'):after[k]=actual[k]
 aa=copy.deepcopy(before);bb=copy.deepcopy(after);aa.pop('state');bb.pop('state');assert objsha(aa)==objsha(bb);assert before['label']==after['label']
 save('MAIN_TABLES.json',after);rebuilt=load(G/'empty_rebuild/MAIN_TABLES.json');assert objsha(rebuilt)==objsha(before)
 for k in('state','label','tests','validation'):rebuilt[k]=actual[k]
 save('MAIN_TABLES.json',rebuilt,G/'empty_rebuild');assert objsha(rebuilt)==objsha(after);assert renderer(after)==(P/'MAIN_TABLES.md').read_text()
 import report752,augment_report752
 report752.build();augment_report752.augment();note=ROOT/'notes/MAP_CORNER_CONFIRM_20261031.md';text=note.read_text();table_before=[l for l in text.splitlines()if l.startswith('|')]
 replacements={'AlltenCM':'All ten CM','bySHA-256':'by SHA-256','unchanged750':'unchanged 750','unedited750':'unedited 750','true-pairJ':'true-pair J','totalJ':'total J','Largestclass':'Largest class','largestclass':'largest class','perarm':'per arm','perblock':'per block','per-stage':'per stage','source/keyprior':'source/key prior','knownanswer':'known answer','wholecohort':'whole cohort','whole-block95':'whole-block 95','newdraws':'new draws','newdraw':'new draw','first-stage':'first stage','frozenw':'frozen w','plaintexttie':'plaintext tie','bookkeepingclassification':'bookkeeping classification','leadreview':'lead review','No rawEye':'No raw Eye','no rawEye':'no raw Eye','All83':'All 83','all83':'all 83','Every E':'Every E','largestclass':'largest class','strictrecall':'strict recall','positionrecall':'position recall','sourcehash':'source hash','keybits':'key bits','inthisrun':'in this run'}
 def prose(line):
  if line.startswith('|'):return line
  # Never modify inline code or link destinations. Labels/identifiers retain spelling.
  tokens=re.split(r'(`[^`]*`|\]\([^)]*\))',line)
  for i,t in enumerate(tokens):
   if t.startswith('`')or t.startswith(']('):continue
   for a,b in replacements.items():t=t.replace(a,b)
   t=re.sub(r'\b(with|all|All|the|The|at|least|than|of|in|Stage|stage|Step|step|Only|only|every|Every|including|includingthe|and|per|from|for|atmost)(?=\d)',r'\1 ',t)
   t=re.sub(r'(\d)(?=(seconds|minutes|percent|blocks|draws|characters|rows|trials|cohorts|packets|controls|sites|fresh|originals|own|language|times|independent|needed|main|paired|whole|saved)\b)',r'\1 ',t)
   tokens[i]=t
  return ''.join(tokens)
 formatted='\n'.join(prose(l)for l in text.splitlines())+'\n';assert table_before==[l for l in formatted.splitlines()if l.startswith('|')];note.write_text(formatted)
 ledger=ROOT/'notes/IDEAS.md';txt=ledger.read_text();old,sep,rest=txt.partition('\n\n');assert len(old.splitlines())==5
 summary='\n'.join(['On October 31, I retested whether artificial message machines can match the Eye messages’ combined pattern of repeated groups and matching letters.','No readable Eye text appeared, and no Eye key or machine was fitted.','The return-position test failed to distinguish its saved controls, so its comparisons with the Eye receipts remain descriptive.','In the artificial messages, the context machines reached the chosen pattern more often than the baseline, and the real return positions preserved more repeated groups than relocated positions.','The next task is to explain that advantage, while keeping every conclusion conditional on treating the observed patterns as matching plaintext letters.']);ledger.write_text(summary+'\n\n'+rest)
 # Keep the original science seal and record the administrative metadata revision.
 initial=load(P/'RESEARCH_SEAL.json');save('RESEARCH_SEAL_initial.json',initial,G);initial['original_science_utc']=initial['utc'];initial['administrative_metadata_revision_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();initial['main_sha256']=sha(P/'MAIN_TABLES.json');initial['repairs_sha256']=sha(P/'REPAIRS.json');initial['revision_reason']='One publicationformat repair; all measuredvalues/tests/labels identical. Scientific seal time unchanged.';save('RESEARCH_SEAL.json',initial)
 save('FORMAT_REPAIR.json',dict(status='PASS',formatting_repairs=len(r['formatting']),scientific_tables_byte_identical=True,all_measurements_tests_labels_identical=True,old_state=before['state'],final_state=after['state'],empty_main_JSON_canonical_equal=True,daily_summary_sentences=5));clock('delivery_format_checkpoint',True)
if __name__=='__main__':main()
