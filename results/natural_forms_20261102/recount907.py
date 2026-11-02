"""Independent Python literal-map/return recount and reconstruction from public records."""
from study907 import *

def independent_map(pt):
 offsets=[sum(map(len,pt[:i]))for i in range(9)];N=sum(map(len,pt));parent=list(range(N));sizes=[1]*N
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):
  x,y=root(x),root(y)
  if x!=y:parent[y]=x;sizes[x]+=sizes[y]
 M=0
 for i,a in enumerate(pt):
  index=collections.defaultdict(list)
  for s in range(len(a)-23):index[tuple(a[s:s+24])].append(s)
  for j in range(i+1,9):
   b=pt[j]
   for t in range(len(b)-23):
    for s in index.get(tuple(b[t:t+24]),[]):
     if s==t or (s and t and a[s-1]==b[t-1]):continue
     end=24
     while s+end<len(a)and t+end<len(b)and a[s+end]==b[t+end]:end+=1
     M+=1
     for k in range(end):join(offsets[i]+s+k,offsets[j]+t+k)
 groups=collections.defaultdict(list)
 for b,row in enumerate(pt):
  for t in range(len(row)):groups[root(offsets[b]+t)].append(b)
 g=[v for v in groups.values()if len(v)>1];used=set(b for v in g for b in v);conf=all(set(v)<= {0,1,2}or set(v)<= {4,6,7,8}for v in g)
 R=sum(map(len,g));J=len(g);largest=max(map(len,g),default=0);unused=9-len(used)
 deep=[0]*5
 for i,a in enumerate(pt):
  for b in pt[i+1:]:
   f=lcp(a,b)
   if f==0 or f==min(len(a),len(b)):continue
   depth=0
   for t,(x,y)in enumerate(zip(a,b)):
    depth=depth+1 if x==y else 0;lag=t-f
    if 1<=lag<=64 and depth>=4:deep[next(j for j,(lo,hi)in enumerate(BINS)if lo<=lag<=hi)]+=1
 return dict(text_M=M,text_R=R,text_J=J,text_largest=largest,unused=unused,confined=conf,MAPW=M>=12 and largest<=5 and unused>=2 and conf and 327<=R<=399 and 100<=J<=122,deep4plus=deep,FF_MR=M>=12 and 327<=R<=399)

def independent_late(ct):
 lag=[0]*64;gap=[0]*11;double=0
 for i,a in enumerate(ct):
  for b in ct[i+1:]:
   f=lcp(a,b);n=min(len(a),len(b))
   if f==0 or f==n:continue
   for k in range(1,65):
    if f+k<n:lag[k-1]+=a[f+k]==b[f+k]
  double+=sum(a[t]==a[t-1]for t in range(1,len(a)))
  for j,g in enumerate(range(2,13)):gap[j]+=sum(a[t]==a[t-g]for t in range(g,len(a)))
 bins=[sum(lag[a-1:b])for a,b in BINS];S2=sum(lag[:32]);tests=[(S2>=45,'S2<45'),(S2<=95,'S2>95'),(bins[0]<=6,'bin0>6'),(bins[1]>=8,'bin1<8'),(bins[2]<=24,'bin2>24'),(bins[3]>=28,'bin3<28'),(bins[4]<=24,'bin4>24')];why=next((s for ok,s in tests if not ok),'PASS');yes=why=='PASS'
 return dict(lag=lag,bins=bins,S2=S2,gap_counts=gap,doubles=double,LATE5=yes,first_fail=why,JOINT51=yes and 2<=gap[0]<=8 and 3<=gap[1]<=15 and 18<=gap[2]<=34)

def recount():
 clock('RECOUNT_BEFORE');t=time.monotonic();docs=documents();cells={};rebuilt={};errors=[];total=0;allpasses=0;num_sources=0
 paths=[G/'control']+[q for q in sorted(G.glob('pilot_*'))+sorted(G.glob('confirmation_*'))if q.name.count('_')==2 and (q/'packets.jsonl').is_file()]
 for folder in paths:
  if not folder.is_dir():continue
  rows=[];nrows=[];count=0;indices=set();passrows=0;allgraded=0;cmchecks=0;enc=0;by_machine=collections.defaultdict(set);nullcontracts=0
  if (folder/'sources.jsonl').exists():
   for line in (folder/'sources.jsonl').open():
    saved=json.loads(line);s=saved['natural'];d=docs[s['language']][s['book']];q=saved['null_pt'];receipt=saved['null_receipt'];alph=ALPH[s['language']];text=[''.join(alph[x]for x in b)for b in q]
    if canonical(make_set(d,s['start'],s['genre']))!=canonical(s):errors.append((folder.name,saved['set_id'],'SOURCE_RECONSTRUCTION'))
    e=null_errors(s,text,receipt)
    if e:errors.append((folder.name,saved['set_id'],e))
    for i,(p,c)in enumerate(zip(receipt['fixed'],receipt['coordinates'])):
     suffix=text[i][p:]
     if c is None:
      if suffix:errors.append((folder.name,saved['set_id'],'MISSING_SUFFIX_COORDINATE'))
     elif (c and d['text'][c-1]!=' ')or d['text'][c:c+len(suffix)]!=suffix:errors.append((folder.name,saved['set_id'],'WORD_WINDOW_COORDINATE'))
    nullcontracts+=1
  for line in(folder/'packets.jsonl').open():
   p=json.loads(line);r=p['row'];(nrows if r['is_null']else rows).append(r)
   selected=r['set_id']<16 or (folder.name.startswith('confirmation_')and (r['MAPW']or r['LATE5']))
   if not selected:continue
   count+=1;indices.add(r['set_id']);by_machine[r['machine']].add(r['set_id']);passrows+=bool(r['joint']and folder.name.startswith('confirmation_'));allgraded+=bool((r['MAPW']or r['LATE5'])and folder.name.startswith('confirmation_'))
   got={**independent_map(p['pt']),**independent_late(p['ct'])};got['joint']=got['MAPW']and got['LATE5']
   for k,v in got.items():
    if r[k]!=v:errors.append((folder.name,r['packet_id'],k,r[k],v))
   # CMm5 is report-only: re-call the byte-identical frozen predicate, no new approximation.
   if bool(cm(p['ct'],r))!=r['CMm5']:errors.append((r['packet_id'],'CMm5'))
   cmchecks+=1
   ct,_=encode(p['pt'],p['key']);enc+=9
   if ct!=p['ct']:errors.append((r['packet_id'],'ENCRYPTION'))
   if 'natural'in p:
    s=p['natural'];expect=make_set(docs[s['language']][s['book']],s['start'],s['genre']);num_sources+=1
    if canonical(expect)!=canonical(s):errors.append((r['packet_id'],'PUBLIC_RECORD_RECONSTRUCTION'))
    e=integrity(p)
    if e:errors.append((r['packet_id'],e))
  assert all(len(v)>=16 for v in by_machine.values())
  cells[folder.name]=dict(sets_recounted=len(indices),sets_by_machine={k:len(v)for k,v in by_machine.items()},packets_recounted=count,all_confirmation_joint_rows_recounted=passrows,all_confirmation_MAPW_or_LATE5_pass_rows_recounted=allgraded,all_source_null_contracts_recounted=nullcontracts,independent_inverse_bodies=enc,CMm5_frozen_replays=cmchecks)
  total+=count;allpasses+=passrows
  if folder.name=='control':continue
  stage,genre,lang=folder.name.split('_');summaries={}
  for machine in sorted({r['machine']for r in rows}):
   rr=[r for r in rows if r['machine']==machine];nn=[r for r in nrows if r['machine']==machine];deff=None if stage=='pilot'else json.loads((P/'POWER.json').read_text())['cells'][genre+'|'+lang]['design_effect'];s=summary(rr,nn,machine,deff,folder.name+'|'+machine);summaries[machine]=s
  old=json.loads((P/(folder.name.upper()+'.json')).read_text())['summaries']
  if old!=summaries:errors.append((folder.name,'SUMMARY_REBUILD'))
  rebuilt[folder.name]=summaries
  clock('RECOUNT_CELL_CHECKPOINT',cell=folder.name,packets=count)
 pil={};conf={}
 for name,ss in rebuilt.items():
  stage,genre,lang=name.split('_')
  if stage=='pilot':
   for machine,s in ss.items():pil[f'{genre}|{lang}|{machine}']=s
  else:conf[f'{genre}|{lang}']=ss['I_ARC']
 oldpil=json.loads((P/'PILOT.json').read_text())['cells']
 if pil!=oldpil:errors.append('PILOT_REBUILD')
 for key,s in conf.items():
  old=json.loads((P/'CONFIRMATION.json').read_text())['cells'][key]
  if any(old[k]!=v for k,v in s.items()):errors.append((key,'CONFIRMATION_REBUILD'))
 controls=json.loads((P/'CONTROLS.json').read_text());pw=json.loads((P/'POWER.json').read_text())['cells'];label=final_label(errors=controls['errors']+errors,pilot=pil,power=pw,confirmation=conf)
 result=dict(passed=not errors,errors=errors,cells=cells,packets_recounted=total,all_confirmation_joint_rows_recounted=allpasses,public_source_reconstructions=num_sources,tables_rebuilt_from_saved_rows=True,final_label=label,seconds=charge('recount',t));save('RECOUNT.json',result);clock('RECOUNT_CHECKPOINT',label=label,errors=len(errors));return result
if __name__=='__main__':recount()
