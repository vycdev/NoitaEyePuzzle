print('790_CENSUS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from observe790 import *
from scipy.stats import beta,binom
from functools import lru_cache
@lru_cache(None)
def ci(k,n,alpha=.05):
 if not n:return [None,None]
 return [float(beta.ppf(alpha/2,k,n-k+1))if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k))if k<n else 1.]
def event(k,n):return dict(k=int(k),n=int(n),rate=k/n if n else None,exact95=ci(k,n),status='DEFINED'if n else'UNDEFINED')
def four(a,b):
 assert len(a)==len(b);ct=[0]*4
 for x,y in zip(a,b):ct[2*bool(x)+bool(y)]+=1
 return ct
def paired(a,b):
 ct=four(a,b);n=sum(ct);w,l=ct[2],ct[1];d=w+l
 # Bonferroni intervals for the two discordant cells give >=95% difference coverage.
 wi,li=ci(w,n,.025),ci(l,n,.025)
 return dict(table00_01_10_11=ct,n=n,a_only=w,b_only=l,discordances=d,a_share=event(w,d),difference_a_minus_b=(w-l)/n if n else None,paired_difference_conservative95=[wi[0]-li[1],wi[1]-li[0]]if n else[None,None],p_a_above_b=float(binom.sf(w-1,d,.5))if d else None,p_b_above_a=float(binom.sf(l-1,d,.5))if d else None,inference='RETROSPECTIVE_DESCRIPTIVE; exact conditional tails are not a fresh test')
def distribution(v):
 n=len(v);ct=collections.Counter(v);vv=sorted(v)
 return dict(n=n,histogram={str(k):ct[k]for k in sorted(ct)},median=statistics.median(vv)if n else None,min=min(vv)if n else None,max=max(vv)if n else None)
def load():
 by={};idx=read(D/'ROW_INDEX.json')
 for study,paths in PATHS.items():
  rr=[]
  for folder in paths:
   rr.extend(r for r in rows(folder/'rows.jsonl')if allowed(r,study))
  assert len(rr)==idx[study]['rows']and dict(collections.Counter(r['id']for r in rr))==idx[study]['counts'];assert len({key(r,study)for r in rr})==len(rr)
  assert digest([key(r,study)for r in rr])==idx[study]['row_order_hash']
  for r in rr:
   assert r['stage']=='main'and r['trial']==int(study)*1000000+200000+r['index'];assert r['language']==('en'if r['index']%2==0 else'fi');assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);assert r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]and r['S2']==sum(r['lag'][:32]);r['_p']=evaluate(r)
  mapping={(r['trial'],r['id']):r for r in rr}
  for r in rr:
   if r['control']:
    p=mapping[r['trial'],r['id'].removesuffix('_NULL')];assert r['parent_hash']==p['packet_hash'];assert all(p[f]==r[f]for f in ['index','book','language','source_hash'])
  for a in PRIMARY[study]:assert sorted(r['index']for r in rr if r['id']==a)==list(range(4096))
  by[study]=rr
 return by
EVENTS=['base','old','merged','le5','fives','base5','base5F','CM','CMm','CM5','CM5F','CMm5','CMm5F']
def summarize(v):
 pp=[r['_p']for r in v];n=len(v);truth=collections.Counter(''.join(str(int(p[k]))for k in ['base','old','merged','le5','fives','CM5F','CMm5'])for p in pp)
 condition={}
 for mask in ['ALL','base','base5','base5F']:
  sub=[p for p in pp if mask=='ALL'or p[mask]]
  condition[mask]=dict(n=len(sub),old=event(sum(p['old']for p in sub),len(sub)),merged=event(sum(p['merged']for p in sub),len(sub)),pair=paired([p['old']for p in sub],[p['merged']for p in sub]))
 oldfail=collections.Counter(','.join(k for k,v in p['hits'].items()if not v)or'PASS'for p in pp);corners=[r for r in v if r['_p']['CMm5']]
 return dict(n=n,events={e:event(sum(p[e]for p in pp),n)for e in EVENTS},final_old_new=paired([p['CM5F']for p in pp],[p['CMm5']for p in pp]),floor_conditions=condition,truth_columns=['base','old_floor','merged_floor','largest_le5','n5_ge12','CM5F','CMm5'],truth=dict(sorted(truth.items())),old_all_failures=dict(sorted(oldfail.items())),old_first_failure=dict(collections.Counter(next((k for k,x in p['hits'].items()if not x),'PASS')for p in pp)),each_old_floor={f:event(sum(p['hits'][f]for p in pp),n)for f in ['passages','extras','closures','noncommuting','triangle_agreements']},each_merged_floor={f:event(sum(p['merged_hits'][f]for p in pp),n)for f in ['merged_windows','merged_closures','noncommuting','triangle_agreements']},scalars={f:distribution([r[f]for r in v])for f in ['passages','extras','merged_windows','X','closures','closures_m','noncommuting','triangle_agreements','largest','n5','S2']},raw_closure_status=dict(collections.Counter(r['closure_status']for r in v)),raw_closure_value_status=dict(collections.Counter(str(r['closures'])+'/'+r['closure_status']for r in v)),whole_histograms=dict(collections.Counter(canon(r['class_histogram'])for r in v)),source_objects=len({(r['trial'],r['source_hash'])for r in v}),trial_count=len({r['trial']for r in v}),books=dict(collections.Counter(str(r['book'])for r in v)),languages=dict(collections.Counter(r['language']for r in v)),corner_old_failures=dict(collections.Counter(','.join(k for k,x in r['_p']['hits'].items()if not x)or'PASS'for r in corners)),new_only_decomposition=dict(n=sum(p['CMm5']and not p['CM5F']for p in pp),n5_failure=sum(p['CMm5']and not p['CM5F']and not p['fives']for p in pp),raw_failure_with_fives=sum(p['CMm5']and not p['CM5F']and p['fives']for p in pp)))
def join(rr,a,b):
 aa={r['trial']:r for r in rr if r['id']==a};bb={r['trial']:r for r in rr if r['id']==b};ts=sorted(aa.keys()&bb.keys());pairs=[]
 for t in ts:
  x,y=aa[t],bb[t];assert all(x[f]==y[f]for f in ['trial','book','language','index'])
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash']
  pairs.append((x,y))
 return pairs
PAIRS={'782':[('R63_SB3L',a)for a in ['IRREG_SB3L','K0_F2L','K0_F3L','K0_FSL']]+[('IRREG_SB3L',a)for a in ['K0_F2L','K0_F3L','K0_FSL']], '787':[('Q4',a)for a in ['Q4_WIDE','I_ARC','I_SB3L','R63_SB3L','K0_F1L','K0_FSL']]+[('I_ARC',a)for a in ['I_SB3L','Q4_WIDE','K0_F1L','K0_FSL']]}
def build(by):
 z=dict(label='AUDIT_COMPLETE',incremental_information='UNIDENTIFIED',comparisons='RETROSPECTIVE_DESCRIPTIVE',groups={},paired={},nulls={})
 for study,rr in by.items():
  for a in PRIMARY[study]+NULL[study]:
   vv=[r for r in rr if r['id']==a]
   strata=[('all',vv)]+[(lang,[r for r in vv if r['language']==lang])for lang in ['en','fi']]+[('book/'+str(b),[r for r in vv if r['book']==b])for b in sorted({r['book']for r in vv})]
   for tag,v in strata:z['groups'][study+'/'+a+'/'+tag]=summarize(v)
  for a,b in PAIRS[study]+[(a.removesuffix('_NULL'),a)for a in NULL[study]]:
   pairs=join(rr,a,b)
   for tag,p in [('all',pairs)]+[(lang,[(x,y)for x,y in pairs if x['language']==lang])for lang in ['en','fi']]+[('book/'+str(book),[(x,y)for x,y in pairs if x['book']==book])for book in sorted({x['book']for x,y in pairs})]:
    if not p:continue
    same=all(x['source_hash']==y['source_hash']for x,y in p)
    z['paired'][study+'/'+a+':'+b+'/'+tag]=dict(n=len(p),source_relation='SAME_TEXT_SAME_TRIAL'if same else'DIFFERENT_OWN_SOURCE_SAME_TRIAL_BOOK_KEY_BASE; not a same-text intervention',endpoints={e:paired([x['_p'][e]for x,y in p],[y['_p'][e]for x,y in p])for e in ['CM5F','CMm5','CMm5F','CM5','old','merged']})
  for an in NULL[study]:
   a=an.removesuffix('_NULL');pairs=join(rr,a,an);band={}
   for x,y in itertools.product([False,True],repeat=2):
    pp=[(p,q)for p,q in pairs if p['_p']['base_hits']['S2_band']==x and q['_p']['base_hits']['S2_band']==y]
    band[str(int(x))+str(int(y))]=dict(n=len(pp),endpoints={e:paired([p['_p'][e]for p,q in pp],[q['_p'][e]for p,q in pp])for e in ['old','merged','CM5F','CMm5']},parent_base=event(sum(p['_p']['base']for p,q in pp),len(pp)),null_base=event(sum(q['_p']['base']for p,q in pp),len(pp)))
   z['nulls'][study+'/'+a]=dict(n=len(pairs),S2_band_2x2=band,parent=summarize([x for x,y in pairs]),null=summarize([y for x,y in pairs]))
 return z
def render(z):
 lines=['Retrospective descriptive census; four-way columns are neither, merged only, old only, both.','','|Study/cell|n|base|base5|old CM5F|merged CMm5|00,01,10,11|old/merged floors given base5|','|---|---:|---:|---:|---:|---:|---|---|']
 for study,arms in PRIMARY.items():
  for a in arms:
   g=z['groups'][study+'/'+a+'/all'];e=g['events'];b=g['floor_conditions']['base5'];lines.append('|'+study+'/'+a+'|'+ '|'.join(str(x)for x in [g['n'],e['base']['k'],e['base5']['k'],e['CM5F']['k'],e['CMm5']['k']])+'|'+str(g['final_old_new']['table00_01_10_11'])+'|'+str(b['old']['k'])+'/'+str(b['n'])+' ; '+str(b['merged']['k'])+'/'+str(b['n'])+'|')
 return'\n'.join(lines)+'\n'
def export(z,base):
 base.mkdir(parents=True,exist_ok=True);save('CENSUS_ALL.json',z,base);(base/'CENSUS.md').write_text(render(z))
 for study in PRIMARY:
  compact={k:v for k,v in z['groups'].items()if k.startswith(study+'/')and '/book/'not in k}
  for v in compact.values():
   v.pop('whole_histograms',None);v.pop('scalars',None)
  save('CENSUS_'+study+'.json',dict(groups=compact,paired={k:v for k,v in z['paired'].items()if k.startswith(study+'/')and '/book/'not in k}),base)
 # All distributions / histograms and book tables stay in manifest-bound full product.
 save('NULLS.json',z['nulls'],base)
def main():
 assert read(D/'PILOT.json')['status']=='PASS';clock('census_before');by=load();z=build(by)
 # Confirm every quoted total from both committed tables and the prompt.
 quotes={'782':dict(zip(PRIMARY['782'],zip([32,28,0,6,5],[136,102,22,36,53]))),'787':dict(zip(PRIMARY['787'],zip([41,21,41,19,29,3,3],[183,109,191,98,154,36,46])))}
 confirmed={}
 for study,arms in quotes.items():
  for a,(old,new)in arms.items():
   g=z['groups'][study+'/'+a+'/all'];assert(g['events']['CM5F']['k'],g['events']['CMm5']['k'])==(old,new)
   src=read(P782/('MAIN_TABLES_'+a+'_all.json'))['events']if study=='782'else read(P787/'MAIN_COMPACT_TABLES.json')['groups'][a+'/all']['events'];assert(src['CM5F'].get('count',src['CM5F'].get('k')),src['CMm5'].get('count',src['CMm5'].get('k')))==(old,new);confirmed[study+'/'+a]=dict(CM5F=old,CMm5=new)
 export(z,G/'census');save('QUOTED_COUNTS.json',dict(status='ALL_CONFIRMED',counts=confirmed));(D/'CENSUS.md').write_text(render(z))
 for study in PRIMARY:save('CENSUS_'+study+'.json',read(G/'census'/('CENSUS_'+study+'.json')))
 # Compact null summary without repeated scalar/whole-histogram bulk.
 ns=read(G/'census/NULLS.json')
 for v in ns.values():
  for side in ['parent','null']:
   v[side].pop('whole_histograms',None);v[side].pop('scalars',None)
 save('NULLS.json',ns)
 save('CENSUS_CHECKPOINT.json',clock('census_checkpoint',rows=sum(len(v)for v in by.values()),all_quoted_counts=True))
if __name__=='__main__':main()
