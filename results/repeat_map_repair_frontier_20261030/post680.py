"""Report-only tables, all values rebuilt from sealed serialized census rows."""
from study680 import *
from final680 import paired

def build(destination=D):
 clock('report_only_tables_before');rs=list(rows(G/'main/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};summary={};target=load(D/'TARGET_RECOUNT.json')
 for scope in ('all','en','fi'):
  summary[scope]={}
  for a in ORDER:
   if a.endswith('_K0'):continue
   b=a.split('_',1)[0]+'_K0';ts=sorted(t for aa,t in by if aa==a and (b,t) in by and (scope=='all' or by[a,t]['language']==scope))
   if not ts:continue
   vals=lambda name,f:[by[name,t][f] for t in ts]
   summary[scope][a]=dict(n=len(ts),E_arm_above_K0=paired(vals(a,'E'),vals(b,'E')),corners_arm_above_K0=paired(vals(a,'group_corner'),vals(b,'group_corner')),d0_family='Letter-dependent' if a=='S0_R_8_0' else None,report_only=a not in ('S0_R_8_1','S0_R_6_1','S3_R_6_3'))
 save('REPORT_ONLY_PAIRED.json',summary,destination)
 sums={s:load(D/('SUMMARY_'+s.upper()+'.json')) for s in ('all','en','fi')};out=['|Scope|Arm|Length|Passages per block|T passage count|','|---|---|---:|---:|---:|']
 for scope in sums:
  for a in ORDER:
   if a not in sums[scope]:continue
   z=sums[scope][a];hist=z['pooled_passage_lengths']
   for length in sorted(set(hist)|set(target['passage_lengths']),key=int):out.append(f"|{scope}|{a}|{length}|{hist.get(length,0)/z['n']:.8g}|{target['passage_lengths'].get(length,0)}|")
 (destination/'PASSAGE_LENGTHS.md').write_text('\n'.join(out)+'\n')
 an=load(D/'ANATOMY.json');out=['|Arm|Core split|Span count|Core length: count|Full source run: count|Left fringe: count|Right fringe: count|Total fringe: count|','|---|---|---:|---|---|---|---|---|']
 def fmt(h):return ', '.join(f'{k}:{h[k]}' for k in sorted(h,key=int))
 for a in ('R_6_3','R_6_2','R_4_3','R_8_0'):
  for split in ('core_ge24','core_lt24'):
   h=an['histograms'][a][split];out.append('|'+ '|'.join([a,split,str(an['counts'][a][split]),*[fmt(h[f]) for f in ('overlapping_core','full_source_run','left_fringe','right_fringe','total_fringe')]])+'|')
 (destination/'ANATOMY_TABLES.md').write_text('\n'.join(out)+'\n')
 sc=load(D/'SOURCE_CONTROLS.json');out=['|Length|S0 copies|S3 copies|S3x copies|','|---:|---:|---:|---:|']
 for length in sorted(set().union(*(set(h) for h in sc['histograms'].values())),key=int):out.append('|'+ '|'.join([length,*[str(sc['histograms'][law].get(length,0)) for law in ('S0','S3','S3x')]])+'|')
 (destination/'SOURCE_TABLES.md').write_text('\n'.join(out)+'\n')
 conf=load(D/'CONFIRMATION.json')
 if conf['groups']:
  for q in sorted((G/'confirmation_tables').iterdir()):
   if q.is_file():(destination/('CONFIRMATION_'+q.name)).write_bytes(q.read_bytes())
 clock('report_only_tables_checkpoint')
if __name__=='__main__':build()
