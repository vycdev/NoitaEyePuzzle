from common872 import *
from reduce872 import *

def rows(stage,kind):return [json.loads(x)for x in(G/(stage+'_'+kind)/'rows.jsonl').open()]
def distance(g):return sum(max(a-x,0,x-b)**2 for x,(a,b)in zip(g,read(D/'PROTOCOL.json')['region']))
def select():
 clock('pilot_selection_before');C=rows('pilot','C');S=rows('pilot','S');P=read(D/'PROTOCOL.json');ct=tables(C);st=tables(S);eligible=[];cs=[];ss=[]
 for j,spec in enumerate(P['C2']):
  gs=[ct['groups'][f'C{j}_I_ARC/'+lang]for lang in ['en','fi']];drops=read(D/'PILOT_C_RUN.json')['rejects'].get(str(j),0)/128;no_text=drops>.02 or any(g['mean']['admission_rejection']>.02 for g in gs)
  if not no_text:eligible.append(j)
  cs.append(dict(index=j,spec=spec,no_text=no_text,source_packet_rejection=drops,max_language_admission_rejection=max(g['mean']['admission_rejection']for g in gs),distance=sum(distance(g['mean_gaps'])for g in gs),language_cost_bpc={lang:ct['groups'][f'C{j}_I_ARC/'+lang]['mean']['language_cost']for lang in ['en','fi']}))
 for j,spec in enumerate(P['S2']):ss.append(dict(index=j,spec=spec,distance=distance(st['groups'][f'S{j}/all']['mean_gaps'])))
 chosen=min([x for x in cs if not x['no_text']]or cs,key=lambda x:(x['distance'],x['index']))['index'];walk=min(ss,key=lambda x:(x['distance'],x['index']))['index']
 out=dict(C2=chosen,S2=walk,eligible=eligible,C2_menu=cs,S2_menu=ss,protocol_sha256=sha(D/'PROTOCOL.json'),pilot_source_label=source_label(C,chosen,eligible,read(D/'STAGE1.json')),pilot_walk_label=walk_label(S,walk))
 write(D/'SELECTION.json',out);checkpoint('pilot_selection_complete',C2=chosen,S2=walk,eligible=eligible);return out

def power():
 clock('pilot_power_before');selection=read(D/'SELECTION.json');C=rows('pilot','C');S=rows('pilot','S');j=selection['C2'];k=selection['S2'];eligible=selection['eligible'];rng=np.random.default_rng(seed('whole-rule-power'));N=1024;B=256
 # Preserve paired trial vectors, alphabet strata, all six source laws and each
 # walk's reference. The actual first-match labels are evaluated below.
 def matrix(arm,field,rs=C):return np.asarray([r[field]for r in sorted([r for r in rs if r['arm']==arm],key=lambda r:r['trial'])])
 gaps=matrix(f'C{j}_I_ARC','gap_counts');basegap=matrix('SB3L_I_ARC','gap_counts');cm=matrix(f'C{j}_I_ARC','CMm5');bcm=matrix('SB3L_I_ARC','CMm5');late=matrix(f'C{j}_I_ARC','LATE5');blate=matrix('SB3L_I_ARC','LATE5');nullate=matrix(f'C{j}_I_ARC_NULL','LATE5');ws={x:matrix(f'C{x}_I_ARC','W')for x in eligible}
 wg=matrix(f'S{k}','gap_counts',S);s2=matrix(f'S{k}','S2',S);cl=matrix(f'S{k}','closures',S);occ=matrix(f'S{k}','occupancy',S)
 stage1=[json.loads(s)['row']for s in(G/'stage1_packets.jsonl').open()];corr={A:np.asarray([r['alignment_correction']for r in stage1 if r['A']==A])for A in [27,30]};required={A:31-1000*(4*A-83)/A**2 for A in [27,30]}
 source_counts=collections.Counter();walk_counts=collections.Counter()
 def pval(x,y,d=1):
  z=d*(x.astype(float)-y.astype(float));w=int(sum(z>0));l=int(sum(z<0));return float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.
 for _ in range(B):
  ix=np.empty(N,int);ix[::2]=2*rng.integers(0,64,N//2);ix[1::2]=2*rng.integers(0,64,N//2)+1
  means=gaps[ix].mean(axis=0);inside=region(means);keep=cm[ix].mean()>=.5*bcm[ix].mean()and late[ix].mean()>=.5*blate[ix].mean()
  align=all(float(rng.choice(corr[A],128,replace=True).mean())>required[A]for A in [27,30]);above=all(float(ws[x][ix[offset::2]].mean())>31 for x in eligible for offset in [0,1])
  if not eligible:label='NO_TEXT'
  elif inside and pval(gaps[ix,0],basegap[ix,0],-1)<.002 and pval(gaps[ix,2],basegap[ix,2])<.002 and keep and pval(late[ix[:512]],nullate[ix[:512]])<.002:label='SOURCE_JOINS'
  elif inside and not keep:label='SOURCE_COSTS_LATE'
  elif above and align:label='SOURCE_CANNOT'
  else:label='SOURCE_MIXED'
  source_counts[label]+=1
  wx=rng.integers(0,128,N);counts=occ[wx].sum(axis=0);expected=counts.sum()/83;chi=float(((counts-expected)**2/expected).sum());flat=min(counts)>0 and max(counts)/min(counts)<=1.25 and chi2.sf(chi,82)>=.002
  fit=region(wg[wx].mean(axis=0))and np.median(s2[wx])>=45 and cl[wx].mean()>=55 and flat;walk_counts['WALK_FITS'if fit else'WALK_MISSES']+=1
 sp=source_counts[selection['pilot_source_label']]/B;wp=walk_counts[selection['pilot_walk_label']]/B
 out=dict(planned_n=N,null_n=512,replications=B,source_label_probabilities={a:n/B for a,n in source_counts.items()},walk_label_probabilities={a:n/B for a,n in walk_counts.items()},pilot_source_label=selection['pilot_source_label'],pilot_walk_label=selection['pilot_walk_label'],source_power=sp,walk_power=wp,pass_power=sp>=.8 and wp>=.8,scope='Whole first-match rule plug-in power from paired measured pilot rates; no lower confidence-bound power guarantee. All-zero corner rates retain exact binomial intervals and are not proof of impossibility. Nuisance rejection eligibility held at measured pilot classification. SOURCE_CANNOT main only re-confirms selected strength; others retain pilot evidence.')
 write(D/'POWER.json',out);checkpoint('stage3_complete',source_power=sp,walk_power=wp,proceed=out['pass_power']);return out

if __name__=='__main__':select();power()
