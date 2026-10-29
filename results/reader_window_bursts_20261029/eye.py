"""Frozen count-only Eye finalizer. Raw input is opened only by main()."""
from common import *
import itertools,math
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIRS=[{'i':i,'j':j,'opening':p,'pair':NAMES[i]+'/'+NAMES[j]} for (i,j),p in zip(itertools.combinations(range(9),2),PREFIX) if p in (5,9,20,24)]
def burst_lengths(mask,opening):
 out=[];t=opening
 while t<len(mask):
  if mask[t]:t+=1;continue
  j=t
  while j<len(mask) and not mask[j]:j+=1
  if t>0 and mask[t-1] and j<len(mask) and mask[j]:out.append(j-t)
  t=j
 return out

def likelihood(bursts,spectra):
 logs={r:sum(math.log(spectra[r]['probabilities'][min(b,25)-1]) for b in bursts) for r in ('LF4','LF3','K0')}
 ratios={r:{s:math.exp(max(-700,min(700,logs[r]-logs[s]))) for s in logs if s!=r} for r in logs}
 order=sorted(logs,key=lambda r:(-logs[r],r));best=order[0];margin=math.exp(min(700,logs[best]-logs[order[1]]))
 return {'log_composite_likelihood':logs,'likelihood_ratios':ratios,'best':best,'best_vs_next':margin,'fingerprint_threshold_met':margin>=20}

def counts(S,spectra,pairs=PAIRS):
 rows=[];pooled=[]
 for p in pairs:
  i,j,o=p['i'],p['j'],p['opening'];mask=[a==b for a,b in zip(S[i],S[j])]
  assert all(mask[:o]) and not mask[o]
  later=[t for t in range(o,len(mask)) if mask[t]];end=max(later)+1 if later else o
  assert not any(mask[end:])
  # Include the final opening equality as a left-flank anchor; exclude all
  # terminal unequal ticks, including the first all-later-unequal tick.
  bs=burst_lengths(mask[:end],o);pooled+=bs
  rows.append({**p,'aligned_length':len(mask),'window_start_one_based':o+1,'last_included_one_based':end,'first_all_later_unequal_one_based':end+1 if end<len(mask) else None,'postopening_window_length':end-o,'postopening_mask':''.join('=' if v else '!' for v in mask[o:end]),'burst_lengths':bs,**likelihood(bs,spectra)})
 return {'pairs':rows,'total_bursts':len(pooled),'burst_lengths':pooled,'aggregate':likelihood(pooled,spectra),'scope':'One count-only read, common reset c0 excluded; raw label values not retained here. Truncation is after the last aligned equality, or the opening if there is no return. Spectra were frozen using main k1–k4 counts, equal pair counts per k; no source/edit weight fitting. Products across bursts and overlapping message pairs are descriptive composite likelihoods, not calibrated Bayes factors or independent evidence.'}

def rehearse(spectra):
 # The actual finalizer on complete serialized synthetic pilot output.
 row=json.loads((GEN/'pilot.jsonl').read_text().splitlines()[0]);mask='='*24+'!'*4+'='*4+'!'*4+'='*13+'!'*5
 a=list(range(len(mask)));b=[v if mask[t]=='=' else 1000+v for t,v in enumerate(a)]
 p=[{'i':0,'j':1,'opening':24,'pair':'synthetic'}]
 z=counts([a,b],spectra,p);z2=counts(json.loads(json.dumps([a,b])),json.loads(json.dumps(spectra)),p)
 assert z==z2 and z['burst_lengths']==[4,4] and z['pairs'][0]['last_included_one_based']==49
 # A deliberately broken mask changes the real finalizer's spectrum.
 bb=b[:];bb[40]+=999;w=counts([a,bb],spectra,p);assert w['burst_lengths']==[4,4,1]
 return {'status':'PASS','json_roundtrip':True,'real_eye_finalizer':True,'planted_bursts':z['burst_lengths'],'broken_bursts':w['burst_lengths'],'pilot_row_loaded':{'reader':row['reader'],'cell':row['cell'],'trial':row['trial']}}

def main():
 clock('4 before sealed Eye read');protocol=read('PROTOCOL.json');seal=read('SEAL.json');
 for p in seal['files']:
  q=pin(ROOT/p['path']);assert q==p,('changed frozen file',p['path'])
 assert read('MAIN.json')['rows']==protocol['main']['pairs_per_cell']*21
 target=ROOT/'data/derived/messages.json'
 # Read once, hash in memory, and make only predeclared aligned counts.
 raw=target.read_bytes();data=json.loads(raw)['messages'];S=[data[n]['values'][1:] for n in NAMES]
 assert list(map(len,S))==LENGTHS
 z=counts(S,read('MAIN.json')['eye_spectrum']);z['input']={'path':'data/derived/messages.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()};z['protocol_sha256']=pin(OUT/'PROTOCOL.json')['sha256']
 save('EYE.json',z);clock('4 Eye checkpoint');print(json.dumps({'pairs':len(z['pairs']),'bursts':z['total_bursts'],'aggregate':z['aggregate']}))
if __name__=='__main__':main()
