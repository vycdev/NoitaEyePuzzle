#!/usr/bin/env python3
"""Post-seal historical comparison; frozen main measurements never modified."""
import csv,json,math,statistics,sys,itertools
from fractions import Fraction
from pathlib import Path
from pipeline284 import compare,value,ARMS,REFS,MREF
from structure284 import SPECIAL

R=Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029');O=Path(__file__).resolve().parent

def ret(S,drop=False):
 c=[0]*64;o=[0]*64;runs=[]
 for i,j in itertools.combinations(range(9),2):
  if drop and (i,j)==(0,1):continue
  a,b=S[i],S[j];n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n:continue
  bits=[]
  for k in range(1,65):
   if d+k<n:o[k-1]+=1;eq=a[d+k]==b[d+k];c[k-1]+=eq;bits.append(eq)
  runs.extend(len(list(g)) for v,g in itertools.groupby(bits) if v)
 edges=((0,4),(4,8),(8,16),(16,32),(32,64));C=[sum(c[x:y]) for x,y in edges];O=[sum(o[x:y]) for x,y in edges];s=sum(C[:4]);W=[O[0]*14/31,*O[1:4]]
 D=max(0,132*sum(v/s*math.log((v/s)/(w/sum(W))) for v,w in zip(C,W) if v)) if s else 1e6
 if s and all(O[:4]):
  x=[2.5,6.5,12.5,24.5];y=[math.log((C[i]+.5)/O[i]) for i in range(4)];xm=sum(a*b for a,b in zip(x,O))/sum(O[:4]);ym=sum(a*b for a,b in zip(y,O))/sum(O[:4]);slope=sum(w*(a-xm)*(b-ym) for a,b,w in zip(x,y,O))/sum(w*(a-xm)**2 for a,w in zip(x,O));near=sum(C[1:3])/sum(O[1:3]);late=C[3]/O[3]/near if near else None;plateau=sum(C[1:4])/sum(O[1:4]);early=C[0]/O[0]/plateau if plateau else None;ratio=early/late if early is not None and late else ('+inf' if early and late==0 else None);marg=[C[0]/s,C[3]/s,slope,ratio]
 else:marg=[None]*4
 return dict(S2=s,E8=sum(C[:2])/s if s else None,lag_counts=c,opportunities=o,bins=C,bin_opportunities=O,D66=D,F_early=marg[0],F_late=marg[1],log_rate_slope=marg[2],R_early_over_R_flat=marg[3],Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=sum(x for x in runs if x>=2)/sum(runs) if runs else None,run13=any(x>=13 for x in runs),returns64=sum(c))

def packet_score(q,d):
 H=d['passages'];g=d['structure'];S=q['S'];a={k:value(v) for k,v in d['scalar'].items()};a.update({k:q[k] for k in ('id','trial','control','stage','language','book')});a.update(ret(S));a['dropped']=ret(S,True)
 a.update(doubles=d['doubles'],passages=len(H),extras=g['extras'],max_offsets=g['offsets'],closures=g['closures']['count'],closure_status=g['closures']['status'],noncommuting=g['noncommuting'],triangle_agreements=g['triangle_agreements'],triangle_failures=g['triangle_failures'])
 a['hits']={k:a[k]>=n and not(k=='closures' and a['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and a['triangle_failures']) for k,n in zip(('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'),(18,13,4,69,119,25))};a['joint']=all(a['hits'].values());a['corner']=a['b']>=110.904 and a['S2']<=66;a['triple']=a['corner'] and a['C6']>=32.5091324;a['onset_corner']=a['triple'] and a['E8'] is not None and a['E8']<=.227;a['onset_exact']=a['triple'] and a['E8'] is not None and a['E8']<=15/66;a['E8_fraction']=[sum(a['lag_counts'][:8]),a['S2']]
 return a

def direct_label_failures(H):
 result=0
 for h,k in itertools.combinations(H,2):
  if (h['i'],h['j'],h['x'],h['y'],h['n']) in SPECIAL and (k['i'],k['j'],k['x'],k['y'],k['n']) in SPECIAL:continue
  a,b=dict(h['map']),dict(k['map'])
  for x in set(a)&set(b):
   if a[x] in b and b[x] in a and b[a[x]]!=a[b[x]]:result+=1
 return result

def histhit(h,S):
 i,j,x,y,n=(h[k] for k in ('i','j','x','y','n'));return {'i':i,'j':j,'start':x,'end':x+n,'other_start':y,'other_end':y+n,'offset':y-x,'length':n,'strength':n-len(h['map']),'distinct':len(h['map']),'literal_equalities':sum(S[i][x+t]==S[j][y+t] for t in range(n)),'arrows':h['map']}

def values(S):
 rows=[];hr=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  end=min(n,d+33);ds=[t-d for t in range(d+1,end) if a[t]==b[t]];rows.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(ds),distances=ds))
  end2=min(n,d+25);hr.append(dict(i=i,j=j,divergence=d,start=d,end=end2,count=sum(a[t]==b[t] for t in range(d,end2))))
 lag=ret(S);drop=ret(S,True)
 return dict(S2=lag['S2'],drop_E1W1=drop['S2'],historical25=sum(x['count'] for x in hr),opportunities25=sum(x['end']-x['start'] for x in hr),rows=rows,historical_rows=hr,opportunities32=sum(x['end']-x['start'] for x in rows),drop_opportunities32=sum(x['end']-x['start'] for x in rows[1:]))

def run():
 qs=[json.loads(x) for x in (R/'generated/screen_packets.jsonl').open()]; ds=[json.loads(x)['measurement'] for x in (O/'generated/main_measurements.jsonl').open()];old=[json.loads(x) for x in (R/'generated/screen_scores.jsonl').open()];assert len(qs)==len(ds)==len(old)==80
 rebuilt=[];diff=[];diag=[]
 for q,d,z in zip(qs,ds,old):
  assert (q['trial'],q['id'])==(d['trial'],d['id'])==(z['trial'],z['id'])
  s=packet_score(q,d);rebuilt.append(s);diff.extend(compare(s,z,f"packet/{q['id']}/{q['trial']}"))
  H=[histhit(h,q['S']) for h in d['passages']];sortkey=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length'])
  diff.extend(compare(sorted(H,key=sortkey),sorted(q['H'],key=sortkey),f"H/{q['id']}/{q['trial']}"))
  v=values(q['S']);v['b']=s['b'];v['C6']=s['C6'];diff.extend(compare(v,q['values'],f"values/{q['id']}/{q['trial']}"))
  nc=direct_label_failures(d['passages']);diag.append({'id':q['id'],'trial':q['trial'],'frozen_pair_count':s['noncommuting'],'postseal_label_count':nc,'historical':z['noncommuting'],'matches':nc==z['noncommuting']})
 (O/'generated/postseal_rebuilt_scores.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,allow_nan=False)+'\n' for x in rebuilt))
 (O/'generated/packet_differences.json').write_text(json.dumps(diff,indent=2)+'\n');(O/'NONCOMMUTATION_DIAGNOSTIC.json').write_text(json.dumps({'method':'post-seal count each jointly defined source label with disagreeing compositions; original frozen result counted each disagreeing map pair once','cases':diag},indent=2)+'\n')
 print('packet differences',len(diff),'failures',sum(x.get('failure') is True or isinstance(x.get('failure'),str) for x in diff),'noncomm diagnostic matches',sum(x['matches'] for x in diag),'of',len(diag))
if __name__=='__main__':run()
