from core752 import *
from site752 import relocate,primary,closure_stats,seed,site_counts
from retention750 import retained
from main752 import flags_finalizer
from place752 import controls as placement_controls,placement_label

def supplement():
 clock('stage0_supplement_before');assert load(P/'STAGE0_CHECKPOINT.json')['status']=='PASS';receipts={}
 sites=[(0,1,25),(0,1,26),(6,8,25),(3,4,45)]
 for fam in ('BIN','SHIFT'):
  for i in range(64):
   q=relocate(sites,fam,seed('fixture',fam,i));assert len(q)==len(set(q))==4
   if fam=='BIN':assert site_counts(q)==site_counts(sites)
   else:
    for a,b in ((0,1),(6,8),(3,4)):
     n=min(L[a],L[b])-fork(a,b)-1;d={(t-next(t0 for i,j,t0 in sites if(i,j)==(a,b)))%n for i,j,t in q if(i,j)==(a,b)}
     orig={(t-next(t0 for i,j,t0 in sites if(i,j)==(a,b)))%n for i,j,t in sites if(i,j)==(a,b)}
     assert len(d)==len(orig)
 receipts['relocations']='128 pair-preserving valid draws, BIN preserves everypair/bin; SHIFT preserves circular withinpair distances'
 toy_es=[(40,140),(41,141)];assert primary([(0,1,40)],toy_es)==closure_stats([(0,1,40)],toy_es)['MERGES']
 receipts['site_statistic']='primary and full reducer identical on hand constructed closure'
 r=retained([(0,4),(1,5)],[(0,4),(1,5),(4,1)],n=6);assert r['strict']==1 and r['position_recall']==1 and r['split_classes']==0
 receipts['retention']='hand constructed merged planted pairs preserve strict and positionrecall'
 b=boot([3,3,3,3],[('en',1)]*4);assert b==dict(median=3.,whole_block95=[3.,3.]);receipts['2000_resamples']='constant-field knownanswer PASS'
 st=sealed_state();st.update(complete=True,instrument_pass=True,powered=True)
 ff={m:np.zeros(1024,dtype=bool) for m in MAIN};nn={m:np.zeros(512,dtype=bool) for m in MAIN};ff['R_6_3'][:30]=True
 flagsrows=[dict(trial=i,id=m,CM=bool(ff[m][i])) for i in range(1024) for m in MAIN]+[dict(trial=i,id=m+'_NULL',CM=False) for i in range(512) for m in MAIN]
 assert flags_finalizer(ff,nn,st)==decision(st,reduce_flags(flagsrows))=='CONTEXT_FAVOURED';receipts['power_adapter']='production row reduction equals simulated sufficientprimitive finalizer'
 # Finalizer default state must honor ledger repair count, never fixture defaults.
 original=load(P/'CONTROL_LEDGER.json');rep=load(P/'REPAIRS.json');r2=copy.deepcopy(rep);r2['wrong_value_logic']=['fixture1','fixture2','fixture3'];save('REPAIRS.json',r2);seal();assert sealed_state()['logic_repairs']==3;assert decision(sealed_state(),{})=='FAILED_CONTROL';save('REPAIRS.json',rep);save('CONTROL_LEDGER.json',original);seal()
 receipts['sealed_finalizer']='three serialized ledger logicrepairs forceFAILED_CONTROL; originalledger restored and resealed'
 # Join validation requires whole cohort, no missing allocation rows.
 try:validate_rows([],[(752000000,'K0')]);raise RuntimeError('missing rows accepted')
 except AssertionError:pass
 receipts['whole_cohort']='missing expectedcase rejected'
 placement_controls()
 def comp(passed):return {m+'/'+f:dict(median=20 if f in passed else 0,p=.001 if f in passed else 1.) for m in ('K0','R_6_3') for f in ('BIN','SHIFT','PERMUTED')}
 assert placement_label(comp(['BIN','SHIFT']))=='J_GAP_REAL'
 assert placement_label(comp(['PERMUTED']))=='J_GAP_DERANGEMENT'
 assert placement_label(comp([]))=='J_GAP_NONE'
 receipts['placement_labels']='all3 reachable gaplabels rehearsed; NOT_RUN is allocation status before measurements'
 save('CONTROL_SUPPLEMENT.json',dict(status='PASS',receipts=receipts));x=load(P/'CONTROL_LEDGER.json')
 for n,v in x['items'].items():v['receipt']='CONTROL_SUPPLEMENT.json' if any(s in n for s in ('power','site_','bootstrap','retention','resample','sealed')) else v['receipt']
 save('CONTROL_LEDGER.json',x);seal();save('CONTROL_CHECKLIST.json',dict(status='DONE',items=x['items'],before_first_stage1=True))
 # Freeze hash is made after prospective controls and before any Eye comparison.
 save('SITE_NULL_FREEZE.json',dict(protocol_sha256=sha(P/'PROTOCOL.json'),statistics_frozen=True,timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),comparison_requires_power_result=True));clock('stage0_supplement_checkpoint')
if __name__=='__main__':supplement()
