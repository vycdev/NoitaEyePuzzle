"""Frozen pre-pilot runner; no historical drivers are invoked."""
import datetime,json,pathlib,time
import recount491 as R
import route491 as T
D=R.D; SRC=R.SRC; GEN=R.G
START=datetime.datetime.fromisoformat('2026-10-30T04:49:19+00:00')
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<10800
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,**kw),sort_keys=True)+'\n')
 return 10800-elapsed
def projections():return {c:T.read(GEN/(c+'_projection.jsonl')) for c in ('main','main_v2')}
def splitwrite(prefix,rows):
 T.write(GEN/(prefix+'_rows.jsonl'),[{k:v for k,v in r.items() if k!='graph'} for r in rows])
 T.write(GEN/(prefix+'_shared_graph.jsonl'),[dict(trial=r['trial'],id=r['id'],**r['graph']) for r in rows])
def pilot():
 remaining=checkpoint('pilot_start');start=time.monotonic(); selections={}; measurements={}
 for c,qs in projections().items():
  jobs=json.loads((SRC/f'generated/{c}/jobs.json').read_text());language={q['trial']:q['language'] for q in qs};selected=[]
  for lang in ('en','fi'):
   selected.append(next(j['trial'] for j in jobs if language[j['trial']]==lang))
  assert len(set(selected))==2; selections[c]=selected
  rows=[T.score(q) for q in qs if q['trial'] in selected];assert len(rows)==24
  splitwrite(c+'_pilot',rows);measurements[c]=rows
 elapsed=time.monotonic()-start
 files=[GEN/(c+'_pilot_'+suffix+'.jsonl') for c in selections for suffix in ('rows','shared_graph')]
 R.dump(D/'PILOT_SEAL.json',dict(selections=selections,files=T.seal_files(files),measurement_seconds=elapsed))
 # Only matching raw lines are parsed, after the pilot seal.
 errors={c:T.compare_rows(rows,list(T.filtered_scores(SRC/f'generated/{c}/scores.jsonl',set(selections[c])))) for c,rows in measurements.items()}
 forecast=2*(768/48)*2*elapsed
 ok=not any(errors.values()) and forecast+900<remaining
 R.dump(D/'PILOT_AUDIT.json',dict(errors=errors,forecast_seconds=forecast,remaining_seconds=remaining,status='PASS' if ok else 'STOP'))
 checkpoint('pilot_complete',forecast=forecast,passed=ok);assert ok

def main():
 checkpoint('census_start');aud=json.loads((D/'PILOT_AUDIT.json').read_text());assert aud['status']=='PASS'
 qs=projections();allrows={}
 for c,packets in qs.items():
  rows=[T.score(q) for q in packets];assert len(rows)==384;allrows[c]=rows;splitwrite(c+'_census',rows)
  for amended in (False,True):
   out=T.aggregate(rows,32,amended);tag=c+('_amended' if amended else '_original');R.dump(GEN/(tag+'.json'),out);(GEN/(tag+'.md')).write_text(T.render(out))
 files=[p for p in GEN.iterdir() if p.is_file() and ('_census_' in p.name or p.name in [c+'_'+v+ext for c in qs for v in ('original','amended') for ext in ('.json','.md')])]
 R.dump(D/'CENSUS_SEAL.json',dict(files=T.seal_files(files),rows={c:len(r) for c,r in allrows.items()}))
 checkpoint('census_sealed')
 errors={};summaries={}
 for c,rows in allrows.items():
  scores=list(T.filtered_scores(SRC/f'generated/{c}/scores.jsonl',{r['trial'] for r in rows}));errors[c]=T.compare_rows(rows,scores)
  source=SRC/('MAIN.json' if c=='main' else 'MAIN_V2.json');p=json.loads(source.read_text());own=T.aggregate(rows,32,c=='main_v2');summaries[c]=T.compare_summary(own,p)
 R.dump(D/'COMPARISON.json',dict(row_errors=errors,summary_errors=summaries))
 checkpoint('comparison_complete',row_differences=sum(map(len,errors.values())),summary_differences=sum(map(len,summaries.values())))
 checkpoint('rebuild_start')
 rebuilds={}
 for c in qs:
  dest=GEN/(c+'_empty_rebuild');new=T.rebuild(GEN/(c+'_projection.jsonl'),dest)
  assert new==allrows[c]
  for amended in (False,True):
   tag=c+('_amended' if amended else '_original');other='amended' if amended else 'original'
   assert (GEN/(tag+'.json')).read_bytes()==(dest/(other+'.json')).read_bytes()
   assert (GEN/(tag+'.md')).read_bytes()==(dest/(other+'.md')).read_bytes()
  rebuilds[c]=dict(rows=len(new),files=T.seal_files(list(dest.iterdir())))
 R.dump(D/'REBUILD.json',rebuilds);checkpoint('rebuild_complete')
if __name__=='__main__':
 import sys
 {'pilot':pilot,'main':main}[sys.argv[1]]()
