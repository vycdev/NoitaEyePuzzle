"""Stage5: exposed one-letter-step descriptive experiment, zero weight."""
from base775 import *
from stages775 import keys775
from scipy.stats import beta
MACHINES=['K0','R_6_3','TWIN41_R6C3']
CONDITIONS=['insert1','replace3','replace4']
def first_hold(x,y):
 assert len(x)==len(y)
 for h in range(len(x)-23):
  forward={};backward={};literal=0;ok=True
  for a,b in zip(x[h:],y[h:]):
   if(a in forward and forward[a]!=b)or(b in backward and backward[b]!=a):ok=False;break
   forward[a]=b;backward[b]=a;literal+=a==b
  if ok and len(x)-h-len(forward)>=3 and 4*literal<=len(x)-h:return h
 return None
def protocol():
 z=dict(classification='DESCRIPTIVE',weight=0,namespace=775500000,n_per_machine_per_condition=1024,languages='512EN/512FI; trial keys and books shared across machines and conditions',source='Fresh BACK3X w2 source, A=body4 length136. C=body0[:32]+A[32:], so third body is aligned to A for32clocks before the step. B shares A up to64.',conditions=dict(insert1='insert one nonidentical uniform letter at64 into B. Compare A/C at64 and B at65, target offset+1.',replace3='replace B[64:67] by independently uniform different letters, no insertion. Compare all at64.',replace4='replace B[64:68] by independently uniform different letters, no insertion. Compare all at64.'),first_hold='Smallest h from the declared step origin for which the entire remaining aligned suffix (at least24) is a partial bijection, with n-distinct>=3 and literal<=n/4. These are the pinned detector consistency/richness/literal criteria at the fixed alignment; no offset search or new detector dial.',event='A/C first holds at0 and A/B first holds at3. B/C also reported; orientation is fixed before draws.',ratios='Every pair of machine event frequencies, separate conditions. Exact95 CP rates; conservative exact marginal97.5% CP ratio envelope with simultaneous coverage at least95%. A zero denominator is a bound. INDEL_SEPARATES if a directional ratio>=10 and its lower bound>3; otherwise INDEL_WEAK.',posthoc='One Eye event, exposed and picked after looking. Layout is an explicit task interpretation, not a hidden historical869 implementation.',no_Eye_fit=True)
 save('INDEL_PROTOCOL.json',z);return z
def run(slot):
 clock('stage5_before',slot=slot);assert(D/'MAIN_TABLES.json').exists(),'Stage5 only after main';native();protocol();folder=G/'indel'/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True);indices=list(range(slot,1152,2));kk=keys775([dict(trial=775500000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in indices],folder/'keys');counts=collections.defaultdict(collections.Counter);hashes=[];accepted=0;dropped=[]
 with(folder/'rows.jsonl').open('x')as fp:
  for z,i in enumerate(indices):
   if accepted==512:break
   t=775500000+i;s=source(t,i,'R63_BX');bad=global_no24(s['pt'])
   if bad:dropped.append(dict(trial=t,index=i,runs=bad));continue
   accepted+=1;A=s['pt'][4];Cbody=s['pt'][0][:32]+A[32:];assert len(A)==136 and len(Cbody)==136;rng=np.random.default_rng(int(digest([775500000,'indel',t])[:16],16));insert=(A[64]+int(rng.integers(1,s['A'])))%s['A'];variants={'insert1':A[:64]+[insert]+A[64:]}
   for r in [3,4]:
    b=A[:]
    for j in range(64,64+r):b[j]=(A[j]+int(rng.integers(1,s['A'])))%s['A']
    variants['replace'+str(r)]=b
   for machine in MACHINES:
    k=ODD.make_key(machine,kk[t]['keys']['R_6_3'],t)if machine=='TWIN41_R6C3'else kk[t]['keys'][machine];ca=W.codec(k,A);cc=W.codec(k,Cbody)
    for condition,Bbody in variants.items():
     cb=W.codec(k,Bbody);offset=1 if condition=='insert1'else 0;xa=ca[64:];xb=cb[64+offset:];xc=cc[64:];assert len(xa)==len(xb)==len(xc)
     hAC=first_hold(xa,xc);hAB=first_hold(xa,xb);hBC=first_hold(xb,xc);event=hAC==0 and hAB==3
     r=dict(trial=t,index=i,language=s['language'],book=s['book'],source_hash=s['source_hash'],machine=machine,condition=condition,first_AC=hAC,first_AB=hAB,first_BC=hBC,pattern=event,cipher_hash=digest([ca,cb,cc]));fp.write(canon(r)+'\n');counts[machine,condition]['n']+=1;counts[machine,condition]['pattern']+=event
     for pt,ct in [(A,ca),(Bbody,cb),(Cbody,cc)]:ODD.independent(k,pt,ct)if machine=='TWIN41_R6C3'else B.Q759.independent_physical(k,pt,ct)
   if(z+1)%64==0:fp.flush();clock('stage5_progress',slot=slot,trials=z+1)
 assert accepted==512;save('TIMING.json',dict(trials=512,dropped=dropped,counts={str(k):dict(v)for k,v in counts.items()}),folder);clock('stage5_worker_complete',slot=slot);return dict(trials=512)
def ratio(ka,na,kb,nb):
 a=[float(beta.ppf(.0125,ka,na-ka+1))if ka else 0.,float(beta.ppf(.9875,ka+1,na-ka))if ka<na else 1.];b=[float(beta.ppf(.0125,kb,nb-kb+1))if kb else 0.,float(beta.ppf(.9875,kb+1,nb-kb))if kb<nb else 1.]
 point=(ka/na)/(kb/nb)if kb else None;lo=a[0]/b[1]if b[1]else None;hi=a[1]/b[0]if b[0]else None
 return dict(point=point,infinite_point=bool(ka and not kb),conservative_exact95=[lo,hi],infinite_upper=hi is None,passes=(point is None and ka>0 or point is not None and point>=10)and lo is not None and lo>3)
def indel_label(ratios):return'INDEL_SEPARATES'if any(r['passes']for r in ratios.values())else'INDEL_WEAK'
def finish():
 clock('stage5_reduce_before');rr=[r for slot in range(2)for r in rows(G/'indel'/('part'+str(slot))/'rows.jsonl')];assert len(rr)==9216;groups={};ratios={}
 for condition in CONDITIONS:
  for machine in MACHINES:
   vv=[r for r in rr if r['condition']==condition and r['machine']==machine];assert len(vv)==1024;groups[condition+'/'+machine]=dict(n=1024,pattern=event([r['pattern']for r in vv]),first_hold={pair:dict(collections.Counter('NONE'if r['first_'+pair]is None else str(r['first_'+pair])for r in vv))for pair in ['AC','AB','BC']},language={lang:event([r['pattern']for r in vv if r['language']==lang])for lang in ['en','fi']})
  for a,b in itertools.permutations(MACHINES,2):
   ea=groups[condition+'/'+a]['pattern'];eb=groups[condition+'/'+b]['pattern'];ratios[condition+'/'+a+':'+b]=ratio(ea['count'],ea['n'],eb['count'],eb['n'])
 label=indel_label(ratios);save('INDEL_TABLES.json',dict(classification='DESCRIPTIVE',weight=0,label=label,groups=groups,ratios=ratios,posthoc='One exposed Eye event; conditional source/key comparison only. No primary label or score effect.'));checkpoint('stage5',label=label);return dict(label=label)
