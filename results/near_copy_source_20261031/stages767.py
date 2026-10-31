print('767_STAGES',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
from audit767 import source_check,independent_plain
from decision767 import tables,finalizer,renderer,seal,state
def stage1():
 clock('stage1_before');t0=time.monotonic();base=ROOT/'results/branch_key_card_20261031/generated/main';rows=[];seen=collections.Counter();extra=[]
 for q in stream(base/'packets.jsonl'):
  arm=q['id']
  if arm not in('K0','R_6_3')or q['control']or seen[arm]>=256:continue
  seen[arm]+=1;_,hs,n=R.detect(q['S']);hh=hslist(hs,n);cu=closures(hh);cm=closures(merged(hh));by=collections.defaultdict(list)
  for h in hh:by[h['i'],h['j'],h['other_start']-h['start']].append(h)
  ex=[]
  for(i,j,d),v in sorted(by.items()):
   v=sorted(v,key=lambda h:(h['start'],h['length']));a=None;b=None;previous=None
   for h in v:
    start,end=h['start'],h['start']+h['length']
    if b is None or start>b:a=start;b=end;previous=h;continue
    lo=min(a,start);hi=max(b,end);diff=[t for t in range(lo,hi)if q['pt'][i][t]!=q['pt'][j][t+d]]
    between=[t for t in range(previous['start'],start+1)if q['pt'][i][t]!=q['pt'][j][t+d]]
    z=dict(trial=q['trial'],machine=arm,pair=[i,j],offset=d,previous_start=previous['start'],restart=start,merged=[lo,hi],has_difference=bool(diff),difference_count=len(diff),has_difference_between_starts=bool(between),plaintext_equal_throughout=not diff)
    ex.append(z);extra.append(z);a=lo;b=hi;previous=h
  rows.append(dict(trial=q['trial'],machine=arm,language=q['language'],closures_u=cu['total'],closures_m=cm['total'],extra_windows=len(ex),difference_restarts=sum(x['has_difference']for x in ex),between_start_differences=sum(x['has_difference_between_starts']for x in ex),concentration=concentration(cu),body_sets=cu['body_sets']))
  if sum(seen.values())%64==0:clock('stage1_progress',blocks=sum(seen.values()))
  if seen=={'K0':256,'R_6_3':256}:break
 assert seen=={'K0':256,'R_6_3':256}
 out={}
 for arm in('K0','R_6_3'):
  vv=[r for r in rows if r['machine']==arm];ee=[e for e in extra if e['machine']==arm];n=len(ee);k=sum(e['has_difference']for e in ee);f=k/n if n else None
  out[arm]=dict(n=256,extra_restarts=n,with_plaintext_difference=k,fraction=f,label='BY_DIFFERENCE'if f is not None and f>.5 else'BY_DRIFT'if f is not None and f<.25 else'MIXED',between_starts=sum(e['has_difference_between_starts']for e in ee),closures_u=D.describe([r['closures_u']for r in vv]),closures_m=D.describe([r['closures_m']for r in vv]),extra_per_block=D.describe([r['extra_windows']for r in vv]),concentration_share=D.describe([r['concentration']['share']for r in vv]),public_block_share=D.describe([r['concentration']['public_block_share']for r in vv]),all_in_one_four_body_set=sum(r['concentration']['share']==1 for r in vv),closures69_all_in_one_set=sum(r['closures_u']>=69 and r['concentration']['share']==1 for r in vv))
 save('saved_descriptive_rows.jsonl',rows,G);save('saved_restarts.json',extra,G)
 save('SAVED_ROWS.json',dict(status='DONE',role='DESCRIPTIVE',definition='An extra same-offset window overlaps the preceding union. Difference means any aligned plaintext mismatch in that merged union; the stricter between-starts count is also reported. No target/gate or source selection uses this reading.',arms=out,rows=rows,extra_rows_hash=digest(extra)))
 save('STAGE1_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,clock=clock('stage1_checkpoint')))
def fresh_source(node,dial,t,index):
 s=node.call(dict(mode='source',law=dial,trial=t))
 if s.get('status','ok')!='ok':return s
 s.update(index=index,w=2);return s
def source_audit():
 clock('stage2_before');t0=time.monotonic();native();settings=load(P/'SETTINGS.json')['settings'];out={};folder=G/'source_audit';folder.mkdir(exist_ok=True)
 from frontier767 import control as frontier_control
 frontier_control()
 from controls767 import law_controls,pipeline_control
 with Node()as control_node:law_controls(control_node);pipeline_control(control_node)
 # Books are the same public normalized texts as757. A separate donor-slice
 # check reads only these hash-pinned public objects, never Eye data.
 books={b['book']:b for b in S.books()}
 bookchecks=[]
 for b in load(P/'BOOK_PINS.json')['books']:
  actual=books[b['book']];h=hashlib.sha256(json.dumps(actual['text'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest();assert h==b['normalized_hash'];assert actual['alphabet']==b['alphabet'];bookchecks.append(dict(book=b['book'],normalized_hash=h))
 save('BOOK_DONOR_AUDIT.json',dict(status='PASS',books=bookchecks,meaning='Separate Python donor-slice consumer authenticated against the exact normalized JS source books before source cohort.'))
 control=state()
 for name,role in[(x,'VERDICT')for x in['R','J','M','largest','capped_closures','closure_status','five_floors','S2','CM','C5','C55','CM5','NOBIN5','frontier_gate','frontier_rank','stage_separation','own_null_matching']]+[(x,'DESCRIPTIVE')for x in['E8','raw_bins','event_bins','rank_bins','uncapped_closures','merged_closures','rigid_runs','within_block_share','histogram_distance','language_tables']]:
  control['items'][name]=dict(role=role,status='DONE',receipt='FRONTIER_CONSUMER_CONTROL.json'if name in['frontier_gate','frontier_rank']else'PIPELINE_CONTROL.json'if name in['raw_bins','event_bins','rank_bins','E8','R','J','M','largest','S2']else'FINALIZER_REHEARSAL.json')
 for x in control['items'].values():assert(P/x['receipt']).exists(),x
 seal(control);save('CONTROL_CHECKLIST.json',dict(status='DONE',items=control['items'],before_first_cohort=True,descriptive_rule='Late or failed descriptive work is LATE_DESCRIPTIVE, never a verdict.'))
 files=[P/n for n in['common767.py','audit767.py','controls767.py','decision767.py','stages767.py','campaign767.py','study767.py','worker767.cjs','count767.cpp','watch767.cpp','SETTINGS.json','PROTOCOL.json']]
 save('PRE_COHORT_SEAL.json',dict(utc=clock('first_source_cohort_seal')['utc'],files=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in files],ledger_hash=sha(P/'CONTROL_LEDGER.json'),repairs=control['repairs']))
 with Node()as node,(folder/'sources.jsonl').open('w')as f:
  for di,d in enumerate(settings):
   rr=[];infeasible=[]
   for index in range(64):
    # 757 rotation is 3EN/6FI; this balanced interleaving preserves that mapping.
    t=trial(767210000,index)
    s=fresh_source(node,d['id'],t,index)
    if 'status'in s:infeasible.append(s);continue
    source_check(s,books);z=plainstats(s['pt']);ind=independent_plain(s['pt']);assert all(z[k]==ind[k]for k in ind)
    # Prediction packet is sealed before this source can be encrypted.
    bins={kind:[0]*5 for kind in('same_ties','cross_ties','same_unequal','cross_unequal')}
    for i,j,fork in S.TREE:
     for g in range(1,65):
      at=fork+g
      if at>=min(L[i],L[j]):continue
      k=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;kind=('same'if BLOCK[i]==BLOCK[j]else'cross')+('_ties'if s['pt'][i][at]==s['pt'][j][at]else'_unequal');bins[kind][k]+=1
    rates=load(ROOT/'results/branch_key_card_20261031/RAW_BIN1_TRANSFER.json')['arms'];cipherbins={m:[sum(bins[k][j]*rates[m]['same_branch'if k.startswith('same')else'cross_branch']['tie_return_rate'if k.endswith('_ties')else'unequal_return_rate']for k in bins)for j in range(5)]for m in('K0','R_6_3')}
    pred=dict(trial=t,law=d['id'],R=z['R'],J=z['J'],M=z['M'],histogram=z['histogram'],largest=z['largest'],ideal_passages=z['passages'],ideal_closures=z['closures'],five_text_tie_bins=R.returns(s['pt'])['bins'],five_bins_by_block=bins,predicted_cipher_bins=cipherbins,predicted_S2={m:sum(v[:4])for m,v in cipherbins.items()},transfer_assumption='763 raw bin1 same/cross conditional rates extrapolated unchanged to all five bins; approximation only, misses never kill.',frozen_before_cipher=True)
    s['prediction']=pred;f.write(canon(s)+'\n');rr.append(dict(source_hash=digest(s),**pred))
   med={k:D.describe([r[k]for r in rr])for k in('R','J','M','largest','ideal_passages')};legal=len(rr)==64 and not infeasible and max((r['largest']for r in rr),default=999)<=5 and .85*363<=med['R']['median']<=1.15*363 and .85*111<=med['J']['median']<=1.15*111
   out[d['id']]=dict(legal=legal,status='LEGAL'if legal else'CAPACITY_INFEASIBLE'if infeasible else'OUT_OF_SOURCE_BAND',n=len(rr),infeasible=len(infeasible),first_infeasible=infeasible[:1],scalar=med,share_largest_le5=D.event([r['largest']<=5 for r in rr])if rr else None,prediction_hash=digest(rr),rows=rr)
   clock('stage2_source_'+d['id'],legal=legal,n=len(rr))
 save('table_full.json',out,folder)
 compact={}
 for law,z in out.items():
  z=copy.deepcopy(z);z.pop('rows',None)
  if z['first_infeasible']:
   f=z['first_infeasible'][0];z['first_infeasible']=[dict(status=f['status'],profile_count=f.get('profile_count'),maximum_attainable=max((max(p['attainable'],default=0)for p in f.get('capacities',[])),default=0),capacity_receipt_hash=digest(f),scope=f.get('scope'))]
  compact[law]=z
 save('SOURCE_AUDIT.json',dict(status='PASS',settings=compact,legal_settings=[a for a,z in out.items()if z['legal']],full_table_path=str((folder/'table_full.json').relative_to(ROOT)),full_table_hash=digest(out),final_text_checked=True,internal_copies_counted=True,no_cipher_draws=True))
 save('SOURCE_PREDICTION_SEAL.json',dict(sha256=sha(folder/'sources.jsonl'),bytes=(folder/'sources.jsonl').stat().st_size,utc=clock('stage2_before_first_cipher')['utc']))
 return out
def closure_screen():
 audit=load(P/'SOURCE_AUDIT.json');legal=audit['legal_settings'];folder=G/'closure_screen';folder.mkdir(exist_ok=True);allrows=[];qs=[]
 with Node()as node,(folder/'sources.jsonl').open('w')as sf,(folder/'packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('w')as rf:
  for law in legal:
   for index in range(32):
    t=trial(767220000,index);s=fresh_source(node,law,t,index);assert'status'not in s;source_check(s);assert independent_plain(s['pt'])['largest']<=5;sf.write(canon(s)+'\n');ks=node.call(dict(mode='keys',A=s['A'],trial=t))
    for machine in('K0','R_6_3'):
     q=W.packet(s,ks[machine],law+'__'+machine,'closure_screen');r=measured(q);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');allrows.append(r)
   clock('stage2_closure_'+law,blocks=64)
 out={}
 for law in legal:
  for machine in('K0','R_6_3'):
   cell=law+'__'+machine;v=[r for r in allrows if r['id']==cell];k=sum(r['closures']>=69 and r['largest']<=5 for r in v)
   out[cell]=dict(n=len(v),reached=k,rate=k/len(v),exact95=D.interval(k,len(v)),largest=D.describe([r['largest']for r in v]),closures_u=D.describe([r['closures_u']for r in v]),closures_m=D.describe([r['closures_m']for r in v]),passages=D.describe([r['passages']for r in v]))
 survivors=sorted({cell.split('__')[0]for cell,z in out.items()if z['rate']>=.05});label=None if survivors else'CLOSURE_UNREACHED'
 save('CLOSURE_SCREEN.json',dict(status='PASS',cells=out,surviving_settings=survivors,step_stop=label,never_pooled=True))
 s=state();s['step_stop']=label;seal(s)
 save('STAGE2_CHECKPOINT.json',dict(status='PASS',clock=clock('stage2_checkpoint'),source_settings=len(audit['settings']),survivors=survivors,label=label))
 return survivors
