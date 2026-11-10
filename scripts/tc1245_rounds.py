"""Fresh one-change rounds; frozen parent and complete cohorts are explicit."""
from tc1245_campaign import *
from tc1245_report import update
ROUNDS={
 'explain_S3':dict(kind='S3',engine='explain',options={},seed=1245005000000,parent='pilot_S3',change='Comparison arm replaces word-product gates with short exact path dependency clauses; complete action-matrix domain unchanged.'),
 'fold_S3':dict(kind='S3',engine='matrix',options=dict(fold_words=True),seed=1245005050000,parent='pilot_S3',change='Replace selected word constraints by deterministic inverse-transition graph folding with exact cyclic-zero offsets and sound sparse-action completion feedback.'),
 'fold_DISCOVERY':dict(kind='DISCOVERY',engine='matrix',options=dict(fold_words=True),seed=1245005060000,parent='pilot_DISCOVERY',change='Same single graph-folding mechanism on the separately repaired discovery source, with a fresh independent cohort.'),
 'bidi_DISCOVERY':dict(kind='DISCOVERY',engine='matrix',options=dict(bidirectional_words=True),seed=1245005010000,parent='pilot_DISCOVERY',change='Split each word product at its midpoint; use forward and inverse exact one-hot function channels from its two endpoints.'),
 'group_S3':dict(kind='S3',engine='matrix',options=dict(group_words=8),seed=1245005020000,parent='pilot_S3',change='Add the eight most frequent known-letter bigram products as complete shared bijections, with all rows/columns channelled to the same letter actions.'),
 'group_DISCOVERY':dict(kind='DISCOVERY',engine='matrix',options=dict(group_words=8),seed=1245005030000,parent='pilot_DISCOVERY',change='Same single group-bijection change on the separately repaired discovery source; fresh independent cohort.'),
 'interval_group_S3':dict(kind='S3',engine='matrix',options=dict(group_words=8,interval_words=True),seed=1245005040000,parent='group_S3',change='Cancel the common prefix between repeated glyph observations, replacing long reset equations by shorter exact interval equations with first-occurrence naming anchors.')}
def freeze(name):
 clock('stage5_freeze_'+name);r=ROUNDS[name];assert read(R/'PILOTS1245.json')['stop_ladder'],'EARLIEST_UNPOWERED_RUNG_MUST_BE_REASSESSED'
 control={'explain_S3':'ORACLE_explain_base1245','fold_S3':'ORACLE_matrix_fold1245','fold_DISCOVERY':'ORACLE_matrix_fold1245','bidi_DISCOVERY':'ORACLE_matrix_bidi1245','group_S3':'ORACLE_matrix_groups1245','group_DISCOVERY':'ORACLE_matrix_groups1245','interval_group_S3':'ORACLE_matrix_interval_groups1245'}[name];assert read(R/(control+'.json'))['status']=='PASS'
 if name.startswith('fold_'):assert read(R/'FOLD_ACTION_PROJECTION1245.json')['status']=='PASS'
 snapshot(name,r['options'],r['change']);dump('ROUND_PLAN_'+name+'1245',dict(utc=utc(),name=name,parent=r['parent'],one_frozen_change=r['change'],rung='K',kind=r['kind'],engine=r['engine'],options=r['options'],seed_base=r['seed'],cases='4fresh2EN2FIplants and2pairedisomorph-preservingnulls;600s/case; all6outputs sealed before grading.',control=pin(R/(control+'.json')),no_gate_credit_from_K=True));checkpoint('Stage5 freeze '+name)
def execute(name):
 clock('stage5_execute_'+name);r=ROUNDS[name];prepare(name,r['kind'],'K',False,r['seed'],r['engine']);run(name);g=grade(name);update(name);checkpoint('Stage5 sealed '+name,True);return g
def ladder(kind):
 clock('ladder_'+kind);pilot=read(R/('GRADE_pilot_'+kind+'1245.json'));assert pilot['owner']>=1
 for ri,rung in enumerate(('K','T','L100','L49','OT12')):
  name='ladder_'+kind+'_'+rung;snapshot(name,{},'Unchanged initial solver/settings; next information rung.',base='pilot_'+kind);checkpoint('Stage3 freeze '+name);prepare(name,kind,rung,False,1245002000000+(0 if kind=='S3' else 100000)+ri*1000);run(name);g=grade(name);update(name);checkpoint('Stage3 rung '+name,True)
  if not g['POWERED']:return g
 return g
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
