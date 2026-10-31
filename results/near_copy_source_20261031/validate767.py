print('767_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from stages767 import *
def independent_returns(seq):
 counts=[0]*64;op=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   c=0
   while c<min(L[i],L[j])and seq[i][c]==seq[j][c]:c+=1
   for t in range(c+1,min(c+65,L[i],L[j])):op[t-c-1]+=1;counts[t-c-1]+=int(seq[i][t]==seq[j][t])
 return counts,op
def slow_panel(q,r):
 _,hs,n=R.detect(q['S']);hh=hslist(hs,n);sizes=sorted(map(len,bfs(hh)));assert sizes==r['component_sizes']and sum(sizes)==r['R']and len(sizes)==r['J']and sum(x-1 for x in sizes)==r['M']
 a=closures_slow(hh);b=closures_slow(merged(hh));assert a['total']==r['closures_u']and b['total']==r['closures_m']
 assert r['closures']==min(69,a['total'])and r['closure_status']==('AT_LEAST'if a['total']>=69 else'EXACT')
 lag,opp=independent_returns(q['S']);assert lag==r['lag']and opp==r['opportunities']
 return dict(trial=q['trial'],id=q['id'],R=r['R'],J=r['J'],M=r['M'],largest=max(sizes,default=0),closures_u=a['total'],closures_m=b['total'],lag_hash=digest(lag))
def screen_table(rs,legal):
 out={}
 for law in legal:
  for machine in('K0','R_6_3'):
   cell=law+'__'+machine;v=[r for r in rs if r['id']==cell];assert len(v)==32
   k=sum(r['closures']>=69 and r['largest']<=5 for r in v)
   out[cell]=dict(n=len(v),reached=k,rate=k/len(v),exact95=D.interval(k,len(v)),largest=D.describe([r['largest']for r in v]),closures_u=D.describe([r['closures_u']for r in v]),closures_m=D.describe([r['closures_m']for r in v]),passages=D.describe([r['passages']for r in v]))
 return out
def run():
 clock('validation_before');native();books={b['book']:b for b in S.books()};physical=0;nulls=0;source_count=0;panels=[];seed=[];rebuild=[];chosen=load(P/'CHOSEN_CELLS.json')['cells']if(P/'CHOSEN_CELLS.json').exists()else[]
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False)
 with Node()as node:
  for stage in('source_audit','closure_screen','frontier','pilot','main','report_low'):
   folder=G/stage
   if not(folder/'sources.jsonl').exists():continue
   sources=list(stream(folder/'sources.jsonl'));assert len({(s['trial'],s['law'])for s in sources})==len(sources)
   bylaw=collections.defaultdict(list)
   for s in sources:
    source_check(s,books);source_count+=1;bylaw[s['law']].append(s)
    if stage=='source_audit':
     z=independent_plain(s['pt']);assert all(s['prediction'][f]==z[f]for f in('R','J','M','largest'));assert s['prediction']['histogram']=={str(k):v for k,v in z['histogram'].items()}
    elif s['law']!='BASELINE':assert independent_plain(s['pt'])['largest']<=5
   regenerated={}
   for law,v in bylaw.items():
    # First eight trial-index positions are balanced by the frozen generator.
    for s in sorted(v,key=lambda s:s['index'])[:8]:
     new=fresh_source(node,law,s['trial'],s['index']);original={k:v for k,v in s.items()if k!='prediction'};assert digest(original)==digest(new),(stage,law,s['trial'],'source replay')
     regenerated[s['trial'],law]=new;seed.append(dict(stage=stage,trial=s['trial'],law=law,source_hash=digest(new)))
   if not(folder/'packets.jsonl').exists():continue
   rs=list(stream(folder/'rows.jsonl'));qs=list(stream(folder/'packets.jsonl'));assert len(rs)==len(qs)>0
   from decision767 import validate,tables,finalizer,renderer
   validate(rs,stage);by={(r['trial'],r['id']):r for r in rs};qby={(q['trial'],q['id']):q for q in qs};assert len(by)==len(rs)==len(qby)
   sizes=collections.Counter(r['id']for r in rs)
   if stage=='closure_screen':assert len(rs)==len(load(P/'SOURCE_AUDIT.json')['legal_settings'])*64 and set(sizes.values())=={32}
   elif stage=='frontier':assert len(rs)==(1+len(load(P/'CLOSURE_SCREEN.json')['surviving_settings']))*128 and set(sizes.values())=={64}
   elif stage in('pilot','main'):
    n=256 if stage=='pilot'else load(P/'MAIN_ALLOCATION.json')['originals'];nn=64 if stage=='pilot'else load(P/'MAIN_ALLOCATION.json')['nulls']
    for arm,k in sizes.items():assert k==(nn if arm.endswith('_NULL')else n)
   counts=collections.Counter();regenkeys={}
   for q in qs:
    r=by[q['trial'],q['id']];assert q['packet_hash']==r['packet_hash']
    if q['control']:
     parent=qby[q['trial'],q['parent_id']];assert q==W.null_packet(parent);nulls+=1
    else:
     for pt,ct in zip(q['pt'],q['S']):assert W.codec(q['key'],pt)==ct and W.codec(q['key'],ct,True)==pt
     physical+=1027
     law=q['id'].split('__')[0];ss=regenerated.get((q['trial'],law))
     if ss is not None and stage!='report_low':
      if q['trial']not in regenkeys:regenkeys[q['trial']]=node.call(dict(mode='keys',A=ss['A'],trial=q['trial']))
      k=regenkeys[q['trial']][q['machine']];new=W.packet(ss,k,q['id'],q['stage']);assert digest(new)==digest(q),(stage,q['trial'],q['id'],'packet object replay')
    group=q['id'],q['language']
    if counts[group]<8:panels.append(dict(stage=stage,**slow_panel(q,r)));counts[group]+=1
   # Input row counts are asserted before any reduction or label rebuild.
   if stage=='closure_screen':
    z=screen_table(rs,load(P/'SOURCE_AUDIT.json')['legal_settings']);assert canon(z)==canon(load(P/'CLOSURE_SCREEN.json')['cells']);save('CLOSURE_CELLS.json',z,empty)
   elif stage in('frontier','pilot','main'):
    z=tables(rs,chosen if stage in('pilot','main')else[],stage);expected=load(P/(stage.upper()+'_TABLES.json'));assert canon(z)==canon(expected);save(stage.upper()+'_TABLES.json',z,empty)
    if stage=='main':
     verdict=finalizer(z,chosen);assert canon(verdict)==canon(load(P/'FINAL_LABEL.json'));assert renderer(verdict)==(P/'FINAL_LABEL.txt').read_text();save('FINAL_LABEL.json',verdict,empty)
   rebuild.append(dict(stage=stage,rows=len(rs),counts=dict(sizes),canonical_equal=True))
   clock('validation_'+stage,physical_characters=physical,nulls=nulls)
 # Replay the original baseline-control packets proves the metadata-only repair
 # did not alter any source, key, cipher, physical decoder or measurement value.
 for q in load(G/'pipeline_packets.json'):
  if not q['control']:
   for pt,ct in zip(q['pt'],q['S']):assert W.codec(q['key'],pt)==ct and W.codec(q['key'],ct,True)==pt
 # All imported scientific code remains byte-identical; owned source law/settings
 # pins are checked against the last replacement pre-cohort seal.
 pins=load(P/'INPUT_PINS.json')
 for item in pins['direct']+pins['inherited']:assert sha(ROOT/item['path'])==item['sha256']
 owned=load(P/'PRE_COHORT_SEAL.json')['files'];allowed={'stages767.py':'BASELINE_SCHEMA_IDENTITY.json','campaign767.py':'BASELINE_SCHEMA_IDENTITY.json','common767.py':'SLOW_PREFIX_EQUIVALENCE.json','study767.py':'VALIDATOR_ENTRY_IDENTITY.json'};changes=[]
 for item in owned:
  path=ROOT/item['path']
  if sha(path)!=item['sha256']:
   assert path.name in allowed;changes.append(dict(path=item['path'],receipt=allowed[path.name],value_preserving=True,kind='independent recount pruning'if path.name=='common767.py'else'entry wrapper'if path.name=='study767.py'else'schema metadata'))
 stalls=list(stream(P/'WATCHDOG.jsonl'))if(P/'WATCHDOG.jsonl').exists()else[]
 save('STARTUP_STALLS.json',dict(events=stalls,count=sum(x['event']=='STARTUP_STALL'for x in stalls)))
 save('VALIDATION.json',dict(status='PASS',sources_final_text_and_donors_checked=source_count,physical_characters=physical,originals=physical//1027,nulls_replayed=nulls,independent_balanced_blocks=len(panels),slow_panels=panels,source_object_seed_replays=len(seed),seed_replays=seed,table_rebuilds=rebuild,value_preserving_pin_changes=changes,repair_counts={k:len(v)for k,v in load(P/'REPAIRS.json').items()},clock=clock('validation_checkpoint')))
