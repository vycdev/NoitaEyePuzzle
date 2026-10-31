from campaign754 import *
from rectangle754 import summary,decompose

def slow_detect(S):
 # Independently written literal extension oracle; no native detector or producer import.
 cuts=[0]*9
 for j in range(1,9):cuts[j]=max(lcp(S[i],S[j]) for i in range(j))
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   for offset in range(1-len(S[i]),len(S[j])):
    lo=max(cuts[i],cuts[j]-offset);hi=min(len(S[i]),len(S[j])-offset)
    for start in range(lo,hi-23):
     f={};rev={};end=start;literal=0
     while end<hi:
      a,b=S[i][end],S[j][end+offset]
      if a in f and f[a]!=b or b in rev and rev[b]!=a:break
      f[a]=b;rev[b]=a;literal+=a==b;end+=1
     n=end-start
     if n<24 or n-len(f)<3 or literal*4>n:continue
     if start>lo:
      a,b=S[i][start-1],S[j][start+offset-1]
      if (a not in f or f[a]==b) and (b not in rev or rev[b]==a):continue
     out.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+offset,'other_end':end+offset,'offset':offset,'length':n,'strength':n-len(f),'distinct':len(f),'literal_equalities':literal,'arrows':[[x,y] for x,y in sorted(f.items())]})
 return out

def independent_components(rows):
 # Sums-of-squares projection route, separately expressed from rectangle754.
 from fractions import Fraction
 out={}
 for lang in ['en','fi']:
  v=[r for r in rows if r['language']==lang];by={(r['source_index'],r['key_index']):r for r in v};out[lang]={}
  for f in ['E8','S2','bin1_4','bin5_8','bin9_16','bin17_32','bin33_64','J']:
   # E8 exactly reconstructed from integer numerator and denominator.
   a=[[Fraction(sum(by[i,j]['lag_counts'][:8]),by[i,j]['S2']) if f=='E8' else Fraction(by[i,j][f]) for j in range(64)] for i in range(8)]
   g=sum(map(sum,a),Fraction())/512;total=sum((x-g)**2 for row in a for x in row)/512;s=sum((sum(row)/64-g)**2 for row in a)/8;k=sum((sum(a[i][j] for i in range(8))/8-g)**2 for j in range(64))/64;it=total-s-k;out[lang][f]={'total':float(total),'raw':{'source':float(s),'key':float(k),'interaction':float(it)}}
 return out

def main():
 clock('validation_before');rows=readrows(G/'rectangle_rows.jsonl');preds=json.loads((G/'rectangle_predictors.json').read_text());z=json.loads((D/'RECTANGLE.json').read_text());other=independent_components(rows);maxerr=0
 for l in ['en','fi']:
  for f in other[l]:
   for typ in ['total','raw']:
    if typ=='total':maxerr=max(maxerr,abs(other[l][f][typ]-z['languages'][l][f][typ]))
    else:
     for c in ['source','key','interaction']:maxerr=max(maxerr,abs(other[l][f][typ][c]-z['languages'][l][f][typ][c]))
 assert maxerr<1e-9
 # Every bootstrap rectangle's components are rederived via an independent vector projection.
 bulk=json.loads((G/'rectangle_bootstrap.json').read_text());booterr=0;point={}
 for l in ['en','fi']:
  by={(r['source_index'],r['key_index']):r for r in rows if r['language']==l};ix=bulk['indices'][l]
  for f in bulk['components'][l]:
   a=np.array([[by[i,j][f] for j in range(64)] for i in range(8)],float)
   for b in range(2000):
    arr=a[np.array(ix['source'][b])][:,np.array(ix['key'][b])];flat=arr.ravel();mu=flat.sum()/512;rv=np.repeat(arr.sum(1)/64,64);cv=np.tile(arr.sum(0)/8,8);res=flat-rv-cv+mu;ss=float((rv-mu)@(rv-mu)/512);kk=float((cv-mu)@(cv-mu)/512);ii=float(res@res/512);ref=bulk['components'][l][f][b]
    for c,vv in [('source',ss),('key',kk),('interaction',ii)]:booterr=max(booterr,abs(vv-ref['raw'][c]))
 assert booterr<1e-8
 # Empty-directory rebuild replays all2,000 identical crossed resamples and full saved-row reducers.
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);(empty/'rectangle_rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rows));rz,rb=summary(readrows(empty/'rectangle_rows.jsonl'),json.loads(canon(preds)));assert canon(rz)==canon(z);assert canon(rb)==canon(bulk);(empty/'RECTANGLE.json').write_text(canon(rz));(empty/'rectangle_bootstrap.json').write_text(canon(rb))
 br=readrows(G/'both_rows.jsonl');bt=tables(br);bb=R.bootstrap(br,seed=754090300,reps=2000);assert canon(bt)==canon(json.loads((D/'BOTH_TABLES.json').read_text()));assert canon(bb)==canon(json.loads((D/'BOTH_BOOTSTRAP.json').read_text()));(empty/'BOTH_TABLES.json').write_text(canon(bt));(empty/'BOTH_BOOTSTRAP.json').write_text(canon(bb))
 # Sixteen slow detections,8 per language, cover all8 source rows and8 distinct keys.
 selected=[];seedselected=[]
 for q in map(json.loads,open(G/'rectangle_packets.jsonl')):
  if q['key_index']==q['source_index'] and q['key_index']<8:selected.append(q)
  if q['key_index']==q['source_index'] and q['key_index']<4:seedselected.append(q)
 slow=[]
 for q in selected:
  H=slow_detect(q['S']);assert canon(sorted(H,key=canon))==canon(sorted(q['H'],key=canon));bfs=graph(H,True);uf=graph(q['H']);assert bfs==uf;slow.append({'trial':q['trial'],'language':q['language'],'passages':len(H),'R':bfs['R'],'J':bfs['J'],'M':bfs['M']});print('slow detector',len(slow),flush=True)
 # Seed regeneration uses original pinned constructors/source in this task's namespace.
 sourceqs=readrows(G/'rectangle_sources.jsonl');keyqs=readrows(G/'rectangle_keys.jsonl');sourceby={l:[q for q in sourceqs if q['source']['A']==(27 if l=='en' else 30)] for l in ['en','fi']};keyby={l:[q for q in keyqs if q['language']==l] for l in ['en','fi']};server=Server();replays=[]
 try:
  for q in seedselected:
   lang=q['language'];oldsrc=sourceby[lang][q['source_index']];oldkey=keyby[lang][q['key_index']];src=server.call({'mode':'sources','trials':[oldsrc['trial']]})[0];key=server.call({'mode':'keys','A':len(q['key']['read']),'trials':[oldkey['trial']]})[0];assert canon(src)==canon(oldsrc);assert canon(key['key'])==canon(oldkey['key']);new=copy.deepcopy(q);new['pt']=src['source']['pt'];new['book']=src['source']['book'];new['key']=key['key'];new['S']=[codec(new['key'],p) for p in new['pt']];new['H']=detect(new['S']);assert digest(new)==digest(q);replays.append({'trial':q['trial'],'object_hash':digest(new),'source_object_hash':digest(src),'key_object_hash':digest(key)})
 finally:server.close()
 assert len(replays)==8 and len(slow)==16
 seal=json.loads((D/'PRE_STAGE2_SEAL.json').read_text());changed=[name for name,sha in seal['pins'].items() if hashlib.sha256((D/name).read_bytes()).hexdigest()!=sha];assert not changed,changed
 save('VALIDATION.json',{'status':'DONE','independent_rational_component_max_error':maxerr,'independent_bootstrap_projection_max_error':booterr,'all_bootstrap_components':2*8*2000,'slow_detector_BFS':slow,'seed_object_replays':replays,'empty_canonical_rebuild':{'rectangle_tables':True,'rectangle_resamples':2000,'both_tables':True,'both_resamples':2000},'frozen_code_changed':changed,'accepted_main_keys':'NOT_RUN','null_channel_new_draws':'NOT_RUN_BY_STAGE2_RULE','raw_Eye_reads':0,'private_fixture_reads':0});clock('validation_checkpoint');print('VALIDATION_DONE',flush=True)
if __name__=='__main__':main()
