print('779_PREFLIGHT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
def graph_windows(wins):
 u=R.UF()
 for i,j,d,s,e in wins:
  for t in range(s,e):u.union(OFF[i]+t,OFF[j]+t+d)
 ss=[len(g)for g in u.components()if len(g)>1]
 return dict(R=sum(ss),J=len(ss),M=len(wins),histogram=dict(collections.Counter(ss)),largest=max(ss,default=1),closures_m=V.V775.V.cycles(wins))
def forced_windows(ids,settle=0):
 # Same canonical pair cuts and maximal offset runs as775, no cipher involved.
 cut=[0]*9
 for i,j,f in S.TREE:cut[j]=max(cut[j],f)
 wins=[]
 for i in range(9):
  for j in range(i+1,9):
   for d in range(1-L[i],L[j]):
    begin=max(cut[i],cut[j]-d,0,-d);end=min(L[i],L[j]-d);start=None
    for t in range(begin,end+1):
     eq=t<end and ids[OFF[i]+t]==ids[OFF[j]+t+d]
     if eq and start is None:start=t
     if not eq and start is not None:
      if t-start-settle>=24:wins.append((i,j,d,start+settle,t))
      start=None
 return wins
def ids_groups(u):
 groups=u.components();ids=[0]*1027
 for k,g in enumerate(groups):
  for x in g:ids[x]=k
 return ids,groups
def within(ids):
 return{str(gap):[[i,t,t+gap]for i,n in enumerate(L)for t in range(n-gap)if ids[OFF[i]+t]==ids[OFF[i]+t+gap]]for gap in [1,2]}
def runs(ids):
 out=[]
 for i,n in enumerate(L):
  begin=0
  for t in range(1,n+1):
   if t==n or ids[OFF[i]+t]!=ids[OFF[i]+begin]:
    if t-begin>=2:out.append([i,begin,t])
    begin=t
 return out
def closure_raw(back,scope,w,mode='unfenced'):
 with text_context(back,scope):
  if scope=='SB3L':wanted=sorted({(i,j,x)for i,j,t in L32 if t-S.FORK[i,j]>=4 for x in range(max(S.FORK[i,j]+1,t-3),t+1)})
  else:wanted=sorted({(i,j,x)for i,j,t in S.BASE for x in range(max(S.FORK[i,j]+1,t-w),min(L[i],L[j],t+w+1))})
  return ids_groups(S.closure(wanted)),wanted
def arithmetic():
 clock('stage1_before');native();u=R.UF()
 for a,b in BASE_MAP:u.union(a,b)
 ids,gs=ids_groups(u);ss=[len(g)for g in gs if len(g)>1]
 owner=dict(map=dict(R=sum(ss),J=len(ss),histogram=dict(collections.Counter(ss))),sites={},comparisons={},far_sites=FAR,far_site_count=len(FAR),near_site_count=len(L32))
 for scope in ['ALL','L32']:
  with text_context(False,scope):ii,gg=ids_groups(S.closure(S.BASE))
  owner['sites'][scope]=dict(bins=F.bins_from_ids(ii),largest_source=max(map(len,gg)),within_body=within(ii),runs=runs(ii))
 for back,w in [(False,1),(False,2),(True,1),(True,2)]:
  z={}
  for scope in ['ALL','L32']:
   (ii,gg),wanted=closure_raw(back,scope,w);z[scope]=dict(largest_source=max(map(len,gg)),tie_bins=F.bins_from_ids(ii),within_body_counts={k:len(v)for k,v in within(ii).items()},site_edges=len(wanted))
  owner['comparisons'][('BACK3X'if back else'unedited')+'/w'+str(w)]=z
 (ii,gg),wanted=closure_raw(True,'SB3L',0);owner['SB3L_raw']=dict(largest_source=max(map(len,gg)),tie_bins=F.bins_from_ids(ii),site_edges=len(wanted))
 save('OWNER_COUNTS_RECHECK.json',owner)
 out={};built={}
 for arm in SPECS:
  p=plan779(arm);spids,spgroups=separate_ids(arm);assert all(len({p['ids'][x]for x in g})==1 for g in spgroups)and len(spgroups)==len(p['groups'])
  out[arm]={}
  for settle in [0,3]:
   wins=forced_windows(p['ids'],settle);z=dict(**graph_windows(wins),forced_windows=wins,largest_source_class=max(map(len,p['groups'])),source_histogram=p['class_histogram'],tie_bins=F.bins_from_ids(p['ids']),within_body_equalities=within(p['ids']),same_letter_runs=runs(p['ids']),edges_removed=p['loss'],fenced=p.get('fenced',[]),wanted=p['wanted'],realized=p['realized'])
   out[arm][str(settle)]=z
  # Relevant guaranteed detector skeleton: delayed originals settle3; K0 settle0.
  settle=3 if SPECS[arm][0]=='R_6_3'else 0;built[arm]=dict(status='NOT_BUILT'if out[arm][str(settle)]['largest']>7 else'BUILT',settle=settle,largest=out[arm][str(settle)]['largest'])
 # Owner implied list: twelve windows starts at E4@64 for E4/W4+3.
 implied=[(0,2,12,52,92),(1,2,12,52,92),(0,4,-14,67,96),(1,4,-14,67,96)]
 # The exact implied list is separately reconstructed by interval connected components.
 raw=collections.defaultdict(list)
 for p in PASSAGES:raw[p['i'],p['j'],p['offset']].append((p['start'],p['end']))
 own=[]
 for (i,j,d),spans in sorted(raw.items()):
  todo=set(range(len(spans)))
  while todo:
   a=todo.pop();group={a};changed=True
   while changed:
    changed=False
    for k in list(todo):
     if any(max(spans[k][0],spans[x][0])<=min(spans[k][1],spans[x][1])for x in group):group.add(k);todo.remove(k);changed=True
   own.append((i,j,d,min(spans[x][0]for x in group),max(spans[x][1]for x in group)))
 assert sorted(own)==sorted(WINDOWS)and len(WINDOWS)==12
 save('ARITHMETIC.json',dict(before_new_cipher=True,cells=out,built=built,plan775_windows=WINDOWS,independent_implied_windows=sorted(own),same=True,implied_earlier_start_qualification='The caller explicitly named E4/W4+3 at64;775 window list retained without substitution. Raw closure counts precede pinned CONFLICT/RUN24 removals; admitted-plan counts are separate.'))
 s=state();s['source_failed']=built['R63_SB3L']['status']=='NOT_BUILT';s['removed_edges']={a:len(plan779(a)['loss'])for a in SPECS};seal(s)
 print(canon(dict(raw_owner=owner['comparisons'],SB3L=owner['SB3L_raw'],built=built)),flush=True)
 menu={}
 for m in ['R_6_3','K0','K0_LOW']:
  menu[m]={}
  for mask in ['MASK1','MASK2']:
   q=read(ROOT/'results/fork_signature_20261031'/(m+'_'+mask+'_ALL_S.json'));rr=q['rows'];rates=[r[2]/r[3]for r in rr];prefix=[sum(r[6][j]/r[3]for r in rr)/len(rr)for j in range(len(rr[0][6]))]
   menu[m][mask]=dict(menu_size=len(rr),uniform_mean_rate=sum(rates)/len(rr),mean_prefix_rates=prefix,conditional_segment_survival=[prefix[0],*[prefix[j]/prefix[j-1]if prefix[j-1]else None for j in range(1,len(prefix))]])
 ratios={mask:{m:dict(whole=menu['R_6_3'][mask]['uniform_mean_rate']/menu[m][mask]['uniform_mean_rate'],cumulative_prefix=[a/b if b else None for a,b in zip(menu['R_6_3'][mask]['mean_prefix_rates'],menu[m][mask]['mean_prefix_rates'])])for m in ['K0','K0_LOW']}for mask in ['MASK1','MASK2']}
 save('776_MENU_RECOUNT.json',dict(machines=menu,ratios=ratios,zero_weight=True,prefix_scope='cumulative exact masks at frozen segment boundaries, mean over allS; per-machine heldout denominator'))
 checkpoint('stage1_arithmetic',source_failed=s['source_failed'])
def detected_far():
 clock('stage1_saved_detector_before');native();out={};counts=collections.Counter();fullplans={};lowplans={}
 for arm in ['R63_BX','R63_W2','K0_W1','K0_F1']:
  p=plan779(arm);fullplans[arm]=p
  machine,bx,scope,w,mode=SPECS[arm]
  with text_context(bx,'L32'):lowplans[arm]=copy.deepcopy(F.plan(w,mode)if mode=='F4'else S.plan(w))
 for slot in [0,1]:
  for q in rows(LANE1/'results/fair_back_text_20261031/generated/main'/('part'+str(slot))/'packets.jsonl'):
   a=q['id']
   if a not in fullplans or counts[a,slot]>=128:continue
   _,hs,n=R.detect(q['S']);u=R.UF()
   for h in hs[:n]:
    for t in range(h.n):u.union(OFF[h.i]+h.s+t,OFF[h.j]+h.u+t)
   groups=[g for g in u.components()if len(g)>1];group=max(groups,key=lambda g:(len(g),-min(g)),default=[]);fi=fullplans[a]['ids'];li=lowplans[a]['ids']
   nodes=[x for x in group if any(fi[x]==fi[y]and li[x]!=li[y]for y in group)]
   pairs=sum(fi[x]==fi[y]and li[x]!=li[y]for j,x in enumerate(group)for y in group[j+1:])
   v=out.setdefault(a,[]);v.append(dict(trial=q['trial'],language=q['language'],largest=len(group),far_only_nodes=len(nodes),far_only_pairs=pairs,contains_far_only=bool(nodes)));counts[a,slot]+=1
   if all(counts[a,slot]==128 for a in fullplans):break
 assert all(len(out[a])==256 for a in fullplans)
 save('SAVED_FAR_CLASS_CENSUS.json',dict(status='DONE',groups={a:dict(n=256,containing_far_only=sum(x['contains_far_only']for x in vv),largest=describe([x['largest']for x in vv]),far_only_nodes=describe([x['far_only_nodes']for x in vv]),far_only_node_total=sum(x['far_only_nodes']for x in vv),far_only_pairs_total=sum(x['far_only_pairs']for x in vv))for a,vv in out.items()},blocks=out,definition='Within the deterministically first largest detected component, nodes/pairs in one full-site source component but distinct L32 source components. This is forced-source attribution; actual accidental letter equalities are not removed.',zero_weight=True))
 checkpoint('stage1',saved_blocks=1024)
def audit():
 clock('stage2_before');native();out={};cache={}
 with(G/'source_audit.jsonl').open('w')as f:
  for arm in [*PRIMARY[:3],*REPORT]:
   tag=text_tag(arm)
   if tag in out:continue
   p=plan779(arm);details=[]
   for i in range(64):
    s=source779(779020000+i,i,arm);check_source(s,arm,global_check=False);bad=global24_separate(s['pt']);assert bool(bad)==bool(global_no24(s['pt']));f.write(canon(dict(arm=arm,source=s))+'\n')
    details.append(dict(index=i,source_hash=s['source_hash'],language=s['language'],global_bad=bad,E1W1_unequal32=s['pt'][0][32]!=s['pt'][1][32],E4E5_unequal20=s['pt'][6][20]!=s['pt'][8][20]))
   free={}
   for name,i,j,lo,hi in [('E1W1',0,1,24,49),('E4E5',6,8,20,42)]:free[name]=[t for t in range(lo,hi)if p['ids'][OFF[i]+t]!=p['ids'][OFF[j]+t]]
   if arm=='R63_SB3L':assert free=={'E1W1':[24,32],'E4E5':[20]},free
   out[tag]=dict(arm=arm,n=64,independent_source_checks=True,no24_failures=sum(bool(x['global_bad'])for x in details),free_clocks=free,unequal32_share=event([x['E1W1_unequal32']for x in details]),unequal20_share=event([x['E4E5_unequal20']for x in details]),forced_source_histogram=p['class_histogram'],target_histogram={'2':41,'3':17,'4':35,'5':18},tie_bins=F.bins_from_ids(p['ids']),details=details)
   clock('stage2_text',arm=arm,no24_failures=out[tag]['no24_failures'])
 save('SOURCE_AUDIT.json',dict(texts=out,clock32_not_forced=True));checkpoint('stage2',texts=len(out))
def stage12():
 arithmetic();detected_far();audit()
