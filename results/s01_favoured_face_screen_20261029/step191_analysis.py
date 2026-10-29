"""Step191 frozen paired reporting and independent audits; synthetic packets only."""
import collections,hashlib,json,math,random
from pathlib import Path
from scipy.stats import beta,binomtest
from step191 import C,GEN,OUT,save,score,execute,balanced,now

def interval(rows,key):
 v=[x[key] for x in rows if x[key] is not None];return [C.quantile(v,.025),C.quantile(v,.975)] if v else None
def cp(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def flags(x):return {'corner':x['b']>=110.904109589 and x['S2']<=66,'triple':x['b']>=110.904109589 and x['S2']<=66 and x['C6']>=32.5091324,'onset':x['b']>=110.904109589 and x['S2']<=66 and x['C6']>=32.5091324 and x['E8'] is not None and x['E8']<=.227,'onset_exact':x['b']>=110.904109589 and x['S2']<=66 and x['C6']>=32.5091324 and x['E8'] is not None and x['E8']<=15/66}
def recount(p,q):
 S=p['S'];n=0;counts=[0]*83;vectors=[]
 for i,body in enumerate(S):
  row=[0]*83
  for x in body[C.OPEN[i]:]:row[x]+=1;counts[x]+=1;n+=1
  vectors.append(row)
 b=sum((x-n/83)**2/(n/83) for x in counts)
 within=83/n*sum((v-sum(row)/83)**2 for row in vectors for v in row)
 assert abs(b-q['b'])<1e-9 and abs((b-within)-q['C6'])<1e-9
 total=0
 for i in range(9):
  for j in range(i+1,9):
   d=next((t for t,(x,y) in enumerate(zip(S[i],S[j])) if x!=y),min(len(S[i]),len(S[j])))
   if d and d<min(len(S[i]),len(S[j])):total+=sum(S[i][t]==S[j][t] for t in range(d+1,min(d+33,len(S[i]),len(S[j]))))
 assert total==q['S2'];return True

def bootstrap(base,new,reps=9999):
 r=random.Random(191000000); groups={lang:[i for i,x in enumerate(base) if x['language']==lang] for lang in ['en','fi']}; result={k:[] for k in ['b','C6','S2','corner','triple','onset']}
 for _ in range(reps):
  indices=[r.choice(g) for g in groups.values() for i in g]
  for key in result:
   if key in ['corner','triple','onset']:v=[int(flags(new[i])[key])-int(flags(base[i])[key]) for i in indices]
   else:v=[new[i][key]-base[i][key] for i in indices]
   result[key].append(sum(v)/len(v))
 return {k:interval([{k:v} for v in values],k) for k,values in result.items()}
def valid(S,H):
 if any(a==b for body in S for a,b in zip(body,body[1:])):return False
 for h in H:
  a=S[h['i']][h['start']:h['end']];b=S[h['j']][h['other_start']:h['other_end']];f={};g={}
  for x,y in zip(a,b):
   if (x in f and f[x]!=y) or (y in g and g[y]!=x):return False
   f[x]=y;g[y]=x
 return True
def control(p):
 r=random.Random(191000000+p['trial']);S=[x[:] for x in p['S']];free=sum(len(s)-C.OPEN[i]-1 for i,s in enumerate(S));accepted=0
 for _ in range(12000):
  i=r.randrange(9);lo=C.OPEN[i]+1;a=r.randrange(lo,len(S[i]));b=r.randrange(lo,len(S[i]));
  if S[i][a]==S[i][b]:continue
  S[i][a],S[i][b]=S[i][b],S[i][a]
  if valid(S,p['H']):accepted+=1
  else:S[i][a],S[i][b]=S[i][b],S[i][a]
 changed=sum(a!=b for x,y in zip(S,p['S']) for a,b in zip(x,y));assert valid(S,p['H']);assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(S,p['S']));assert all(x[:C.OPEN[i]+1]==p['S'][i][:C.OPEN[i]+1] for i,x in enumerate(S))
 return {'trial':p['trial'],'free_positions':free,'changed_positions':changed,'accepted_swaps':accepted,'status':'FEASIBLE' if changed else 'NO_CHANGE_FOUND','attempts':12000}
def summarize(base,new,pack):
 summary=C.summarize(new);ff={k:sum(flags(x)[k] for x in new) for k in flags(new[0])};n=len(new)
 return {'n':n,'card':summary,'S2':interval(new,'S2'),'E8':interval(new,'E8'),'P8':interval(new,'P8'),'C6':interval(new,'C6'),'within':interval(new,'within'),'counts':{k:{'count':v,'exact95':cp(v,n)} for k,v in ff.items()},'languages':dict(collections.Counter(x['language'] for x in new)), 'lag_bins':[{'hits':sum(x['bins'][i] for x in new),'opportunities':sum(x['opportunities'][i] for x in new)} for i in range(5)],'paired_bootstrap95':bootstrap(base,new),'occupancy':sum(sum(s['fav'] for s in p['stats']) for p in pack)/sum(sum(s['granted']+s['denied'] for s in p['stats']) for p in pack),'grants':{k:sum(sum(s[k] for s in p['stats']) for p in pack) for k in ['granted','denied','expired','wraps','F_crossings','prev_excluded','space']}}
def main():
 now('main_before');ts=balanced(191100000,128);ps=execute('main',[{'trial':t,'bias':b} for t in ts for b in [False,True]]);rs=[score(p) for p in ps];(GEN/'main_scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rs));base,new=rs[::2],rs[1::2];report=summarize(base,new,ps[1::2]);report['candidate']=report['card']['pass'] and report['S2'][0]<=66<=report['S2'][1] and report['E8'][0]<=.227<=report['E8'][1] and report['counts']['onset']['count']>=6
 save('MAIN.json',report);now('main_after');now('validation_before');assert all(recount(p,s) for p,s in zip(ps[:16],rs[:16]));replay=execute('main_replay',[{'trial':t,'bias':b} for t in ts[:4] for b in [False,True]]);assert replay==ps[:8];controls=[control(p) for p in ps[::2][:8]];save('VALIDATION.json',{'independent_recounts':16,'independent_list_decodes':256,'entire_pair_replays':4,'controls':controls});now('validation_after')
if __name__=='__main__':main()
