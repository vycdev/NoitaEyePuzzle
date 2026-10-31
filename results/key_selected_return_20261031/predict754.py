from common754 import *
lib754=C.CDLL(str(G/'theory754.dylib'));P=C.POINTER(C.c_double)
lib754.analytic754.argtypes=[I,I,P,C.c_int,C.c_int,P,P]
lib754.empirical754.argtypes=[I,I,C.c_int,I,I,I]
lib754.simulate754.argtypes=[I,I,P,C.c_int,C.c_int,C.c_int,C.c_uint64,C.POINTER(C.c_int64)]
class Predictors:
 def __init__(self):
  self.sources={l:[] for l in ['en','fi']}
  for q in readrows(G/'calibration_sources.jsonl'):self.sources['en' if q['source']['A']==27 else 'fi'].append(q['source'])
  self.share=json.loads((D/'CALIBRATION.json').read_text())['shared_tail_share']
  self.pt={l:[ints(sum(s['pt'],[])) for s in self.sources[l]] for l in self.sources};self.lengths=ints(L)
 def analytic(self,k,lang):
  U=ints(sum(k['actions'],[]));read=ints(k['read']);pi=(C.c_double*len(read))(*Law.FREQ[lang]['pi']);share=(C.c_double*32)(*self.share[lang]);out=(C.c_double*96)();lib754.analytic754(U,read,pi,len(read),32,share,out);v=list(out);mix=v[64:]
  return {'P_A':sum(mix[:8])/sum(mix),'PRED_S2':36*sum(mix),'bin1_4':36*sum(mix[:4]),'bin5_8':36*sum(mix[4:8]),'independent':v[:32],'common':v[32:64],'mixed':mix}
 def empirical_counts(self,k,lang):
  U=ints(sum(k['actions'],[]));read=ints(k['read']);rows=[]
  for pt in self.pt[lang]:
   out=(C.c_int*64)();lib754.empirical754(U,read,len(read),pt,self.lengths,out);rows.append(list(out))
  return rows
 def empirical(self,k,lang):
  rows=self.empirical_counts(k,lang);values=[sum(v[:8])/sum(v[:32]) for v in rows if sum(v[:32])];return {'P_E':statistics.mean(values) if values else None,'sources_defined':len(values),'S2':[sum(v[:32]) for v in rows]}
 def value(self,k,lang,name):return self.analytic(k,lang)['P_A'] if name=='P_A' else self.empirical(k,lang)['P_E']

def return_counts(S):
 counts=[0]*64
 for i,j in itertools.combinations(range(9),2):
  d=lcp(S[i],S[j]);limit=min(len(S[i]),len(S[j]))
  if not 0<d<limit:continue
  for g in range(1,min(65,limit-d)):counts[g-1]+=S[i][d+g]==S[j][d+g]
 return counts

def stage1():
 clock('stage1_before');assert json.loads((D/'STAGE0_COMPLETE.json').read_text())['status']=='DONE'
 jobs=[]
 for lang,offset in [('en',0),('fi',1000)]:
  t=754010000+offset
  while sum(q['language']==lang for q in jobs)<4:
   if ('en' if t%9<3 else 'fi')==lang:jobs.append({'trial':t,'language':lang})
   t+=1
 p,sec=node('sources',jobs,'calibration_sources');sources=readrows(p);shares={};hashes=[]
 for lang in ['en','fi']:
  counts=[0]*32;n=0
  for q in sources:
   if q['source']['A']!=(27 if lang=='en' else 30):continue
   S=q['source']['pt'];hashes.append({'trial':q['trial'],'language':lang,'object_hash':digest(q)})
   for i,j in itertools.combinations(range(9),2):
    d=lcp(S[i],S[j]);same=True;n+=1
    for g in range(1,33):same=same and S[i][d+g]==S[j][d+g];counts[g-1]+=same
  shares[lang]=[x/n for x in counts]
 save('CALIBRATION.json',{'status':'FROZEN','sources':hashes,'shared_tail_share':shares,'measurement':'source letters alone; whole suffix from divergence+1 through lag equal','key_access':False,'main_reuse':False,'source_generation_seconds':sec})
 pred=Predictors();jobs=[dict(A=27 if i<32 else 30,language='en' if i<32 else 'fi',trial=754020000+i) for i in range(64)];p,sec=node('keys',jobs,'predictor_check_keys');keys=readrows(p);alpha=.01;N=16384;m=64*64;bound=math.sqrt(math.log(2*m/alpha)/(2*N));worst=0;errors=[];timings={'P_A':0,'P_E':0};predrows=[];physical=0
 for idx,q in enumerate(keys):
  k=q['key'];lang=q['language'];legal(k);t=time.monotonic();a=pred.analytic(k,lang);timings['P_A']+=time.monotonic()-t;t=time.monotonic();e=pred.empirical(k,lang);timings['P_E']+=time.monotonic()-t;predrows.append({'trial':q['trial'],'language':lang,'key_hash':digest(k),**a,**e})
  out=(C.c_int64*64)();U=ints(sum(k['actions'],[]));read=ints(k['read']);pi=(C.c_double*len(read))(*Law.FREQ[lang]['pi']);lib754.simulate754(U,read,pi,len(read),32,N,754025000+idx,out)
  for j,(v,p0) in enumerate(zip(out,a['independent']+a['common'])):
   err=abs(v/N-p0);worst=max(worst,err)
   if err>bound:errors.append([idx,j,err])
  rows=pred.empirical_counts(k,lang)
  for s,counts in zip(pred.sources[lang],rows):
   S=[codec(k,pt) for pt in s['pt']];assert counts==return_counts(S);assert [codec(k,x,physical=True) for x in S]==s['pt'];physical+=1027
  if (idx+1)%8==0:print('predictor controls',idx+1,flush=True)
 assert not errors
 save('PREDICTOR_CONTROLS.json',{'status':'DONE','keys':64,'physical_characters':physical,'empirical_sources_checked':256,'streams_per_key':N,'laws':2,'lags':32,'familywise_alpha':alpha,'Hoeffding_bound':bound,'worst_error':worst,'failures':errors,'key_draw_seconds':sec/64,'seconds_per_key':{k:v/64 for k,v in timings.items()}})
 save('generated/predictor_check_values.json',predrows)
 pins={name:hashlib.sha256((D/name).read_bytes()).hexdigest() for name in ['THEORY.md','predict754.py','theory754.cpp','CALIBRATION.json','reduce754.py','factory754.cjs']}
 save('PREDICTOR_FREEZE.json',{'status':'FROZEN_BEFORE_STAGE2','pins':pins,'choice':'max pooled Spearman; Fisher-z mean across languages; ties P_A','posthoc':['idea','1/64 depth','.30 target','two predictors'],'P_E':'mean of four calibration E8 values; drop undefined only','P_A':'exact iid independent and shared tail laws; source-only mixture approximation'})
 clock('stage1_checkpoint')
if __name__=='__main__':stage1()
