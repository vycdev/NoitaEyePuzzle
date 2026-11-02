import json,pathlib,hashlib,collections,time
import rebuild892 as r
import reference892 as ref
from clock892 import clock,P
BULK=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/source_returns_20261102/generated/stage1')
def dump(name,value):(P/name).write_text(json.dumps(value,indent=2)+'\n')
def run():
 started=time.monotonic();books=r.Books();saved={};parents={}
 for line in (BULK/'rows.jsonl').open():
  row=json.loads(line)
  if row['index']<128:saved[row['setting'],row['index']]=row
 for line in (BULK/'sources.jsonl').open():
  s=json.loads(line)
  if s['index']<128:parents[s['setting'],s['index']]=s
 assert len(parents)==384 and len(saved)==640
 tables={};details=[];duplicate_objects=[];duplicate_blocks=0
 with (P/'generated/saved_compare.jsonl').open('w') as f:
  for (setting,index),old in parents.items():
   law=old['law'];spec={'id':'PROSE','law':'PROSE'} if law=='PROSE' else next(x for x in ref.law.SETTINGS[law] if x['id']==setting)
   replay=ref.law.generate(spec,old['trial'],index)
   assert replay==old,('original replay',setting,index)
   if law=='G3L':
    duplicate_blocks+=1;cc=collections.Counter((a['body'],a['obj']) for a in old['placements'])
    if any(v>1 for v in cc.values()):duplicate_objects.append(index)
   integer_seed=ref.common.seed('source',setting,old['trial'])
   rebuilt=r.generate(law,index,'saved',books,forced_seed=integer_seed)
   pairs=[(setting,old,replay,rebuilt)]
   if law!='PROSE':
    on=ref.law.structural_null(replay,replay['trial']);on['book']=old['book']
    repeat=ref.law.structural_null(replay,replay['trial']);assert repeat['pt']==on['pt']
    rn=r.null(rebuilt,'saved',forced_seed=ref.common.seed('structural-null-whole-phrases-v2',old['trial'],setting))
    pairs.append((setting+'_NULL',on,on,rn))
   for ident,original,again,new in pairs:
    texts=ref.texts(original);m,w=r.count(texts);om,ow=ref.count(original['pt']);sr=saved[ident,index]
    assert sorted(map(list,ow))==sorted(sr['windows']),('saved original window replay',ident,index)
    assert ref.counter.card(om)==sr['MAPW'],('saved original card replay',ident,index)
    nm,nw=r.count(new['texts'])
    t=tables.setdefault(ident,dict(n=0,saved_source_byte_matches=0,null_repeat_byte_matches=0,saved_windows_replayed=0,rebuild_same_bytes=0,saved_MAPW=0,recount_MAPW=0,counter_MAPW_disagreements=0,counter_geometry_disagreements=0,rebuild_MAPW=0,source_rejections=0,framing_retries=0))
    t['n']+=1;t['saved_source_byte_matches']+=not ident.endswith('_NULL');t['null_repeat_byte_matches']+=ident.endswith('_NULL');t['saved_windows_replayed']+=1;t['rebuild_same_bytes']+=texts==new['texts'];t['saved_MAPW']+=sr['MAPW'];t['recount_MAPW']+=r.passes(m);t['rebuild_MAPW']+=r.passes(nm)
    t['source_rejections']+=new.get('source_rejections',0);t['framing_retries']+=new.get('framing_retries',0)
    disagree=r.passes(m)!=sr['MAPW'];geometry=any(m[k]!=om[k] for k in ['M','R','J','largest','unused']) or (m['J']>0 and m['confined']!=om['confined'])
    t['counter_MAPW_disagreements']+=disagree;t['counter_geometry_disagreements']+=geometry
    row={'setting':ident,'index':index,'trial':old['trial'],'integer_seed':integer_seed,'saved_MAPW':sr['MAPW'],'recount':m,'rebuild_MAPW':r.passes(nm),'geometry_diff':geometry,'MAPW_diff':disagree,'byte_identity':texts==new['texts']}
    f.write(json.dumps(row)+'\n')
    if disagree or geometry:details.append(dict(row,original_windows=ow,rebuild_counter_windows=w))
   if index==127:clock('stage2_source_checkpoint',source=law,seconds=time.monotonic()-started)
 result={'status':'COMPLETE','saved_seed_count_per_source':128,'tables':tables,'RNG_schedules_match':False,'byte_identity_interpretation':'Original replay must match; rebuild RNG schedule differs by frozen design, so zero byte matches is not a control failure.','original_G3L_duplicate_object_check':{'blocks':duplicate_blocks,'violations':duplicate_objects},'disagreements':details,'window_difference_summary':dict(collections.Counter(('new_zero' if w[2]==0 else 'new_nonzero') for d in details for w in ({(a,b,j-i,i,i+k) for a,b,i,j,k in d['rebuild_counter_windows']}-{tuple(w) for w in d['original_windows']}))),'null_saved_text_note':'Original saved nulls contain windows, not text; saved-window replay and separate deterministic null-byte repeat are reported separately.','bulk_inputs':[{ 'path':str(BULK/n),'bytes':(BULK/n).stat().st_size,'sha256':hashlib.sha256((BULK/n).read_bytes()).hexdigest()} for n in ['sources.jsonl','rows.jsonl']],'seconds':time.monotonic()-started}
 dump('SAVED_SEED_COMPARE.json',result);clock('stage2_complete',seconds=result['seconds'],MAPW_disagreements=sum(v['counter_MAPW_disagreements'] for v in tables.values()))
 print(json.dumps(tables,indent=2))
if __name__=='__main__':run()
