from base778 import *
import independent778 as I
def stage2():
 clock('stage2_before');rr=[r for slot in range(2)for stage in ['main','report']for r in rows(P775/'generated'/stage/f'part{slot}'/'rows.jsonl')];books={};paths={}
 for a in ['R63_BX','R63_W1_BX','R63_W2','K0_W1','K0_F1']:
  vv=[r for r in rr if r['id']==a];groups={}
  for book in sorted({r['book']for r in vv}):
   vs=[r for r in vv if r['book']==book];groups[str(book)]=dict(language=vs[0]['language'],n=len(vs),largest_le5=event([r['largest']<=5 for r in vs]),CMm5=event([r['CMm5']for r in vs]),largest=describe([r['largest']for r in vs]))
  books[a]=groups;gg=[r for k in range(2)for r in read(G/f'giants{k}.json')[a]];assert len(gg)==256,(a,len(gg));giants=[r for r in gg if r['largest']>5];window=collections.defaultdict(list)
  for r in gg:
   previous=0
   for step in r['path']:
    i,j,d,s,e=step['window'];matching=[v for v in I.WINDOWS if v[:3]==(i,j,d)];before=min([max(0,v[3]-s)for v in matching],default=0);after=min([max(0,e-v[4])for v in matching],default=0)
    window[canon([i,j,d])].append(dict(before=before,after=after,piece=step['largest_target_piece'],growth=step['largest_target_piece']-previous,joins_target=step['target_nodes']>0));previous=step['largest_target_piece']
  paths[a]=dict(n=256,giants=len(giants),largest=describe([r['largest']for r in gg]),overlap=event([r['overlap']for r in gg]),overlap_among_giants=event([r['overlap']for r in giants])if giants else None,overlap_carries_among_giants=event([r['overlap_carries']for r in giants])if giants else None,largest_body_mean={str(b):sum(r['body_counts'].get(str(b),0)for r in gg)/len(gg)for b in range(9)},windows={w:dict(n=len(v),before=describe([r['before']for r in v]),after=describe([r['after']for r in v]),largest_target_piece=describe([r['piece']for r in v]),positive_growth=sum(r['growth']>0 for r in v),joins_target=sum(r['joins_target']for r in v))for w,v in window.items()})
 save('GIANT_PATH_SUMMARY.json',dict(classification='DESCRIPTIVE',weight=0,cells=paths,full_path_files=['generated/giants0.json','generated/giants1.json'],order='lexicographic machine-pair, signed offset, then interval start; target is the final largest class, not a freshly selected class at each step'))
 save('SAVED_BOOK_LANGUAGE.json',dict(classification='DESCRIPTIVE',weight=0,cells=books,scope='All saved rows per cell. Public-book rotation is a fixed component of this prior; the shares are descriptive, not a new law or gate.'))
 # Exactly64 supplied-key corner packets per machine: all available CMm5
 # packets first, then CMm packets to64, since fewer than64 R CMm5 exist.
 native();cornerkeys={};codec=[]
 for family in ['R','K']:
  vv=[r for r in rr if not r['control']and(r['id'].startswith('R63')if family=='R'else r['id'].startswith('K0'))and r['CMm']]
  chosen=sorted(vv,key=lambda r:(not r['CMm5'],digest(['778cornercodec',r['trial'],r['id']])))[:64];assert len(chosen)==64
  cornerkeys.update({(r['trial'],r['id']):family for r in chosen})
 for slot in range(2):
  for stage in ['main','report']:
   for q in rows(P775/'generated'/stage/f'part{slot}'/'packets.jsonl'):
    k=q['trial'],q['id']
    if k not in cornerkeys:continue
    for pt,ct in zip(q['pt'],q['S']):assert I.encode(q['key'],pt)==ct
    codec.append(dict(trial=q['trial'],id=q['id'],machine=cornerkeys[k],CMm5=next(r['CMm5']for r in rr if(r['trial'],r['id'])==k)))
 save('CORNER_ENCODER_REBUILD.json',dict(all_pass=True,packets=codec,per_machine=dict(collections.Counter(r['machine']for r in codec)),CMm5_first_then_CMm='There are fewer than64 saved R CMm5 corners. Every available one is included, then fixed-hash CMm corners fill64. No block is claimed CMm5 when it is not.'))
 # Audit the optional fence on64 new source draws, without ciphertext counting.
 audit=[];failure=None
 for i in range(64):
  try:
   s=source(778020000+i,i,'R63_F1_BX');I.check_source(s);audit.append(dict(trial=s['trial'],source_hash=s['source_hash'],no24=True))
  except(AssertionError,ValueError)as e:failure=repr(e);break
 save('FENCE_SOURCE_AUDIT.json',dict(status='NOT_RUN'if failure else'PASS',n=len(audit),failure=failure,draws=audit,weight=0))
 checkpoint('stage2',corner_encoder_packets=len(codec),fence_status='NOT_RUN'if failure else'PASS');return dict(stage2=True,fence_status='NOT_RUN'if failure else'PASS')
