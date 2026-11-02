from common871 import *
from law871 import *
import census871 as CS
from pipeline871 import Bridge
from decision871 import summarize,choose,paired
import statistics
ANCHORS=['PROSE','RECORD_LEMMA_FIELDS','CIRCULATION_URN']
def anchor(bridge,law,trial,index):
 if law=='PROSE':return generate(dict(id=law,law=law),trial,index)
 b=book_for(index);books=read(BOOKPATH);residue=next(j for j,x in enumerate(books)if x['book']==b['book']);t=trial+(residue-trial%9)%9
 s=bridge.call(kind='anchor',law=law,trial=t);s.update(language=b['language'],index=index,setting=law,rejected=bad24(s['pt']),generator_inputs=['public book','body lengths','opening tree','781 recipe','seed'])
 return s
def run():
 start=time.monotonic();clock('census_before');assert read(D/'CONTROLS.json')['status']=='PASS';bridge=Bridge('census');folder=G/'census';folder.mkdir(exist_ok=True);allrows=[];counts={}
 try:
  specs=[dict(id=a,law=a)for a in ANCHORS]+SETTINGS['C1']+SETTINGS['G3L']
  for ordinal,spec in enumerate(specs):
   ident=spec['id'];rows=[];attempts=0;rejected=0
   with(folder/(ident+'.jsonl')).open('x')as rf,(folder/(ident+'.sources.jsonl')).open('x')as sf:
    for index in range(2048):
     attempt=0
     while True:
      assert time.monotonic()-start<1800,'census30minute limit'
      trial=871000000+ordinal*1000000+index*900+attempt*9;attempt+=1;attempts+=1
      s=anchor(bridge,ident,trial,index)if ident in ANCHORS else generate(spec,trial,index)
      if s['rejected']:rejected+=1;continue
      break
     r=CS.measure(s['pt']);r.update(setting=ident,law=spec['law'],index=index,trial=trial,half='selection'if index%4<2 else'confirmation',language=s['language'],book=s['book'],attempts=attempt)
     nr=None
     if spec['law']in SETTINGS:
      null=structural_null(s,trial);nr=CS.measure(null['pt']);nr.update(setting=ident+'_STRUCTURAL_NULL',law=spec['law'],index=index,trial=trial,half=r['half'],language=s['language'],book=s['book']);r['null_MAPX']=nr['MAPX']
      rf.write(canon(nr)+'\n');allrows.append(nr)
     rf.write(canon(r)+'\n');sf.write(canon(s)+'\n');rows.append(r);allrows.append(r)
     if index<16 and index%2==0:assert CS.measure(s['pt'],True)==CS.measure(s['pt'])
   counts[ident]=dict(proposals=attempts,rejected=rejected,rejection_rate=rejected/attempts,NO_TEXT=rejected/attempts>.02)
   print(canon(dict(setting=ident,accepted=len(rows),rejected=rejected,selection_MAPX=sum(r['MAPX']for r in rows if r['half']=='selection'),confirmation_MAPX=sum(r['MAPX']for r in rows if r['half']=='confirmation'),elapsed_s=time.monotonic()-start)),flush=True)
   write(D/'CENSUS_PROGRESS.json',dict(done=list(counts),seconds=time.monotonic()-start))
  result={}
  for spec in specs:
   ident=spec['id'];rr=[r for r in allrows if r['setting']==ident];z=dict(**counts[ident],selection=summarize([r for r in rr if r['half']=='selection']),confirmation=summarize([r for r in rr if r['half']=='confirmation']),all=summarize(rr),splits={lang:summarize([r for r in rr if r['language']==lang])for lang in ['en','fi']})
   if spec['law']in SETTINGS:
    aa=sorted([r for r in rr if r['half']=='confirmation'],key=lambda r:r['index']);nn=sorted([r for r in allrows if r['setting']==ident+'_STRUCTURAL_NULL'and r['half']=='confirmation'],key=lambda r:r['index']);pp=sorted([r for r in allrows if r['setting']=='PROSE'and r['half']=='confirmation'],key=lambda r:r['index']);z['structural_null']=summarize(nn);z['vs_null']=paired(aa,nn,'MAPX');z['vs_prose']=paired(aa,pp,'MAPX');z['map_part']=not z['NO_TEXT']and z['confirmation']['events']['MAPX']['rate']>=.1 and z['vs_null']['p']<.002 and z['vs_prose']['p']<.002
   result[ident]=z
  selected={law:choose([r for r in allrows if r['law']==law and r['half']=='selection'and not r['setting'].endswith('_STRUCTURAL_NULL')])for law in SETTINGS}
  # Histograms/offsets can be large: bulk complete tables plus compact receipt.
  write(G/'CENSUS_TABLES_FULL.json',result)
  compact=copy_compact(result)
  write(D/'CENSUS.json',compact);write(D/'SELECTION.json',selected);write(D/'CENSUS_COUNTS.json',counts)
  checkpoint('census_complete',seconds=time.monotonic()-start,selected=selected)
 finally:bridge.close()
def copy_compact(result):
 import copy
 z=copy.deepcopy(result)
 def walk(x):
  if isinstance(x,dict):
   for k in ['histograms','no_class_bodies','offsets']:
    if k in x:x[k+'_distinct']=len(x[k]);x.pop(k)
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 walk(z);return z
if __name__=='__main__':run()
