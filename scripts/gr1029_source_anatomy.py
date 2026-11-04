"""Post-seal annotation of truth-loss sites against existing source provenance."""
from gr1029_common import *
clock('source_join_anatomy_start')
rows=[]
for row in read(R/'ANATOMY1029.json')['rows']:
 if row['arm']!='B' or row['first_loss']is None:continue
 i=row['case'];answer=read(ROOT/f'results/marathon76_1025_20261104/generated/answers/pilot_{i}.json');loss=row['first_loss'];position=loss['position'];bodies=loss['bodies'];windows=answer['source']['windows']
 starts={str(j):sorted({w['start']for w in windows if w['body']==j})for j in bodies}
 at_join=all(position in starts[str(j)]for j in bodies)
 rows.append(dict(case=i,A=row['A'],first_lost_event=loss['events'],position=position,bodies=bodies,source_window_starts=starts,all_affected_bodies_start_a_source_window=at_join,local_true_letter_rank=row['next_true_extension']['true_letter_local_rank'],prelegality_language_rank=loss['true_rank_among_all_language_extensions_before_legality']))
write(R/'SOURCE_JOIN_ANATOMY1029.json',dict(status='POST_SEAL_DESCRIPTIVE_ONLY',rows=rows,aligned_cases=sum(r['all_affected_bodies_start_a_source_window']for r in rows),total_cases=len(rows),scope='Annotation of already-sealed beam losses using existing1025 public-source provenance. No new score, search, plant, threshold, retry or regrading. Alignment does not prove that another score will recover the opening.',next_task='Test a source-aware opening score that resets context at declared source joins and counts each shared segment once, on the exposed1025 plants before any fresh pilot.'))
clock('source_join_anatomy_complete')
