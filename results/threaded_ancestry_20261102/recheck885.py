from law885 import *
from decision885 import *
clock('recheck_before');tic=time.monotonic();checks=collections.Counter();geometry={};rows=[]
for ord,spec in enumerate(SETTINGS+[dict(id='PROSE',frame='PROSE',layout='PROSE')]):
 stored=[json.loads(x)for x in(G/'census_final'/(spec['id']+'.rows.jsonl')).open()];rows+=stored;gen=[];offsets=collections.Counter()
 for i in range(16):
  t=885500000+ord*10000000+i*1000
  if spec['id']=='PROSE':
   a=0
   while True:
    s=F.generate(dict(id='PROSE',law='PROSE'),t+a,i);a+=1
    if not s['rejected']:break
   variants=[('LAW',s)]
  else:
   s=source(spec,t,i);variants=[('LAW',s),('STRUCT',F.structural_null(s,t)),('UNALIGN',unalign(s,885990000+t))]
   mask=[set(t for p in s['placements']if p['body']==b for t in range(p['start'],p['start']+len(p['text'])))for b in range(9)]
   frame_letters=sum(map(len,mask));tiefill=bothfill=slots0=ties=0
   for a,b,t,bi,dep in slots(s['pt']):
    if bi!=3:continue
    both=t not in mask[a]and t not in mask[b]and OPEN[a]<t<=OPEN[a]+spec['W']and OPEN[b]<t<=OPEN[b]+spec['W'];bothfill+=both;tiefill+=both and s['pt'][a][t]==s['pt'][b][t];slots0+=1;ties+=s['pt'][a][t]==s['pt'][b][t]
   gen.append(dict(frame_letters=frame_letters,filler_share=(867-frame_letters)/867,both_strip_filler=bothfill,aligned_equal=tiefill,all_ties=ties,slots=slots0))
  for kind,x in variants:
   r=next(r for r in stored if r['index']==i and r['kind']==kind);assert digest(x['pt'])==r['source_hash'];w=CS.literal_windows(x['pt'],True);sh=CT.shape(w)
   for k,v in sh.items():assert r[k]==v,(spec['id'],i,kind,k)
   if kind=='LAW'and spec['id']!='PROSE':
    uf=UF()
    for a,b,d,left,right in w:
     for at in range(left,right):uf.union(OFF[a]+at,OFF[b]+at+d)
    for cc in uf.components():
     for x0,y0 in itertools.combinations(cc,2):
      a=max(b for b in range(9)if OFF[b]<=x0);b=max(b for b in range(9)if OFF[b]<=y0)
      if a!=b:offsets[str((y0-OFF[b])-(x0-OFF[a]))]+=1
   assert r['tie_bins']==CT.tie_bins_independent(x['pt']);checks[spec['id']+'__'+kind]+=1
 if gen:geometry[spec['id']]=dict(n=16,mean_frame_letters=statistics.mean(x['frame_letters']for x in gen),mean_global_filler=statistics.mean(x['filler_share']for x in gen),lag17_32_equal_precision_on_both_strip_filler=sum(x['aligned_equal']for x in gen)/sum(x['both_strip_filler']for x in gen)if sum(x['both_strip_filler']for x in gen)else None,all_class_pair_offset_hist=dict(offsets),small_offset_share=sum(v for k,v in offsets.items()if abs(int(k))<=3)/sum(offsets.values())if offsets else None)
# Rebuild source verdicts solely from serialized rows.
z=read(D/'CENSUS.json');proposals={i:v['proposals']for i,v in z.items()};sel=select(rows,dict(proposals,PROSE=read(D/'CENSUS_PROGRESS.json')['proposals']['PROSE']));assert sel==read(D/'SELECTION.json')['pairs']
for ident,v in z.items():
 for half in ['selection','confirmation']:
  a=[r for r in rows if r['setting']==ident and r['half']==half and r['kind']=='LAW'];n=[r for r in rows if r['setting']==ident and r['half']==half and r['kind']=='STRUCT'];p=[r for r in rows if r['setting']=='PROSE'and r['half']==half]
  assert v[half]['MAPW']==sum(r['MAPW']for r in a);assert v[half]['vs_struct']==fisher(a,n);assert v[half]['vs_prose']==fisher(a,p)
machine={}
for stage in ['pilot','main']:
 path=G/stage/'rows.jsonl'
 if not path.exists():continue
 rs=[json.loads(l)for l in path.open()];g={c:summary([r for r in rs if r['cell']==c])for c in {r['cell']for r in rs}};assert g==read(D/(stage.upper()+'.json'))['groups'];machine[stage]=dict(rows=len(rs),groups=len(g),rebuild=True)
eye=collections.Counter()
for cc in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
 for a,b in itertools.combinations(cc,2):
  if a['body']!=b['body']:
   if a['body']>b['body']:a,b=b,a
   eye[str(b['position']-a['position'])]+=1
write(D/'RECHECK.json',dict(passed=True,source_blocks=dict(checks),geometry=geometry,Eye_receipt_offset_hist=dict(eye),Eye_small_offset_share=sum(v for k,v in eye.items()if abs(int(k))<=3)/sum(eye.values()),machine=machine,seconds=time.monotonic()-tic));checkpoint('recheck_complete',seconds=time.monotonic()-tic)
