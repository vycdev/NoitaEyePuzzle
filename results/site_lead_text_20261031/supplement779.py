print('779_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
def saved_menu():
 clock('saved_menu_descriptive_before');out={}
 for m in ['R_6_3','K0','K0_LOW']:
  out[m]={}
  for mask in ['MASK1','MASK2']:
   q=read(ROOT/'results/fork_signature_20261031'/(m+'_'+mask+'_ALL_S.json'));rr=q['rows'];mean=sum((r[1]+r[2])/(2*r[3])for r in rr)/len(rr)
   out[m][mask]=dict(menu_size=len(rr),all_keys_mean_rate=mean,heldout_mean_rate=sum(r[2]/r[3]for r in rr)/len(rr),all_keys_trial_denominator_per_S=2*rr[0][3])
 ratios={mask:{m:out['R_6_3'][mask]['all_keys_mean_rate']/out[m][mask]['all_keys_mean_rate']for m in ['K0','K0_LOW']}for mask in ['MASK1','MASK2']}
 save('776_ALL_KEY_MENU_MEANS.json',dict(status='LATE_DESCRIPTIVE',machines=out,LR=ratios,reason='Initial preflight explicitly computed heldout means; this supplement also rebuilds the callers all-key mean using train+heldout hits. No selection or gate.'))
def owner_implied():
 import pre779 as P
 u=R.UF()
 for a,b in BASE_MAP:u.union(a,b)
 ids,groups=P.ids_groups(u);implied=P.forced_windows(ids,0)
 out={};spare=(7,8,-2,67,102)
 extra=[]
 for i,j,d,s,e in implied:
  if(i,j,d,s,e)==spare:continue
  extra.extend((OFF[i]+s-k,OFF[j]+s+d-k)for k in range(1,4))
 for name,bx,scope,w in [('SB3L',True,'SB3L',0),('BXw2',True,'ALL',2)]:
  with text_context(False,scope):
   oldmap=S.MAP;S.MAP=BASE_MAP+extra
   if scope=='SB3L':wanted=sorted({(i,j,x)for i,j,t in L32 if t-S.FORK[i,j]>=4 for x in range(max(S.FORK[i,j]+1,t-3),t+1)})
   else:wanted=sorted({(i,j,x)for i,j,t in ALL_SITES for x in range(max(S.FORK[i,j]+1,t-w),min(L[i],L[j],t+w+1))})
   ii,gg=P.ids_groups(S.closure(wanted));out[name]=dict(tie_bins=F.bins_from_ids(ii),largest_source=max(map(len,gg)),unique_site_edges=len(wanted));S.MAP=oldmap
 five={(6,7,62),(7,8,54),(7,8,57),(7,8,63),(7,8,71)}
 with text_context(False,'ALL'):ii,gg=P.ids_groups(S.closure([h for h in ALL_SITES if h not in five]))
 bare={gap:len(v)for gap,v in P.within(ii).items()}
 expanded_SB3=sum(t-max(S.FORK[i,j]+1,t-3)+1 for i,j,t in L32 if t-S.FORK[i,j]>=4)
 expanded_w2=sum(min(L[i],L[j],t+3)-max(S.FORK[i,j]+1,t-2)for i,j,t in ALL_SITES)
 save('IMPLIED_WINDOW_CORRECTION.json',dict(status='LATE_DESCRIPTIVE',reason='The earlier independent interval merge reconstructed the775 passage list; this separately derives maximal implied windows from the map equivalence classes, as the caller intended. Frozen775 source plan remains unchanged.',plan775=WINDOWS,map_implied=implied,plan_difference=dict(only_775=[w for w in WINDOWS if w not in implied],only_implied=[w for w in implied if w not in WINDOWS]),counts_with_implied_BACK=out,requested_expanded_ties=dict(SB3L=expanded_SB3,w2=expanded_w2),five_far_sites=sorted(five),bare_after_five_removed_within_body_counts=bare,zero_weight=True))
def full_midrank():
 clock('descriptive_midrank_before',delivery=True);rs=list(rows(G/'main/rows.jsonl'));out={};v772=V.V775.V
 targets=dict(R=363,J=111,M=12,largest=5,n5=18,passages=18,merged_windows=12,X=6,S2=66,histogram_distance=0,E8=sum(v772.EYE_RAW[:2])/sum(v772.EYE_RAW[:4]),extras=13,closures_m=v772.cycles(WINDOWS))
 def ranks(v):
  rank=lambda vals,x:dict(value=x,n=len(vals),below=sum(y<x for y in vals),equal=sum(y==x for y in vals),midrank=(sum(y<x for y in vals)+.5*sum(y==x for y in vals))/len(vals)if vals else None)
  return dict(scalar={f:rank([r[f]for r in v],x)for f,x in targets.items()},bins={f:[rank([r[f][i]for r in v],x)for i,x in enumerate(xs)]for f,xs in [('bins',v772.EYE_RAW),('event_bins',v772.EYE_EVENT),('rank_bins',v772.EYE_RANK)]})
 for arm in sorted({r['id']for r in rs}):
  for lang in ['all','en','fi']:
   vv=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)];out[arm+'/'+lang]=dict(all=ranks(vv),within_CMm5=ranks([r for r in vv if r['CMm5']]))
 save('EYE_MIDRANK_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',groups=out,zero_weight=True,reason='Complete descriptive all/corner rank coverage supplement; no changes to any counter or verdict table.'))
def exact_tails():
 import decimal
 z=read(D/'MAIN_TABLES.json');out={};decimal.getcontext().prec=60
 for name,pairs in [('primary',z['comparisons']),('report',z['report_pairs'])]:
  for key,tab in pairs.items():
   for event,pp in tab.items():
    d=pp['n10']+pp['n01']
    for direction,w in [('R',pp['n10']),('K',pp['n01'])]:
     if pp['p_'+direction]>0:continue
     numerator=sum(math.comb(d,j)for j in range(w,d+1));denominator=1<<d
     out[name+'/'+key+'/'+event+'/'+direction]=dict(wins=w,losses=d-w,decimal60=str(decimal.Decimal(numerator)/decimal.Decimal(denominator)),exact_integer_fraction=dict(numerator=str(numerator),denominator_power2=d))
 save('EXACT_UNDERFLOW_TAILS.json',dict(status='DESCRIPTIVE',tails=out,rule='Floating underflow is never interpreted as exact zero.'))
def filters():
 out={}
 for stage in ['pilot','main']:
  drops=list(rows(G/stage/'drops.jsonl'));admitted=read(G/stage/'ADMITTED.json');v={}
  arms=PRIMARY[:3]+(['K0_W1','R63_W2']if stage=='pilot'else REPORT)
  for a in arms:
   for lang in ['all','en','fi']:
    dd=[x for x in drops if lang=='all'or x['language']==lang];aa=[x for x in admitted if lang=='all'or x['language']==lang];tag=text_tag(a)
    # Report arms are present only on the first accepted report ordinals.
    lim=read(G/stage/'TIMING.json')['report_n']if stage=='main'and a in REPORT else len(admitted)
    dd=[x for x in dd if x['ordinal']<lim];aa=[x for x in aa if x['ordinal']<lim]
    bad=[x for x in dd if any(e['text_tag']==tag for e in x['global_failures'])]
    nv=[x for x in dd if any(text_tag(e['arm'])==tag for e in x['no_value'])]
    v[a+'/'+lang]=dict(accepted=len(aa),attempted=len(aa)+len(dd),whole_trial_drops=len(dd),own_no24=len(bad),own_no_value=len(nv),own_no24_rate=len(bad)/(len(aa)+len(dd))if aa or dd else None)
  out[stage]=v
 save('SOURCE_FILTER_TABLES.json',dict(status='DESCRIPTIVE',groups=out))
def historical_detail():
 chosen={'R_6_3':[[24,32],[20,31,33]],'K0':[[24],[20,31]],'K0_LOW':[[24],[20,22,31]]};out={}
 for m,menus in chosen.items():
  out[m]={}
  for k,S0 in enumerate(menus):
   mask='MASK'+str(k+1);q=read(ROOT/'results/fork_signature_20261031'/(m+'_'+mask+'_ALL_S.json'));r=next(r for r in q['rows']if r[0]==S0);p=[x/r[3]for x in r[6]]
   out[m][mask]=dict(frozen_historical_bestS=S0,heldout_trials=r[3],hits=r[2],cumulative_prefix_rates=p,segment_conditional=[p[0],*[p[j]/p[j-1]if p[j-1]else None for j in range(1,len(p))]])
 ratios={}
 for mask in ['MASK1','MASK2']:
  ratios[mask]={}
  for m in ['K0','K0_LOW']:
   r,k=out['R_6_3'][mask],out[m][mask]
   ratios[mask][m]=dict(cumulative=[a/b if b else None for a,b in zip(r['cumulative_prefix_rates'],k['cumulative_prefix_rates'])],per_segment=[a/b if b else None for a,b in zip(r['segment_conditional'],k['segment_conditional'])])
 saved=read(ROOT/'results/fork_signature_20261031/SAVED_FIRST_RETURNS_FULL.json')['groups'];wanted=['766/R_6_3_W2/ORIGINAL','766/K0_W1/ORIGINAL','766/R_6_3_W2_NULL/NULL','766/K0_W1_NULL/NULL']
 save('776_HISTORICAL_PREFIX_AND_COUNTS.json',dict(status='LATE_DESCRIPTIVE',machines=out,ratios=ratios,whole_card={a:dict(n=saved[a]['n'],both4=saved[a]['both4'])for a in wanted},far_band_uniform_expectation=dict(opportunities=32*36,p=1/83,expected=32*36/83,scope='1152 raw pair-clock opportunities; uniform independent-label arithmetic only, not a matched no-double null'),choice='Historical own-bestS is copied from the pre-existing776 selection, never selected by this step. Uniform-menu prefix ratios remain separately reported.'))
def main():
 saved_menu();historical_detail();full_midrank();exact_tails();filters();checkpoint('delivery_descriptive',passed=True)
def pilot_done():
 import cohort779 as H,power779 as P
 H.pilot_finish();saved_menu();owner_implied()
 if state()['instrument']:P.run()
 else:save('STOP.json',dict(label='INSTRUMENT_WEAK',main='NOT_RUN',reason='Frozen pilot instrument gate failed'))
