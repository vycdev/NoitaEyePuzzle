"""Compact per-layer receipts, independent prefix replay and output seals."""
from ts1285_common import *
def main():
 clock('diagnostic_table');rows=[];seals=[];replay=0
 for line in (R/'CALLS.jsonl').read_text().splitlines():
  c=json.loads(line);op=ROOT/c['output']['path'];p=read(ROOT/c['input']['path']);o=read(op)
  for field in ('input','output','log'):assert pin(ROOT/c[field]['path'])==c[field]
  seals.append(dict(tag=c['tag'],files=[pin(x) for x in sorted(op.parent.glob(op.name+'*')) if x.is_file()]))
  lp=Path(str(op)+'.layers.json');sp=Path(str(op)+'.sat.jsonl')
  layers=read(lp) if lp.exists() else dict(layers=[],released=[])
  calls=[json.loads(z) for z in sp.read_text().splitlines()] if sp.exists() else []
  prev=0
  for ix,layer in enumerate(layers['layers']):
   d=layer['depth'];ls=[z for z in calls if z['depth']==d and z['started']>=layer['started_seconds'] and z['started']<(layers['layers'][ix+1]['started_seconds'] if ix+1<len(layers['layers']) else float('inf'))];releases=[z for z in layers['released'] if z['depth']==d]
   occurrences=collections.Counter(x for rr in p.get('crib',[]) for x in rr[prev:d]);before={x for rr in p.get('crib',[]) for x in rr[:max(0,prev-1)]};after={x for rr in p.get('crib',[]) for x in rr[:max(0,d-1)]}
   row=dict(tag=c['tag'],depth=d,complete=layer['complete'],new_letter_occurrences=dict(occurrences),first_constrained_moves=sorted(after-before),unread_rows=layer.get('unread_rows'),sat_calls=len(ls),conflicts=sum(z['stats'].get('conflicts',0) for z in ls),decisions=sum(z['stats'].get('decisions',0) for z in ls),propagations=sum(z['stats'].get('propagations',0) for z in ls),retractions=len(releases),retraction_causes=collections.Counter(z['kind'] for z in releases),sat_seconds=sum(z['seconds'] for z in ls),started=layer['started_seconds'],finished=layer.get('finished_seconds'),process_cap=p.get('cap'),termination=o.get('reason'))
   opening=min(30,p.get('cap',0)*.08);continuation=p.get('cap',0)-min(15,p.get('cap',0)*.025)
   row['slice_limits']=dict(opening=opening,continuation=continuation)
   row['native_slice_overrun_seconds']=sum(max(0,z['finished']-(opening if z['started']<opening else continuation)) for z in ls)
   row['native_stats_complete']=c.get('outer_reason')!='STRICT_INCLUSIVE_CAP'
   row['observed_layer_wall_seconds']=(layer.get('finished_seconds') or c['seconds'])-layer['started_seconds']
   row['sat_candidate_models']=sum(z['status']=='SAT' for z in ls)
   row['new_gate_rows']=max([z['refinements'] for z in ls],default=0)-min([z['refinements'] for z in ls],default=0)
   rows.append(row)
   if layer['complete']:prev=d
 # Seal before the grader sees any newly regenerated move/name answer.
 dump('OUTPUT_SEAL',dict(utc=utc(),rows=seals,procedural_blinding=True))
 dump('LAYER_TABLE',dict(rows=rows,open_row_measure='unread_rows counts unknown-action rows absent from the accepted physical prefix witness, not a proof that each remains independently free under the legal sparse-action domain. Incomplete layers have no accepted witness; use the preceding completed layer. Proven globally unused moves are recorded separately.'));print('TABLE',len(rows),flush=True)
if __name__=='__main__':main()
