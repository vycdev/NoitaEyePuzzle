"""Compare the independently rebuilt serialized route after the census seal."""
import datetime,json
import recount491 as R
import route491 as T
import completion491 as C
result={}
for cohort in ('main','main_v2'):
 dest=R.G/(cohort+'_empty_rebuild');rows=T.read(dest/'rows.jsonl');expected=384
 assert len(rows)==expected
 scores=list(T.filtered_scores(R.SRC/f'generated/{cohort}/scores.jsonl',{r['trial'] for r in rows}))
 row_errors=T.compare_rows(rows,scores)
 amended=cohort=='main_v2';summary=T.aggregate(rows,32,amended)
 name='MAIN' if cohort=='main' else 'MAIN_V2'
 producer=json.loads((R.SRC/f'{name}.json').read_text());summary_errors=T.compare_summary(summary,producer)
 prose=C.compare_prose(summary,(R.SRC/f'{name}.md').read_text())
 rule='amended' if amended else 'original'
 assert (dest/f'{rule}.md').read_text()==T.render(summary)
 assert json.loads((dest/f'{rule}.json').read_text())==summary
 assert not row_errors and not summary_errors and prose['matches']
 result[cohort]=dict(rows=expected,row_errors=len(row_errors),summary_errors=len(summary_errors),producer_prose_matches=prose['matches'],renderer='byte-identical',projection=R.digest(R.G/(cohort+'_projection.jsonl')))
R.dump(R.D/'REBUILD_COMPARISON.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),results=result))
