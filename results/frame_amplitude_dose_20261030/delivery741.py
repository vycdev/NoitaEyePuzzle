from run741 import *
from validate741 import audit

def null_common(rs):
 out={};by={(r['id'],r['trial']):r for r in rs}
 for a in ['K0',*ARMS]:
  tt=sorted(t for id,t in by if id==a+'_NULL')
  if not tt:continue
  A=[by[a,t] for t in tt];N=[by[a+'_NULL',t] for t in tt];classes=collections.Counter((45<=x['S2']<=95,45<=y['S2']<=95) for x,y in zip(A,N));out[a]=dict(n=len(tt),trials=tt,originalS2=qs([x['S2'] for x in A]),nullS2=qs([x['S2'] for x in N]),ordinary_medians=[statistics.median(x['S2'] for x in v) for v in (A,N)],band_census=[dict(original_in_band=x,null_in_band=y,n=z) for (x,y),z in sorted(classes.items())],original_corners=sum(x['group_corner'] for x in A),null_corners=sum(x['group_corner'] for x in N),paired=paired([x['group_corner'] for x in A],[x['group_corner'] for x in N]),null_only_corner_classes=[dict(original_in_band=x,null_in_band=y,n=sum(not u['group_corner'] and v['group_corner'] and (45<=u['S2']<=95)==x and (45<=v['S2']<=95)==y for u,v in zip(A,N))) for x in (False,True) for y in (False,True)])
 return out

def rebuild(stage,arms,status=None,kills=None,instrument=False):
 rs=list(rows(G/stage/'rows.jsonl'));prefix=stage.upper()+'_';out=G/('empty_rebuild_'+stage);out.mkdir(exist_ok=False);bundle(rs,arms,out,prefix,status,kills,instrument,filter_only=stage=='screen' and status is None);z=details(rs);save(prefix+'DETAILS.json',z,out);(out/(prefix+'DETAILS.md')).write_text(render_details(z));(out/(prefix+'COMPACT.md')).write_text(compact_table(rs,[a for a in ORDER if any(r['id']==a for r in rs)]));comp=[]
 for p in sorted(out.iterdir()):
  q=D/p.name
  if p.suffix=='.json':assert load(p)==load(q),p.name
  else:assert p.read_bytes()==q.read_bytes(),p.name
  comp.append(p.name)
 return comp

def run():
 clock('validation_all_before');checkseal('PRE_BLOCK_SEAL.json');state=load(D/'STAGE_STATUS.json');s=load(D/'SCREEN.json') if (D/'SCREEN.json').exists() else None;receipts=[];rebuilt=[]
 for stage in ('map_control','screen','pilot','main'):
  if not (G/stage/'rows.jsonl').exists():continue
  receipts.append(audit(stage));status='NO_ELIGIBLE_ARM' if stage=='map_control' or (stage=='screen' and not s['chosen']) else 'KILLED' if stage=='pilot' and state['verdict']=='KILLED' else load(D/'ALLOCATION.json')['status'] if stage=='main' else None
  if status=='POWERED':status=None
  arms=[] if stage=='map_control' else ARMS if stage=='screen' else s['chosen'] if stage=='pilot' else load(D/'SELECTION.json')['chosen'];sel=load(D/'SELECTION.json') if stage in ('pilot','main') else {};rebuilt.append(dict(stage=stage,files=rebuild(stage,arms,status,sel.get('kills'),sel.get('instrument_gate',False))))
  nc=null_common(list(rows(G/stage/'rows.jsonl')))
  if nc:save(stage.upper()+'_NULL_COMMON.json',nc)
 # Rebuild serialized finalizer fixtures through all9 primary branches, including empty outputs already written.
 from controls739 import primitive,coherent
 from preblock_extra739 import enrich
 final=[]
 for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
  rr=[enrich(r) for r in primitive(case,ARMS[0])]
  for r in rr:
   r['primitive_E1W1_mask']='1'*24+'0'*74;r['exact_mask']=False;r['delimiter_share']=0.;r['preclose_categories']={'neither_closed':r['lag_counts'].copy(),**{c:[0]*64 for c in ('one_closed','both_closed_merged','both_closed_distinct')}};r['precloseS2']=r['S2'];r['postclose_mergedS2']=0;coherent(r)
  status=case if case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None;out=G/('empty_finalizer_'+case);out.mkdir();write_tables(rr,[ARMS[0]],out,status=status,instrument=True);z=details(rr);save('DETAILS.json',z,out);(out/'DETAILS.md').write_text(render_details(z));old=G/'finalizer741_fixture'/case
  for p in out.iterdir():
   assert (load(p)==load(old/p.name)) if p.suffix=='.json' else p.read_bytes()==(old/p.name).read_bytes(),(case,p.name)
  final.append(case)
 save('EMPTY_REBUILD.json',dict(status='PASS',cohorts=rebuilt,all_finalizer_branches=final,canonical_JSON=True,byte_identical_Markdown=True));save('VALIDATION.json',dict(status='PASS',cohorts=receipts,all_originals_independently_physically_reencrypted_and_decoded=True,every_null_checked=True,slow_balanced_ids_listed=True,eight_seeds_each=True,empty_rebuild=True,scientific_seal_unchanged=True));checkseal('PRE_BLOCK_SEAL.json');clock('validation_all_checkpoint')
if __name__=='__main__':run()
