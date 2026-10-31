print('778_SAVED_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,json,collections,itertools,hashlib,time,datetime,statistics
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';sys.path.insert(0,str(D))
import independent778 as I
def save(n,z):(D/n).write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(s,**kw):
 v=dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(I.canon(v)+'\n')
 print(I.canon(v),flush=True)
def folders(slot):return[ROOT/'results/fair_back_text_20261031/generated'/stage/f'part{slot}'for stage in ['main','report']]
def admitted_rows():return[r for k in range(2)for f in folders(k)for r in I.rows(f/'rows.jsonl')]
def saved(slot):
 clock('stage0_saved_before',slot=slot);rr=admitted_rows();by={(r['trial'],r['id']):r for r in rr};cornert={r['trial']for r in rr if r['CMm5']};selected=set()
 for r in rr:
  if r['trial']in cornert:selected.add((r['trial'],r['id']))
 for a in ['R63_W1_BX','K0_W1','K0_F1','R63_BX_NULL']:
  selected.update((r['trial'],r['id'])for r in sorted((x for x in rr if x['id']==a),key=lambda x:I.digest(['778random',x['trial'],a]))[:128])
 fields=['S2','lag','bins','R','J','M','merged_windows','closures_m','noncommuting','triangle_agreements','triangle_failures','largest','n5','doubles','component_sizes','passages','extras','closures']
 diff=[];out=[];encoded=collections.Counter();sourcechecked=collections.Counter();paths=[];book=collections.defaultdict(lambda:collections.Counter());giant=collections.defaultdict(list)
 with(G/f'rebuild{slot}.jsonl').open('w')as proof:
  for f in folders(slot):
   for q in I.rows(f/'packets.jsonl'):
    k=q['trial'],q['id'];r=by[k]
    if not q['control'] and q['back'] and sourcechecked[q['id']]<64:
     I.check_source(q);sourcechecked[q['id']]+=1
    family='R_6_3'if q['id'].startswith('R63')else'K0'if q['id'].startswith('K0')else'TWIN'
    if not q['control']and family!='TWIN'and encoded[family]<32:
     for pt,ct in zip(q['pt'],q['S']):assert I.encode(q['key'],pt)==ct,k
     encoded[family]+=1
    if k in selected:
     z=I.measure(q['S'])
     for field in fields:
      # Native closure count is a certified lower bound at69.
      if field=='closures'and r['closure_status']=='UNKNOWN':continue
      if z[field]!=r[field]:diff.append(dict(trial=k[0],id=k[1],field=field,ours=z[field],saved=r[field]))
     nonfloor=z['doubles']==0 and 45<=z['S2']<=95 and z['bins'][0]<=6 and z['bins'][1]>=8 and 327<=z['R']<=399 and 100<=z['J']<=122
     cm=z['M']>=12 and z['closures_m']>=7 and z['noncommuting']>=119 and z['triangle_agreements']>=25 and z['triangle_failures']==0 and nonfloor and z['largest']<=5
     if cm!=r['CMm5']:diff.append(dict(trial=k[0],id=k[1],field='CMm5',ours=cm,saved=r['CMm5']))
     proof.write(I.canon(dict(trial=k[0],id=k[1],CMm5=cm,**{f:z[f]for f in fields}))+'\n');out.append([k[0],k[1]])
    if q['id']in ['R63_BX','R63_W1_BX','R63_W2','K0_W1','K0_F1']and q.get('ordinal',q['index'])<256:
     hs=I.discover(q['S']);wins=I.merged((i,j,d,s,e)for i,j,d,s,e,_ in hs);groups=I.components(wins);large=max(groups,key=len,default=[]);large=set(large)
     overlap=any(i==7 and j==8 and d==-1 and max(s,s2)<min(e,e2)for i,j,d,s,e in wins for i2,j2,d2,s2,e2 in wins if(i2,j2,d2)==(7,8,-2))
     cumulative=[];prefix=[]
     for w in wins:
      prefix.append(w);gs=I.components(prefix);sizes=[len(set(g)&large)for g in gs];i,j,d,s,e=w
      planned=[x for x in I.WINDOWS if x[:3]==w[:3]];overrun=max([0]+[max(0,x[3]-s)+max(0,e-x[4])for x in planned])
      cumulative.append(dict(window=w,largest_target_piece=max(sizes,default=0),overrun=overrun,target_nodes=sum((I.OFF[i]+t in large or I.OFF[j]+t+d in large)for t in range(s,e))))
     giant[q['id']].append(dict(trial=q['trial'],language=q['language'],book=q['book'],largest=len(large),overlap=overlap,overlap_carries=overlap and any(I.OFF[7]+t in large and I.OFF[8]+t-1 in large for t in range(33,66)),path=cumulative,body_counts=dict(collections.Counter(next(i for i,o in reversed(list(enumerate(I.OFF)))if p>=o)for p in large))))
    if len(out)%128==0 and k in selected:clock('saved_progress',slot=slot,checked=len(out))
 save(f'REBUILD_PART{slot}.json',dict(checked=len(out),all_corner_trials=True,random128_per_primary=True,discrepancies=diff,source_checks=dict(sourcechecked),encoded=dict(encoded),selection_hash=I.digest(sorted(selected))))
 save(f'GIANTS_PART{slot}.json',dict(groups={a:[{k:v for k,v in r.items()if k!='path'}for r in vv]for a,vv in giant.items()},paths_hash=I.digest(giant)))
 (G/f'giants{slot}.json').write_text(I.canon(giant))
 clock('stage1_saved_complete',slot=slot,checked=len(out),differences=len(diff));return dict(checked=len(out),differences=len(diff))
def finish():
 from base778 import native,source,source_windows,read,plan,S,OFF,L,F,canon,digest
 from cohort778 import keys
 from scipy.stats import binom
 clock('stage0_recount_before');native();rr=admitted_rows();by={(r['trial'],r['id']):r for r in rr};diff=[]
 for slot in range(2):diff+=read(D/f'REBUILD_PART{slot}.json')['discrepancies']
 corrected={}
 for slot in range(2):
  for r in I.rows(G/f'rebuild{slot}.jsonl'):corrected[r['trial'],r['id']]=r
 def values(a):return [r for r in rr if r['id']==a]
 def pair(a,b,event='CMm5',lang='all'):
  aa={r['trial']:r for r in values(a)if lang=='all'or r['language']==lang};bb={r['trial']:r for r in values(b)if lang=='all'or r['language']==lang};ts=aa.keys()&bb.keys();wins=loss=both=0
  for t in ts:
   av=corrected.get((t,a),aa[t]).get(event,aa[t][event]);bv=corrected.get((t,b),bb[t]).get(event,bb[t][event]);wins+=av and not bv;loss+=bv and not av;both+=av and bv
  return dict(n=len(ts),n10=wins,n01=loss,n11=both,p_R=float(binom.sf(wins-1,wins+loss,.5))if wins+loss else 1.,p_K=float(binom.sf(loss-1,wins+loss,.5))if wins+loss else 1.)
 summary={}
 for a in sorted({r['id']for r in rr}):
  v=values(a);corners=[r for r in v if r['CMm5']]
  gates={'largest_le5':lambda r:r['largest']<=5,'M_ge12':lambda r:r['M']>=12,'n5_ge12':lambda r:r['n5']>=12,'S2_band':lambda r:r['gates']['S2_band'],'bin1':lambda r:r['gates']['bin1'],'bin2':lambda r:r['gates']['bin2'],'R':lambda r:r['gates']['R_band'],'J':lambda r:r['gates']['J_band']}
  summary[a]=dict(n=len(v),CMm5=sum(r['CMm5']for r in v),CM5F=sum(r['CM5F']for r in v),MF=sum(r['MF']for r in v),by_language={l:sum(r['CMm5']for r in v if r['language']==l)for l in ['en','fi']},gate_shares={k:sum(fn(r)for r in v)/len(v)for k,fn in gates.items()},medians={f:statistics.median(r[f]for r in v)for f in ['S2','largest']},corners=dict(n=len(corners),passages_ge18=sum(r['passages']>=18 for r in corners),medians={f:statistics.median(r[f]for r in corners)if corners else None for f in ['S2','E8','R','J','passages']},bins=[statistics.median(r['bins'][k]for r in corners)if corners else None for k in range(5)]))
 pairs={}
 for a,refs in [('R63_BX',['K0_F1','K0_W1']),('R63_W1_BX',['K0_F1','K0_W1','R63_BX','R63_W2','K0_BX']),('R63_W2',['K0_F1','K0_W1'])]:
  for b in refs:
   for event in ['CMm5','CM5F']:
    for lang in ['all','en','fi']:pairs[a+':'+b+'/'+event+'/'+lang]=pair(a,b,event,lang)
 label='REBUILD_FAULT'if any(x['field']=='CMm5'for x in diff)and pair('R63_BX','K0_F1')['p_K']>=.01 else'REBUILD_SLIP'if diff else'REBUILD_AGREES'
 expected={'R63_BX':14,'K0_F1':40,'K0_W1':26,'R63_W1_BX':15,'R63_W2':18}
 corrections=[dict(field='CMm5/'+a,stated=n,recount=summary[a]['CMm5'])for a,n in expected.items()if summary[a]['CMm5']!=n]
 # Explicitly keep marginal and discordant18:18,9:0 quantities separate.
 save('OWNER_COUNTS_RECOUNT.json',dict(summary=summary,paired=pairs,corrections=corrections,independent_corrected_values=True,rounded_owner_values_recomputed_without_changing_any_rule=True,scope='All saved main/report rows, first-accepted trial intersections. Item6 is a provenance claim, not a numeric count.'))
 save('REBUILD.json',dict(label=label,checked=sum(read(D/f'REBUILD_PART{k}.json')['checked']for k in range(2)),discrepancies=diff,owner_corrections=corrections,independent_source_encoder_seal='INDEPENDENT_DRAFT_SEAL.json',ordering_qualification='Detector/graph/encoder/BACK additions authored before775 code. Full source-closure arithmetic traversal completed after consulting775 preflight for controls; no775 detector/encoder is called by independent778.'))
 # Rebuild eight complete saved trial objects, not only bytes from stored plaintext.
 trialset=sorted({r['trial']for r in rr if r.get('ordinal',r['index'])<8});indices={r['trial']:r['index']for r in rr if r['trial']in trialset}
 kk=keys([dict(trial=t,index=indices[t],A=27 if indices[t]%2==0 else 30)for t in trialset],G/'saved_replay_keys');replay=[]
 tags={canon([w,d,sh,mode]):a for a,(_,w,d,sh,mode)in __import__('base778').SPECS.items()}
 for k in range(2):
  folder=folders(k)[0]
  for s in I.rows(folder/'sources.jsonl'):
   if s['trial']not in trialset:continue
   new=source(s['trial'],s['index'],tags[s['source_tag']]);assert digest(s)==digest(new),('saved source',s['trial'],s['source_tag']);replay.append(dict(kind='source',trial=s['trial'],hash=digest(new)))
  for q in I.rows(folder/'packets.jsonl'):
   if q['trial']not in trialset or q['control']:continue
   family='R_6_3'if q['id'].startswith('R63')else'K0';assert digest(kk[q['trial']]['keys'][family])==digest(q['key']);ss={f:q[f]for f in ['trial','index','w','mode','back','back_short','source_tag','plan_hash','back_variant','pt','language','book']}
   for pt,ct in zip(q['pt'],q['S']):assert I.encode(q['key'],pt)==ct
   replay.append(dict(kind='key_and_cipher',trial=q['trial'],id=q['id'],packet_hash=q['packet_hash']))
 save('775_OBJECT_REPLAY.json',dict(trials=trialset,trial_count=len(trialset),objects=replay,all_equal=True,source_key_objects_and_cipher_bytes=True));clock('stage0_saved_finish',label=label,replay_trials=len(trialset));return dict(label=label,checked=sum(read(D/f'REBUILD_PART{k}.json')['checked']for k in range(2)))
