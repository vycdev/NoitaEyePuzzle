"""Stage1 saved-only diagnostics. No cipher or key draws."""
from base769 import *
B766=P766/'generated/main'
P763=LANE3/'results/branch_key_card_20261031/generated/main'
def cell_stats(rs):
 out={}
 for a in sorted({r['id']for r in rs}):
  z=[augment(r)for r in rs if r['id']==a];run=[r for r in z if r['RUN5']];small=[r for r in z if r['largest']<=5]
  out[a]=dict(n=len(z),small5=len(small),n5_under4=sum(r['n5']<4 for r in small),n5_12_15=sum(12<=r['n5']<=15 for r in small),n5_ge16=sum(r['n5']>=16 for r in small),RUN5=len(run),FS5=sum(r['FS5']for r in z),NOBIN5F=sum(r['NOBIN5F']for r in z),CM5F=sum(r['CM5F']for r in z),CM5=sum(r['CM5']for r in z),CM5_n5=[r['n5']for r in z if r['CM5']],median_bin1_RUN5=statistics.median(r['bins'][0]for r in run)if run else None,median_S2_RUN5=statistics.median(r['S2']for r in run)if run else None,gates_inside_RUN5={g:sum(r['gates'][g]for r in run)for g in z[0]['gates']})
 return out

def merged(q):
 _,hs,n=R.detect(q['S']);d=collections.defaultdict(list)
 for h in hs[:n]:d[h.i,h.j,h.d].append((h.s,h.t))
 m=0
 for intervals in d.values():
  end=-1
  for a,b in sorted(intervals):
   if a>end:m+=1;end=b
   else:end=max(end,b)
 r=R.score(q['S']);return dict(passages=n,merged_windows=m,extra_windows=n-m,largest=max(r['component_sizes'],default=0),closures=r['closures'],uncapped_closures=r['closures']if r['closure_status']=='EXACT'else None,closure_status=r['closure_status'])

def bijective(a,b):
 f={};inv={}
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in inv and inv[y]!=x:return False
  f[x]=y;inv[y]=x
 return True
LINKS=[(0,59,1,31),(0,59,1,61),(0,59,2,36),(0,59,2,71),(1,31,2,36),(1,61,2,71)]
def run_links(q):
 _,hs,n=R.detect(q['S']);out=[];pt=q['pt'];ct=q['S'];delay=q['key']['d']
 for i,s,j,u in LINKS:
  left=0;right=0
  while s-left-1>=0 and u-left-1>=0 and pt[i][s-left-1]==pt[j][u-left-1]:left+=1
  while s+right<L[i]and u+right<L[j]and pt[i][s+right]==pt[j][u+right]:right+=1
  a=s-left;b=s+right;v=u-left;length=b-a
  hits=[h for h in hs[:n]if(h.i,h.j,h.d)==(i,j,u-s)and h.s<=s and h.t>=s+18]
  settles=min(delay,length);after=length-settles
  first=next((k for k in range(length+1)if bijective(ct[i][a+k:b],ct[j][v+k:v+length])),length)
  conflict=not bijective(ct[i][a:b],ct[j][v:v+length]);lost=not hits
  kind='PASSAGE'if hits else'TRIM'if length>=24 and after<24 else'SOURCE_UNDER24'if length<24 else'CONFLICT'if conflict else'ABSENT_FILTER'
  out.append(dict(pair=[i,j],anchors=[s,u],length=length,settled_length=after,delay=delay,plaintext_18_ties=all(pt[i][s+k]==pt[j][u+k]for k in range(18)),passage=bool(hits),first_hold_clock=a+first,first_hold_offset=first,conflict=conflict,kind=kind,lost=lost))
 return dict(trial=q['trial'],id=q['id'],links=out)

def split_bin1(q):
 p=F.plan(q['w'],q['mode']);ids=p['ids'];direct=set(S.BASE);cts=collections.Counter()
 for i,j,f in S.TREE:
  for lag in range(1,5):
   t=f+lag
   if t>=min(L[i],L[j])or q['S'][i][t]!=q['S'][j][t]:continue
   if q['pt'][i][t]!=q['pt'][j][t]:typ='unequal_plaintext'
   elif(i,j,t)in direct:typ='direct'
   elif ids[OFF[i]+t]==ids[OFF[j]+t]:typ='imposed_closure'
   else:typ='natural'
   cts[typ]+=1
 return dict(cts)

def run():
 clock('stage1_start');B.native();save('STAGE1_ARITHMETIC.json',dict(before_packet_count=True,d=3,threshold=24,trimmed_source_lengths=[24,25,26],source_under24='separate from delay losses',first_hold='earliest suffix of entire literal-equality window admitting one partial bijection; may hold earlier accidentally',links=LINKS))
 allsets={};out={}
 for step,folder in[(766,B766),(752,SAVED752),(759,SAVED759),(763,P763)]:
  if not(folder/'rows.jsonl').exists():out[str(step)]=dict(status='EXTERNAL_MISSING_SAVED_INPUT',path=str(folder/'rows.jsonl'));continue
  rs=[augment(r)for r in rows(folder/'rows.jsonl')if not r['control']];allsets[step]=rs;out[str(step)]=cell_stats(rs)
 save('SAVED_COUNTS.json',out);r766=allsets[766];by={(r['trial'],r['id']):r for r in r766};pair={}
 for a,b in[('K0_W1','R_6_3_W2'),('TWIN41_W2','R_6_3_W2')]:
  ts=sorted({t for t,x in by if x==a}&{t for t,x in by if x==b});pair[a+':'+b]={f:paired([by[t,a][f]if f in EVENTS else by[t,a]['gates']['bin1']for t in ts],[by[t,b][f]if f in EVENTS else by[t,b]['gates']['bin1']for t in ts])for f in['CM','CM5','RUN5','FS5','NOBIN5F','CM5F','bin1']}
 save('SAVED_PAIRED.json',pair)
 # Prespecified serialized order, no key/packet score selection beyond requested strata.
 chosen={};strata={}
 for arm in['R_6_3_W2','K0_W2','K0_W1']:
  v=[r for r in r766 if r['id']==arm]
  for label,test in[('low',lambda r:r['largest']<=5 and r['n5']<4),('high',lambda r:r['largest']<=5 and r['n5']>=16),('RUN5',lambda r:r['RUN5']),('nonRUN5',lambda r:not r['RUN5'])]:
   sel=[r['trial']for r in v if test(r)][:256];strata[arm+'/'+label]=sel
   for t in sel:chosen[t,arm]=True
 # Same K0W2 source/trials as selected delayed-reader losses.
 for t in strata['R_6_3_W2/low']:chosen[t,'K0_W2']=True
 save('SAVED_SELECTION.json',dict(rule='first256 in serialized order per frozen stratum; all if fewer',strata=strata,paired_K0W2=strata['R_6_3_W2/low']))
 passage=collections.defaultdict(list);link=collections.defaultdict(list);bins=collections.defaultdict(collections.Counter);seen=set()
 with(G/'stage1_block_diagnostics.jsonl').open('w')as fp:
  for q in rows(B766/'packets.jsonl'):
   key=q['trial'],q['id']
   if key not in chosen:continue
   seen.add(key);r=by[key];d=merged(q);lr=run_links(q);fp.write(canon(dict(trial=key[0],id=key[1],passages=d,run_links=lr))+'\n')
   for name,ts in strata.items():
    arm,label=name.split('/')
    if q['id']==arm and q['trial']in ts:
     if label in['RUN5','nonRUN5']:passage[name].append(d)
     if label in['low','high']:link[name].append(lr)
   if q['id']=='K0_W2'and q['trial']in strata['R_6_3_W2/low']:link['K0_W2/paired_Rlow'].append(lr)
   if r['RUN5']:bins[q['id']].update(split_bin1(q))
  # Bin split must include ALL K0 run blocks, including those outside descriptive selections.
 for q in rows(B766/'packets.jsonl'):
  key=q['trial'],q['id']
  if key in chosen or q['control']or q['id']not in['K0_W1','K0_W2','K0_F1']:continue
  if by[key]['RUN5']:bins[q['id']].update(split_bin1(q))
 assert seen==set(chosen),(len(seen),len(chosen))
 lp={}
 for k,vals in link.items():
  flat=[h for v in vals for h in v['links']];loss=[h for h in flat if h['lost']];eligible=[h for h in loss if h['length']>=24];trim=sum(h['kind']=='TRIM'for h in loss);conf=sum(h['conflict']for h in loss);label='RUN_TRIM'if loss and trim>len(loss)/2 else'RUN_CONFLICT'if loss and conf>len(loss)/2 else'RUN_MIXED'
  lp[k]=dict(n=len(vals),links=len(flat),losses=len(loss),eligible_losses=len(eligible),delay_trim=trim,conflict_losses=conf,kind_counts=dict(collections.Counter(h['kind']for h in flat)),label=label,first_hold_offset=describe([h['first_hold_offset']for h in flat]),literal_18_ties=all(h['plaintext_18_ties']for h in flat))
 save('RUN_LOSS.json',dict(status='DESCRIPTIVE',cells=lp,overlap='trim and conflict can overlap; label gives TRIM precedence'))
 save('PASSAGE_SHORTFALL.json',dict(status='DESCRIPTIVE',eye=dict(passages=18,merged_windows=12,extra_windows=6),cells={k:dict(n=len(v),metrics={f:describe([r[f]for r in v if r[f]is not None])for f in['passages','merged_windows','extra_windows','largest','closures','uncapped_closures']},closure_status=dict(collections.Counter(r['closure_status']for r in v)))for k,v in passage.items()}));save('BIN1_ORIGINS.json',dict(status='DESCRIPTIVE',counts={k:dict(v)for k,v in bins.items()}));clock('stage1_complete',saved_rows={str(k):len(v)for k,v in allsets.items()},packet_diagnostics=len(seen))
