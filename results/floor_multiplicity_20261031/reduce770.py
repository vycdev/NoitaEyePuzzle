print('770_REDUCE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from common770 import *
ENDPOINTS=['CM','CMm','NOBIN','NOBINm','CM5','CMm5','CMm5F']
def validate_rows(rs,expected):
 assert len(rs)==sum(expected.values()),(len(rs),expected)
 assert dict(collections.Counter(r['id'] for r in rs))==expected
 assert len({(r['trial'],r['id']) for r in rs})==len(rs)
 assert all(r['trial']==766200000+r['index'] and r['stage']=='main' for r in rs)
 for a,n in expected.items():assert sorted(r['index'] for r in rs if r['id']==a)==list(range(n))
 return True
def tables(rs,expected):
 validate_rows(rs,expected);out={}
 for cell,n in expected.items():
  for lang in ['all','en','fi']:
   ss=[r for r in rs if r['id']==cell and (lang=='all' or r['language']==lang)];assert len(ss)==(n if lang=='all' else n//2)
   measured=[r for r in ss if r['redetected']];mf=[r for r in measured if r['MF']];corners=[r for r in ss if r['CMm5']]
   scalars={k:desc([r.get(k) for r in measured]) for k in ['M_merged','X','closures_u','closures_m','multiplicity']}
   old=dict(passages=[r['passages']>=18 for r in ss],extras=[r['extras']>=13 for r in ss],closures=[r['closures']>=69 and r['closure_status']!='UNKNOWN' for r in ss],noncommuting=[r['noncommuting']>=119 for r in ss],triangle_agreements=[r['triangle_agreements']>=25 and r['triangle_failures']==0 for r in ss])
   floors={k:event([r['merged_gates'][k] for r in measured]) for k in ['merged_windows','merged_closures','triangle_agreements','noncommuting']}
   two=[sum(bool(r['joint'])==a and bool(r['MF'])==b for r in measured) for a,b in [(False,False),(False,True),(True,False),(True,True)]]
   ranks={}
   for cond,v in [('all',measured),('given_MF',mf)]:
    ranks[cond]={}
    for k,target in [('M_merged',12),('X',6),('multiplicity',69/7)]:
     values=[r[k] for r in v if r.get(k) is not None];ranks[cond][k]=dict(n=len(values),below=sum(x<target for x in values),equal=sum(x==target for x in values),above=sum(x>target for x in values),midrank=(sum(x<target for x in values)+.5*sum(x==target for x in values))/len(values) if values else None)
    ranks[cond]['MX_quadrants']={f'{a}/{b}':sum((r['M_merged']>=12)==a and (r['X']>=6)==b for r in v) for a,b in itertools.product([False,True],repeat=2)}
   out[cell+'/'+lang]=dict(n=len(ss),redetected_n=len(measured),scalar=scalars,endpoints={k:event([bool(r[k]) for r in ss]) for k in ENDPOINTS},old_floors={k:event(v) for k,v in old.items()},old_joint=event([r['joint'] for r in ss]),merged_floors=floors,MF=event([r['MF'] for r in measured]),old_joint_MF_2x2=two,first_failure_old=dict(collections.Counter(r['first_failed'] for r in ss)),first_failure_merged=dict(collections.Counter(r['first_failed_merged'] for r in measured)),gates_inside_MF={k:event([r['nonfloor_gates'][k] for r in mf]) for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band']},eye_ranks=ranks,CMm5_corners=[dict(trial=r['trial'],language=r['language'],histogram=r['class_histogram'],n5=r['n5'],R=r['R'],J=r['J']) for r in corners],CMm5_histogram_counts=dict(collections.Counter(canon(r['class_histogram']) for r in corners)))
 dec=dict(CMm_pairs={a:paired([r for r in rs if r['id']==PRIMARY[0]],[r for r in rs if r['id']==a],'CMm') for a in PRIMARY[1:]},own_null=paired([r for r in rs if r['id']==PRIMARY[0]],[r for r in rs if r['id']==NULLS[0]],'CMm'),CMm5F={a:sum(r['CMm5F'] for r in rs if r['id']==a) for a in PRIMARY})
 pp={}
 for a in PRIMARY[1:]:
  for e in ['CMm','NOBINm','CMm5','CMm5F']:pp[PRIMARY[0]+'/'+a+'/'+e]=paired([r for r in rs if r['id']==PRIMARY[0]],[r for r in rs if r['id']==a],e)
 for arm in PRIMARY:
  if arm+'_NULL' in expected:pp[arm+'/'+arm+'_NULL/CMm']=paired([r for r in rs if r['id']==arm],[r for r in rs if r['id']==arm+'_NULL'],'CMm')
 ff={}
 for arm in [PRIMARY[0],PRIMARY[1]]:
  v=[r for r in rs if r['id']==arm and r['redetected']];added=[r for r in v if r['MF'] and not r['joint']];attributed=sum((r['passages']<18 or r['closures']<69 or r['closure_status']=='UNKNOWN') and r['M_merged']>=12 and r['closures_m']>=7 for r in added);ff[arm]=dict(n=len(v),MF=sum(r['MF'] for r in v),old_joint=sum(r['joint'] for r in v),added=len(added),added_fail_old_binding=attributed)
 mf=sum(x['MF'] for x in ff.values());old=sum(x['old_joint'] for x in ff.values());ad=sum(x['added'] for x in ff.values());af=sum(x['added_fail_old_binding'] for x in ff.values());floor='FLOOR_BY_RESTARTS' if mf>=2*old and ad>0 and af>=.5*ad else 'FLOOR_SAME'
 return dict(expected=expected,groups=out,paired=pp,decision=dec,floor=dict(label=floor,arms=ff,pooled=dict(MF=mf,old_joint=old,added=ad,added_fail_old_binding=af)))
def renderer(z,label):
 lines=[f'Merged label: {label}',f"Floor label: {z['floor']['label']}",'','|Cell|n|M|X|multiplicity|old joint|MF|CMm|NOBINm|CMm5|CMm5F|','|---|---:|---|---|---|---:|---:|---|---|---|---|']
 for a in z['expected']:
  t=z['groups'][a+'/all'];sc=t['scalar'];en=t['endpoints'];ev=lambda k:f"{en[k]['k']} {en[k]['exact95']}";lines.append(f"|{a}|{t['n']}|{sc['M_merged']['median']}|{sc['X']['median']}|{sc['multiplicity']['median']}|{t['old_joint']['k']}|{t['MF']['k']}|{ev('CMm')}|{ev('NOBINm')}|{ev('CMm5')}|{ev('CMm5F')}|")
 return '\n'.join(lines)+'\n'
