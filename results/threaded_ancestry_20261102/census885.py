from law885 import *
from decision885 import select,rate,fisher
clock('census_before');tic=time.monotonic();assert read(D/'CONTROLS.json')['passed'];rows=[];proposals={};folder=G/'census';folder.mkdir(exist_ok=True)
# Tiny pilot before this main, full real source/null/metric paths.
pilot=[]
for spec in SETTINGS:
 for i in range(4):
  s=source(spec,885400000+SETTINGS.index(spec)*1000000+i*1000,i);r=maprow(s);n=F.structural_null(s,s['trial']);nr=maprow(n);u=unalign(s,s['trial']);ur=maprow(u);pilot.append(dict(setting=spec['id'],MAPW=r['MAPW'],null=nr['MAPW'],unalign=ur['MAPW']))
write(D/'CENSUS_PILOT.json',dict(n=len(pilot),rows=pilot,seconds=time.monotonic()-tic));clock('census_main_before')
mainstart=time.monotonic()
for ord,spec in enumerate(SETTINGS+[dict(id='PROSE',frame='PROSE',layout='PROSE')]):
 ident=spec['id'];np0=rej=0
 with(folder/(ident+'.rows.jsonl')).open('w')as rf:
  for i in range(2048):
   assert time.monotonic()-tic<1800,'census30m'
   t=885500000+ord*10000000+i*1000
   if ident=='PROSE':
    attempt=0
    while True:
     s=F.generate(dict(id='PROSE',law='PROSE'),t+attempt,i);attempt+=1
     if not s['rejected']:break
    s['attempts']=attempt
   else:s=source(spec,t,i)
   np0+=s['attempts'];rej+=s['attempts']-1
   samples=[('LAW',s)]
   if ident!='PROSE':samples+=[('STRUCT',F.structural_null(s,t)),('UNALIGN',unalign(s,t))]
   for kind,x in samples:
    r=maprow(x);r.update(index=i,trial=s['trial'],setting=ident,frame=spec['frame'],layout=spec['layout'],half='selection'if i%4<2 else'confirmation',kind=kind,language=s['language'],book=s['book'],source_hash=digest(x['pt']),attempts=s['attempts'])
    rf.write(canon(r)+'\n');rows.append(r)
    if i<16:
     sh=CT.shape(CS.literal_windows(x['pt'],True));assert all(sh[k]==r[k]for k in sh);assert r['tie_bins']==CT.tie_bins_independent(x['pt'])
   if i%256==255:rf.flush();clock('census_progress',setting=ident,n=i+1,seconds=time.monotonic()-tic)
  proposals[ident]=dict(proposals=np0,rejected=rej,rate=rej/np0,price_bits=-math.log2(1-rej/np0))
 selected=select(rows,proposals)if ord>=15 else None
 write(D/'CENSUS_PROGRESS.json',dict(completed=ord+1,seconds=time.monotonic()-tic,proposals=proposals))
selection=select(rows,proposals);chosen=[v['selected']for v in selection.values()if v['selected']];tables={}
for spec in SETTINGS:
 ident=spec['id'];table=dict(proposals=proposals[ident])
 for half in ['selection','confirmation']:
  a=[r for r in rows if r['setting']==ident and r['half']==half and r['kind']=='LAW'];n=[r for r in rows if r['setting']==ident and r['half']==half and r['kind']=='STRUCT'];u=[r for r in rows if r['setting']==ident and r['half']==half and r['kind']=='UNALIGN'];p=[r for r in rows if r['setting']=='PROSE'and r['half']==half]
  table[half]=dict(n=len(a),MAPW=sum(r['MAPW']for r in a),rate=rate(a,'MAPW'),vs_struct=fisher(a,n),vs_prose=fisher(a,p),struct_MAPW=sum(r['MAPW']for r in n),unalign_MAPW=sum(r['MAPW']for r in u),failing_clauses=dict(collections.Counter(f for r in a for f in r['failures'])),median={k:statistics.median(r[k]for r in a)for k in ['R','J','M','largest']},tie_means=[statistics.mean(r['tie_bins'][b]for r in a)for b in range(5)],offset_hist=dict(collections.Counter(str(x)for r in a for x in r['offsets'])))
 z=table['confirmation'];table['map_part']=z['rate']>=.1 and z['vs_struct']<.002 and z['vs_prose']<.002;tables[ident]=table
write(D/'CENSUS.json',tables);write(D/'SELECTION.json',dict(pairs=selection,selected=chosen));checkpoint('census_complete',seconds=time.monotonic()-tic,main_seconds=time.monotonic()-mainstart,selected=chosen,label='CANNOT_FIT'if not chosen else'CONTINUE')
