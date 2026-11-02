from common887 import *
from stats887 import *
from battery887 import NAMES,SPECS
TEXTS=['SB3L','FSL']
# Schema-only exclusion from the historical comparator writer (no Eye receipt opened).
NO_EYE={'passages','noncommuting','triangle','triangle_fail','CMm5'}
PLACEABLE=[n for n in NAMES if SPECS[n]['eye']is not None and n not in NO_EYE]
def load(stage):return [r for t in TEXTS for r in lines(G/stage/(t+'.jsonl'))]
def subsets(rows):return {t:[r for r in rows if t=='pooled'or r['text']==t]for t in ['pooled',*TEXTS]}
def battery_table(rows):
 out={t:comparison(rs,NAMES)for t,rs in subsets(rows).items()};all_=[q for v in out.values()for q in v]
 for q,p in zip(all_,holm([q['p']for q in all_])):q['Holm_p']=p;q['placeable']=q['feature']in PLACEABLE
 return out

def pilot():
 checkpoint('stage3_pilot_analysis_before');rows=load('pilot');out={};keep={}
 for setting in ['NAT','DOOR']:
  rs=[r for r in rows if r['setting']==setting];X=matrix(rs,NAMES);names=[n for j,n in enumerate(NAMES)if max(X[:,j])>min(X[:,j])];keep[setting]=names;tr=[r for r in rs if r['index']<128];te=[r for r in rs if r['index']>=128];m=fit(tr,names);z=scores(m,te)
  out[setting]=dict(features=battery_table(rs),retained=names,dropped_constants=[n for n in NAMES if n not in names],AUC={})
  for text in ['pooled',*TEXTS]:
   ix=[i for i,r in enumerate(te)if text=='pooled'or r['text']==text];out[setting]['AUC'][text]=auc_ci([te[i]['y']for i in ix],z[ix],('pilot',setting,text))
 write(D/'PILOT_TABLES.json',out)
 freeze=dict(proceed=read(D/'CONTROLS.json')['passed'],created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),retained=keep,placeable={s:[n for n in ns if n in PLACEABLE]for s,ns in keep.items()},battery_sha256=sha(D/'BATTERY.md'),pilot_rows_sha256={t:sha(G/'pilot'/(t+'.jsonl'))for t in TEXTS},classifier=dict(penalty=10,loss='summed binary logistic',intercept_penalized=False,scale='training half only',hyperparameter_selection=False),main=dict(n_train_per_arm_text_setting=1024,n_test_per_arm_text_setting=1024,n_own_null=512,seed_namespace=887,independent_arm_keys_and_sources=True,source_draws_shared_across_settings=True),bootstrap=dict(B=2000,unit='held-out independent packet',stratify='arm; report language-balanced empirical source mixture'),tests=dict(test='two-sided Mann-Whitney asymptotic tie correction',Holm='all60 battery features times3 text analyses within each setting',alpha=.01),labels=dict(SEPARATES='Any predeclared all-battery/placeable pooled/text AUC lower>=.60 or any placeable feature Holm p<.01',TWINS='Every predeclared all-battery/placeable pooled/text AUC upper<.60 and no feature Holm p<.01',Eye_K='log2LR>=+2 and CI entirely positive',Eye_W='log2LR<=-2 and CI entirely negative',only_unplaceable='SEPARATES_OPEN when only all-battery AUC separates and no placeable AUC or feature separates; no Eye direction credit',K_W_MIXED='Opposite pooled setting signs with intervals excluding0, or opposite SB3L/FSL signs with intervals excluding0; no2-bit minimum for mixed',gap='INCONCLUSIVE if neither SEPARATES nor TWINS'),placement=dict(features=PLACEABLE,schema_exclusions=sorted(NO_EYE),score='placeable-only fixed logistic logit, K positive',density='common Gaussian KDE bandwidth max(.15,1.06*pooled_SD*n_arm**(-.2))',bootstrap='2000 resamples over heldout packets with frozen model and bandwidth; densities in log-space',feature_placement='text/language-balanced disjoint reference/calibration halves; absolute one-vs-reference mean difference / sqrt(reference sample variance*(1+1/m)); empirical calibration rank only; no iid-uniform calibration claim'),controls_sha256=sha(D/'CONTROLS.json'),dependency_pins=read(D/'INPUT_PINS.json'),code_pins={p.name:sha(p)for p in D.glob('*.py')},raw_Eye_reads=0,Eye_receipt_values_loaded=False)
 write(D/'FREEZE.json',freeze);checkpoint('stage3_complete',proceed=freeze['proceed'])

def main():
 checkpoint('stage4_analysis_before');f=read(D/'FREEZE.json');train=load('main_train');test=load('main_test');nulls=load('main_null');assert len(train)==len(test)==8192 and len(nulls)==4096
 assert not({p['trial']for p in train}&{p['trial']for p in test});assert not({p['packet_hash']for p in train}&{p['packet_hash']for p in test})
 out={};models={}
 for setting in ['NAT','DOOR']:
  tr=[r for r in train if r['setting']==setting];te=[r for r in test if r['setting']==setting];nu=[r for r in nulls if r['setting']==setting];models[setting]={};views={}
  for view,names in [('all',f['retained'][setting]),('placeable',f['placeable'][setting])]:
   m=fit(tr,names);models[setting][view]=m;z=scores(m,te);zn=scores(m,nu);views[view]={}
   for text in ['pooled',*TEXTS]:
    ix=[i for i,r in enumerate(te)if text=='pooled'or r['text']==text];ni=[i for i,r in enumerate(nu)if text=='pooled'or r['text']==text]
    views[view][text]=dict(**auc_ci([te[i]['y']for i in ix],z[ix],('main',setting,view,text)),own_null_AUC=auc([nu[i]['y']for i in ni],zn[ni]))
  ft=battery_table(te);sig=[dict(text=t,**q)for t,qs in ft.items()for q in qs if q['Holm_p']<.01]
  placeable_sep=any(q['interval'][0]>=.60 for q in views['placeable'].values())or any(q['placeable']for q in sig)
  sep=any(q['interval'][0]>=.60 for view in views.values()for q in view.values())or any(q['placeable']for q in sig)
  twins=all(q['interval'][1]<.60 for view in views.values()for q in view.values())and not sig
  out[setting]=dict(n_train=len(tr),n_test=len(te),n_own_null=len(nu),AUC=views,features=ft,significant=sig,label='SEPARATES'if sep else'TWINS'if twins else'INCONCLUSIVE',only_unplaceable=sep and not placeable_sep,mean_guards={str(y):np.mean([r['guards']for r in te if r['y']==y],axis=0).tolist()for y in [0,1]},mean_internal_bank_action_edges={str(y):float(np.mean([r['bank_action_internal_edges']for r in te if r['y']==y]))for y in [0,1]})
 write(D/'MAIN_TABLES.json',out);write(D/'MODELS.json',models)
 timings={s:read(D/(s.upper()+'_TIMING.json'))for s in ['main_train','main_test']};wall=sum(v['wall_seconds']for v in timings.values());worker=sum(v['sum_worker_seconds']for v in timings.values());assert wall<3600,(wall,worker)
 write(D/'MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(D)):sha(p)for p in [D/'MAIN_TABLES.json',D/'MODELS.json',D/'FREEZE.json',*[G/s/(t+'.jsonl')for s in ['main_train','main_test','main_null']for t in TEXTS]]},mains_wall_seconds=wall,mains_worker_seconds=worker,stage5_Eye_receipt_reads=0,code_pins_match={n:sha(D/n)==h for n,h in f['code_pins'].items()},dependency_pins_match={n:sha(ROOT/n)==v['sha256']for n,v in f['dependency_pins'].items()}));checkpoint('stage4_main_sealed',wall_s=wall,worker_s=worker)
if __name__=='__main__':pilot()if sys.argv[1]=='pilot'else main()
