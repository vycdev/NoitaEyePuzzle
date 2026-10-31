"""Report-only saved cohort recount; no saved value can choose a fresh dial."""
from base766 import *
import reduce766 as V

def normal(r):
 z=dict(r);sizes=z.get('component_sizes',z.get('sizes'))
 if sizes is None:sizes=sorted(int(k)for k,v in z.get('component_histogram',z.get('class_histogram',{})).items()for _ in range(v)if int(k)>1)
 z['component_sizes']=sizes;z['largest']=max(sizes,default=0);z['small5']=z['largest']<=5
 if 'lag'not in z:z['lag']=z.get('lag_counts',[0]*64)
 z['bins']=[sum(z['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
 if 'CM'not in z:
  if 'C5'in z:z['CM']=z['C5']
  else:z.update(R.gates(z))
 if 'gates'not in z:
  hits={k:z[k]>=v and (k!='closures' or z['closure_status']!='UNKNOWN') and (k!='triangle_agreements' or z['triangle_failures']==0)for k,v in FLOORS.items()};gg={**hits,'no_doubles':z['doubles']==0,'S2_band':45<=z['S2']<=95,'bin1':z['bins'][0]<=6,'bin2':z['bins'][1]>=8,'R_band':327<=z['R']<=399,'J_band':100<=z['J']<=122};z['gates']=gg;z['NOBIN']=all(v for k,v in gg.items()if k not in['bin1','bin2'])
 z['floor_S2']=z['joint']and 45<=z['S2']<=95;z['CM5']=z['CM']and z['small5'];z['NOBIN5']=z.get('NOBIN',False)and z['small5'];return z

def summary(rs):
 v=[normal(r)for r in rs];out={}
 for a in sorted({r['id']for r in v}):
  z=[r for r in v if r['id']==a];fs=[r for r in z if r['floor_S2']];out[a]=dict(n=len(z),largest=describe([r['largest']for r in z]),S2=describe([r['S2']for r in z]),small5=event([r['small5']for r in z]),floor_S2=event([r['floor_S2']for r in z]),floor_S2_small5_count=sum(r['small5']for r in fs),floor_S2_small5_share=event([r['small5']for r in fs]),CM=event([r['CM']for r in z]),CM5=event([r['CM5']for r in z]),NOBIN5=event([r['NOBIN5']for r in z]))
 return out

def run():
 clock('stage1_start');rep=read(D/'REPAIRS.json');rep['events'].append(dict(kind='precohort_no_value',description='Saved751 schema lacks event_bins; descriptive frozen-gate adapter now computes gates directly without an unused event-bin branch; no output values existed'));save('REPAIRS.json',rep);out={};allsets={}
 for step,folder in[(762,SAVED762),(759,SAVED759),(752,SAVED752),(764,SAVED764),(751,SAVED751)]:
  rs=list(rows(folder/'rows.jsonl'))
  if step in[752,751]:rs=[r for r in rs if not r['control']]
  allsets[step]=[normal(r)for r in rs];out[str(step)]=summary(rs)
 save('SAVED_COUNTS.json',dict(status='DESCRIPTIVE',cells=out))
 # Full gate discordances by book and source same-letter count tertiles.
 rs=allsets[762];src={}
 for s in rows(SAVED762/'sources.jsonl'):
  pt=s['pt'];src[(s['trial'],s['w'],s.get('mode','F4'))]=sum(n*(n-1)//2 for n in collections.Counter(sum(pt,[])).values())
 vals=sorted(src.values());cuts=[vals[len(vals)//3],vals[2*len(vals)//3]];strata={};paired_out={}
 for a in sorted({r['id']for r in rs}):
  sub=[r for r in rs if r['id']==a]
  for scope in['book','source_tie_count']:
   def key(r):
    if scope=='book':return str(r['book'])
    v=src[(r['trial'],r['w'],r.get('mode','F4'))];return'low'if v<=cuts[0]else'middle'if v<=cuts[1]else'high'
   for k in sorted({key(r)for r in sub}):
    v=[r for r in sub if key(r)==k];fs=[r for r in v if r['floor_S2']];strata[a+'/'+scope+'/'+k]=dict(n=len(v),CM=event([r['CM']for r in v]),CM5=event([r['CM5']for r in v]),NOBIN=event([r['NOBIN']for r in v]),NOBIN5=event([r['NOBIN5']for r in v]),floor_S2_small5=event([r['small5']for r in fs]),gates={g:event([r['gates'][g]for r in v])for g in v[0]['gates']},gate_failures_among_NOBIN={g:sum(r['NOBIN']and not r['gates'][g]for r in v)for g in['bin1','bin2']})
 for w in[1,2,3]:
  aa='R_6_3_F4_w'+str(w);bb='K0_F4_w'+str(w);by={(r['trial'],r['id']):r for r in rs};ts=sorted({t for t,a in by if a==aa}&{t for t,a in by if a==bb})
  for scope in['all','book','source_tie_count']:
   def key(t):
    if scope=='all':return'all'
    if scope=='book':return str(by[t,aa]['book'])
    v=src[(t,w,'F4')];return'low'if v<=cuts[0]else'middle'if v<=cuts[1]else'high'
   for kk in sorted({key(t)for t in ts}):
    pp=[(by[t,aa],by[t,bb])for t in ts if key(t)==kk]
    for x,y in pp:assert x['source_hash']==y['source_hash']
    paired_out[str(w)+'/'+scope+'/'+kk]=dict(n=len(pp),events={f:paired([x[f]for x,y in pp],[y[f]for x,y in pp])for f in['CM','CM5','NOBIN','NOBIN5','small5']},gate_discordances={g:paired([x['gates'][g]for x,y in pp],[y['gates'][g]for x,y in pp])for g in pp[0][0]['gates']},floor_S2_both_small5=paired([x['small5']for x,y in pp if x['floor_S2']and y['floor_S2']],[y['small5']for x,y in pp if x['floor_S2']and y['floor_S2']]))
 save('SAVED_DISCORDANCES.json',dict(status='DESCRIPTIVE',source_tie_count='all unordered pairs of positions carrying the same true plaintext symbol, all1027 positions; tertiles pooled saved sources',cuts=cuts,strata=strata,pairs=paired_out))
 # Eight saved prose originals, with literal plaintext multiplicities.
 prose=[]
 for q in rows(SAVED751/'packets.jsonl'):
  if q['control']or q['id']!='K0':continue
  pt=q.get('pt',q.get('source',{}).get('pt'));assert pt is not None
  flat=sum(pt,[]);cts=collections.Counter(flat);prose.append(dict(trial=q['trial'],language=q['language'],largest_plaintext_class=max(cts.values()),plaintext_class_histogram=dict(collections.Counter(cts.values())),copies_above5=sum(n>5 for n in cts.values()),total_positions=len(flat)))
  if len(prose)==8:break
 assert len(prose)==8;save('PROSE_SOURCE_COPIES.json',dict(status='DESCRIPTIVE',eye_maximum=5,sources=prose,note='Literal same-symbol classes are a source diagnostic, not the detected passage components; prose C5 clean-group failure is separately recounted.'))
 clock('stage1_complete',saved_rows={str(k):len(v)for k,v in allsets.items()})

def verify_context():
 clock('saved_context_check_start');v=read(D/'SAVED_COUNTS.json')['cells'];expect={
 '762':{'K0_F4_w2':[37,204,3072,239,6,6,2,3],'R_6_3_F4_w2':[13,1215,3072,84,14,9,4,10],'K0_F4_w1':[13,174,768,15,2,4,1,1],'K0_F4_w3':[84,5,768,131,0,0,0,0],'R_6_3_F4_w3':[77,9,768,97,1,13,0,0]},
 '759':{'K0_w2':[38,209,1536,174,11,0,0,9],'R_6_3_w2':[16,573,1536,123,22,23,9,14],'K0_w1':[13,363,1536,93,12,6,1,10],'K0_w1_NULL':[16,70,512,6,1,1,1,1],'R_6_3_w1':[5,299,512,13,5,4,2,2],'K0_w3':[84,1,512,110,0,0,0,0],'R_6_3_w3':[76,9,512,108,2,12,0,1]},
 '752':{'K0':[40,276,2048,250,20,1,0,None],'R_6_3':[19,787,2048,168,34,31,12,None],'IRREG':[21.5,779,2048,174,29,22,5,None]},
 '764':{'K0_w2':[41.5,32,256,38,0,0,0,0],'R_6_3_w2':[13,104,256,22,5,4,1,2],'TWIN41_R6C3':[16,101,256,16,5,8,5,5],'UNEQUAL43_39_R6C3':[17,101,256,14,2,5,2,2]}}
 checks=[]
 for step,arms in expect.items():
  for arm,e in arms.items():
   aa=arm.removesuffix('_w2')if step=='764'else arm
   if aa not in v[step]:
    # Prior764 used explicit w2 suffixes for its report-only odd keys.
    aa=next((a for a in v[step]if a.startswith(arm)),arm)
   if aa not in v[step]:checks.append(dict(step=step,arm=arm,status='MISSING_ARM',available=list(v[step])));continue
   c=v[step][aa];actual=[c['largest']['median'],c['small5']['count'],c['n'],c['floor_S2']['count'],c['floor_S2_small5_count'],c['CM']['count'],c['CM5']['count'],c['NOBIN5']['count']];diff=[dict(field=f,expected=x,actual=y)for f,x,y in zip(['median_largest','small5','n','floors_S2','floors_S2_small5','CM','CM5','NOBIN5'],e,actual)if x is not None and x!=y];checks.append(dict(step=step,arm=arm,actual_arm=aa,expected=e,actual=actual,status='CORRECTED'if diff else'CONFIRMED',differences=diff))
 for a,small,cm in[('K0',24,38),('K0_LOW',146,42),('R_6_3',318,186)]:
  c=v['751'][a];actual=[c['n'],c['small5']['count'],c['CM']['count'],c['CM5']['count']];e=[1024,small,cm,0];checks.append(dict(step='751',arm=a,expected=e,actual=actual,status='CONFIRMED'if e==actual else'CORRECTED'))
 z=dict(status='DESCRIPTIVE',all_confirmed=all(x['status']=='CONFIRMED'for x in checks),checks=checks);save('OWNER_COUNTS_CHECK.json',z)
 for x in checks:print('SAVED_CONTEXT',canon(x),flush=True)
 clock('saved_context_check_complete',all_confirmed=z['all_confirmed'])
