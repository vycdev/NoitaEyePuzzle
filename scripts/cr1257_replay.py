"""Independent Python replays of supported puzzle edit-price certificates."""
from cr1257_sat import *
from cr1257_exact import canonical,abelian_propagate,commuting,extends
from pysat.card import CardEnc
from cr1257_proof_fast import FastSolver
load_defs('scripts/oc1251_closure.py',{'closure'})
reference=__import__('cr1257_common').closure

def bound_check(inst,out,q,seed):
 na=len(inst.atoms);hard=[];lits=list(range(1,(len(inst.ws)if out.get('drops')else na)+1))
 # The explicit variant flag is passed independently because a zero-drop
 # optimum can also be a drop-allowed problem.
 return hard

def run(stage,tag_filter=None):
 clock('replay_'+stage+'_before');ws,contract=geometry();rows=[];seen=set();start=time.monotonic()
 tags=(tag_filter,)if tag_filter else('S3','U');receipt='REPLAY_'+stage.upper()+('_'+tag_filter if tag_filter else'');variants=(True,False);pair_rows={r['tag']:r for r in read(R/'EYE_PAIR_PREPASS.json')['rows']}if stage=='comm'else{};checked_pairs=set()
 for tag,drops in itertools.product(tags,variants):
  q=contract[tag];inst=Instance(eye(),ws[:18 if tag=='S3'else 29],q['background']);out=read(G/f'eye_final_{tag}_{stage}_{drops}.json');nchecked=0
  if out.get('infinite'):
   cc=closed_maps(inst.ct,[],inst.base);valid=not cc['survives']or bool(squares(cc['classes'])['failed'])
   if not valid:valid=abelian_propagate(canonical(cc['classes']),83)['status']=='INFEASIBLE'
   if not valid:valid=tests(cc['classes'],83,20)['b']['status']=='INFEASIBLE'
   assert valid,'INFINITE_BACKGROUND_NOT_INDEPENDENTLY_VERIFIED'
   rows.append(dict(tag=tag,drops_allowed=drops,status=out['status'],infinite=True,background_independently_verified=True,new_independently_replayed_cuts=0));dump(receipt,dict(rows=rows,unique_supported_cuts=len(seen),seconds=time.monotonic()-start,all_passed=True));continue
  if stage=='comm'and tag not in checked_pairs:
   for ww in pair_rows[tag]['window_conflicts']:
    runs=[w for w in inst.ws if w['id']in ww];cc=closed_maps(inst.ct,runs,inst.base);assert not cc['survives']or squares(cc['classes'])['failed'],'PAIR_CUT_INDEPENDENT_REPLAY_FAILED'
   matching=pair_rows[tag]['matching'];forced=pair_rows[tag]['forced_windows'];assert len(set(sum(matching,[])))==2*len(matching)and not set(sum(matching,[]))&set(forced);assert len(matching)+len(forced)==pair_rows[tag]['lower'];checked_pairs.add(tag)
  certificate=read(G/f'lower_proof_{tag}_{drops}.json')if stage=='comm'else None
  replay_cuts=certificate['cut_supports']if certificate is not None else out['cut_supports']
  for core in replay_cuts:
   key=(tag,tuple(core))
   if key in seen:continue
   runs=inst.runs(set(range(len(inst.atoms)))-set(core));r=reference(inst.ct,runs,inst.base)
   valid=not r['survives'];reason='1251_chart_collision'
   if not valid and stage=='comm':
    c=closed_maps(inst.ct,runs,inst.base)
    if not c['survives']:valid=True;reason='closed_map_collision'
    elif squares(c['classes'])['failed']:valid=True;reason='direct_square'
    elif abelian_propagate(canonical(c['classes']),83)['status']=='INFEASIBLE':valid=True;reason='inverse_commuting_rectangle'
    else:
     ext=tests(c['classes'],83,10);valid=ext['b']['status']=='INFEASIBLE';reason='exact_global_commuting_extension'
   assert valid,('INDEPENDENT_CUT_REPLAY_FAILED',tag,drops,stage,core,reason)
   seen.add(key);nchecked+=1
   if nchecked%500==0:print('replay',stage,tag,drops,nchecked,round(time.monotonic()-start,2),flush=True)
  if 'removed'in out:
   runs=inst.runs(out['removed']);assert reference(inst.ct,runs,inst.base)['survives']
   if stage=='comm':
    c=closed_maps(inst.ct,runs,inst.base);assert c['survives']and not squares(c['classes'])['failed'];fs=canonical(c['classes']);ext=out.get('extensions',{})
    if ext.get('b',{}).get('status')=='FEASIBLE':assert extends(ext['b']['permutations'],fs,83)and commuting(ext['b']['permutations'])
    if ext.get('c',{}).get('status')=='FEASIBLE':assert extends([power(ext['c']['H'],e)for e in ext['c']['exponents']],fs,83)
  # Re-prove the cardinality lower bound from replayed cuts and the separately
  # authenticated minimum-touch/closure/drop-price seeds.
  windows=[w['id']for w in inst.ws];wi={w:k+1 for k,w in enumerate(windows)};soft=list(wi.values())if drops else list(range(1,len(inst.atoms)+1));hard=[]
  for cc in [c['not_all']for c in q['copy_flag_clauses']]+(pair_rows[tag]['window_conflicts']if stage=='comm'else[]):
   hard.append([wi[w]for w in cc]if drops else[a+1 for a,v in enumerate(inst.atoms)if v['window']in cc])
  base_hard=hard[:]
  for core in replay_cuts:hard.append(sorted({wi[inst.atoms[a]['window']]for a in core})if drops else[a+1 for a in core])
  seed=len(q['drop_as_whole_literal_flags'])+(not drops)
  if stage=='comm':
   seed=max(read(G/f'eye_final_{tag}_close_{drops}.json')['lower'],pair_rows[tag]['lower'])
   if not drops:seed=max(seed,read(G/f'eye_final_{tag}_comm_True.json')['lower'])
  if out['lower']>seed:
   enc=CardEnc.atmost(soft,bound=out['lower']-1,top_id=max(soft));low=CardEnc.atleast(soft,bound=seed,top_id=enc.nv)
   cut_clauses=hard[len(base_hard):]
   with FastSolver(bootstrap_with=base_hard+enc.clauses+low.clauses+cut_clauses)as solver:
    end=time.monotonic()+90;code=None
    while time.monotonic()<end:
     solver.conf_budget(5000);code=solver.solve_limited()
     if code is not None:break
    assert code is False,'CARDINALITY_LOWER_REPLAY_FAILED_OR_CAPPED'
  rows.append(dict(tag=tag,drops_allowed=drops,new_independently_replayed_cuts=nchecked,lower=out['lower'],upper=out['upper'],lower_seed=seed,status=out['status'],positive_witness_checked='removed'in out));dump(receipt,dict(rows=rows,unique_supported_cuts=len(seen),seconds=time.monotonic()-start,all_passed=True));clock('replay_'+stage+'_checkpoint',tag=tag,drops=drops,cuts=nchecked)
 clock('replay_'+stage+'_complete',unique_cuts=len(seen))
if __name__=='__main__':run(sys.argv[1],sys.argv[2]if len(sys.argv)>2 else None)
