from common875 import *
from protocol875 import RW,RD,FORCED
from counter875 import *
from law875 import generate,structural_null,SETTINGS
from stage1_875 import summary,paired,reject,stream
import census875 as CS
import sites875 as Sites
import statistics
def source(spec,trial,index):
 attempt=0
 while True:
  s=generate(spec,trial+attempt,index);attempt+=1
  if not s['rejected']:return s,attempt
def ties():
 clock('stage2_before');start=time.monotonic();groups={};out=[]
 frames=read(D/'FRAMES.json')
 # Reuse the first256 fresh Stage1 blocks; census randomness is untouched.
 for s in stream(G/'stage1/sources.jsonl'):
  if s['index']>=256:continue
  out.append(dict(source=s['law'],language=s['language'],index=s['index'],bins=tie_bins(s['pt'])))
 for index in range(256):
  assert time.monotonic()-start<1200
  s=Sites.generate('REAL',875200000+index,index);b=tie_bins(s['pt']);assert b==tie_bins_independent(s['pt'])
  out.append(dict(source='SB3L',language=s['language'],index=index,bins=b))
 for law in ['PROSE','C1','G3L','SB3L']:
  groups[law]={}
  for lang in ['all','en','fi']:
   rows=[r for r in out if r['source']==law and (lang=='all' or r['language']==lang)];groups[law][lang]=dict(n=len(rows),mean_bins=[statistics.mean(r['bins'][j] for r in rows) for j in range(5)],total_bins=[sum(r['bins'][j] for r in rows) for j in range(5)])
 write(G/'TIE_ROWS.json',out);write(D/'TIE_CENSUS.json',dict(groups=groups,forced=FORCED,forced_plan=Sites.build('REAL',875200000)['anatomy']))
 checkpoint('stage2_complete',seconds=time.monotonic()-start,groups=groups)
def chi(bins):return sum((a-b)**2/b for a,b in zip(bins,FORCED))
def revisions():
 clock('stage3_before');start=time.monotonic();folder=G/'revision';folder.mkdir();tables={};selection={};choices={};allrows=[]
 for ordinal,spec in enumerate(RW+RD):
  ident=spec['id'];rows=[];proposals=rejected=0
  with (folder/(ident+'.jsonl')).open('w') as rf,(folder/(ident+'.sources.jsonl')).open('w') as sf:
   for index in range(2048):
    assert time.monotonic()-start<2400,'stage3 40minute limit'
    s,attempt=source(spec,875300000+ordinal*10000000+index*1000,index);proposals+=attempt;rejected+=attempt-1
    s.update(law=spec['law'],setting=ident)
    r=decorate(CS.measure(s['pt']),s['pt']);r.update(setting=ident,law=spec['law'],index=index,half='selection' if index%4<2 else 'confirmation',trial=s['trial'],language=s['language'],book=s['book'])
    nn=structural_null(s,s['trial']);nr=decorate(CS.measure(nn['pt']),nn['pt']);nr.update({k:r[k] for k in ['law','index','half','trial','language','book']});nr['setting']=ident+'_NULL'
    for row in [r,nr]:rf.write(canon(row)+'\n');rows.append(row);allrows.append(row)
    sf.write(canon(s)+'\n')
    if index<16:
     sh=shape(CS.literal_windows(s['pt'],True));assert all(sh[k]==r[k] for k in sh);assert r['tie_bins']==tie_bins_independent(s['pt'])
   z={p:summary([r for r in rows if r['setting']==ident and r['half']==p]) for p in ['selection','confirmation']};z['rejection']=reject(proposals,rejected)
   z['null_confirmation']=summary([r for r in rows if r['setting']!=ident and r['half']=='confirmation']);z['selection_chi']=chi(z['selection']['mean_ties']);tables[ident]=z
   print(canon(dict(setting=ident,selection=z['selection']['MAPW'],confirmation=z['confirmation']['MAPW'],rejection=z['rejection']['rate'],seconds=time.monotonic()-start)),flush=True)
 for law,specs in [('RW',RW),('RD',RD)]:
  # The selection function accepts only selection-tagged counts.
  ident=select_setting([r for r in allrows if r['law']==law and not r['setting'].endswith('_NULL') and r['half']=='selection']);choices[law]=ident
  a=[r for r in allrows if r['setting']==ident and r['half']=='confirmation'];b=[r for r in allrows if r['setting']==ident+'_NULL' and r['half']=='confirmation'];p=[decorate(dict(r)) for r in stream(G/'stage1/rows.jsonl') if r['setting']=='PROSE' and r['index']%4>=2][:1024]
  z=tables[ident];z['vs_null']=paired(a,b);z['vs_prose']=paired(a,p);z['map_part']=z['rejection']['eligible'] and z['confirmation']['MAPW']/1024>=.1 and z['vs_null']['p']<.002 and z['vs_prose']['p']<.002
 write(D/'REVISION_CENSUS.json',tables);write(D/'REVISION_SELECTION.json',choices);checkpoint('stage3_complete',seconds=time.monotonic()-start,selected=choices,selected_tables={x:tables[x] for x in choices.values()})
def select_setting(rows):
 assert rows and all(r['half']=='selection' for r in rows),'confirmation used for selection'
 ids=sorted({r['setting'] for r in rows});groups={a:[r for r in rows if r['setting']==a] for a in ids}
 return max(ids,key=lambda a:(sum(r['MAPW'] for r in groups[a]),-chi([statistics.mean(r['tie_bins'][j] for r in groups[a]) for j in range(5)]),-ids.index(a)))
if __name__=='__main__':
 if sys.argv[1]=='ties':ties()
 else:revisions()
