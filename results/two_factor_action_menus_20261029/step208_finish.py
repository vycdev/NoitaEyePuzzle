import json, pathlib, statistics, hashlib, sys, collections
R=pathlib.Path('results/two_factor_action_menus_20261029'); G=R/'generated'
def auc(y,s):
 p=[v for v,z in zip(s,y) if z]; n=[v for v,z in zip(s,y) if not z]
 if not p or not n:return None
 return sum((x>z)+0.5*(x==z) for x in p for z in n)/(len(p)*len(n))
def ba(y,s):
 p=sum(y);n=len(y)-p
 if not p or not n:return None
 return .5*(sum(z and v>=.5 for z,v in zip(y,s))/p+sum((not z) and v<.5 for z,v in zip(y,s))/n)
def parse(path):
 it=iter(map(int,path.read_text().split()));n=next(it);a=next(it)
 def arr(k):return [next(it) for _ in range(k)]
 deck=arr(83);base=arr(83);read=arr(n);acts=[arr(83) for _ in range(n)];factors=[[arr(2) for _ in range(16)] for _ in range(n)];pt=[];orig=[]
 for _ in range(9):
  l=next(it);pt.append(arr(l))
 for _ in range(9):
  l=next(it);orig.append(arr(l))
 try:next(it);raise ValueError('trailing input')
 except StopIteration:pass
 return dict(n=n,a=a,base=base,deck=deck,read=read,acts=acts,factors=factors,pt=pt,orig=orig)
def action(q,p,s):
 u=q['base'][:]
 for x,y in [p,s]+q['factors'][q['a']][2:]:u[x],u[y]=u[y],u[x]
 return u
def scatter(q,p,s):
 a=q['a'];u=action(q,p,s);acts=q['acts'][:];acts[a]=u; inv=[]
 for ac in acts:
  z=[0]*83
  for i,v in enumerate(ac):z[v]=i
  inv.append(z)
 out=[]
 for msg in q['pt']:
  d=q['deck'][:];c=[]
  for z in msg:
   c.append(d[q['read'][z]]);nd=[0]*83
   for i in range(83):nd[inv[z][i]]=d[i]
   d=nd
  out.append(c)
 return u,out
def observe(q,out):
 ret=''
 for i in range(9):
  for j in range(i+1,9):
   lim=min(len(q['pt'][i]),len(q['pt'][j]));t=next((k for k in range(lim) if q['pt'][i][k]!=q['pt'][j][k]),lim)
   ret+=''.join(str(int(out[i][t+l]==out[j][t+l])) if t+l<lim else '-' for l in range(1,33))
 return ret
def validate(q,r,target):
 p=r[:2];s=r[2:4];u,c=scatter(q,p,s)
 if not all(u[x]!=q['read'][q['a']] for x in q['read']):raise ValueError('illegal transcript')
 if observe(q,c)!=r[8] or int(c==q['orig'])!=r[7]:raise ValueError('corrupt transcript or return')
 return {'factors':[list(p),list(s)]+q['factors'][q['a']][2:],'action':u,'full_C':r[7], 'train_R':r[8][:864]==target[:864], 'all_R':r[8]==target}
def finish(q,path):
 rows=[]
 with open(path) as f:
  tag,target=next(f).split();assert tag=='TARGET'
  for line in f:
   x=line.split();r=tuple(map(int,x[:8]))+(x[8],);assert len(r[8])==1152 and all((c=='-')==(d=='-') for c,d in zip(r[8],target));rows.append(r)
 op=tuple(sorted(q['factors'][q['a']][0]));oq=tuple(sorted(q['factors'][q['a']][1]));original=action(q,op,oq)
 train=[r for r in rows if r[8][:864]==target[:864]]; allr=[r for r in rows if r[8]==target];full=[r for r in rows if r[7]]
 test=[i for i in range(864,1152) if target[i]!='-'];y=[int(target[i]) for i in test]; votes=[sum(int(r[8][i]) for r in train)/len(train) for i in test]
 individual=[ba(y,[int(r[8][i]) for i in test]) for r in train]; individual=[v for v in individual if v is not None]
 rates=[([int(target[k*32+l]) for k in range(27) if target[k*32+l]!='-']) for l in range(32)];rates=[sum(v)/len(v) if v else None for v in rates]; valid=[i for i in test if rates[i%32] is not None]
 joint=lambda r:not r[5] and not r[6]
 isorig=lambda r:action(q,r[:2],r[2:4])==original
 first=lambda rs:next((r for r in rs if not isorig(r)),None)
 controls={'original':next(r for r in rows if isorig(r)), 'first_train_nonmatch':next((r for r in rows if r[8][:864]!=target[:864]),None)}
 for category,pred in [('all',lambda r:True),('joint',joint),('one_factor',lambda r:not joint(r))]:
  for name,rs in [('train',train),('all_R',allr),('full_C',full)]:controls[category+'_'+name]=first([r for r in rs if pred(r)])
 witnesses={k:(validate(q,r,target) if r else None) for k,r in controls.items()}
 for r in full:validate(q,r,target)
 for k,r in controls.items():
  if r:witnesses[k]['heldout_ba']=ba(y,[int(r[8][i]) for i in test]);witnesses[k]['recipe']=list(r[:4]);witnesses[k]['multiplicity']=r[4]
 def counts(rs):return {'actions':len(rs),'recipes':sum(r[4] for r in rs),'joint_actions':sum(joint(r) for r in rs)}
 # original-factor2 slice may have canonical recipe with another second factor; use action membership reconstructed separately
 pairs=[(x,z) for x in range(83) for z in range(x+1,83)];slice1={tuple(action(q,p,oq)) for p in pairs}
 sl=[r for r in rows if tuple(action(q,r[:2],r[2:4])) in slice1]
 res={'legal':counts(rows),'train':counts(train),'all_R':counts(allr),'full_C':counts(full),'slice1':{'legal':len(sl),'train':sum(r[8][:864]==target[:864] for r in sl),'all_R':sum(r[8]==target for r in sl),'full_C':sum(r in full for r in sl)},'test_n':len(y),'test_positive':sum(y),'vote_auc':auc(y,votes),'vote_ba':ba(y,votes),'individual_ba_min':min(individual) if individual else None,'individual_ba_max':max(individual) if individual else None,'lag_auc':auc([int(target[i]) for i in valid],[rates[i%32] for i in valid]),'lag_test_n':len(valid),'control_ba':witnesses['first_train_nonmatch']['heldout_ba'] if witnesses['first_train_nonmatch'] else None}
 return res,witnesses
if __name__=='__main__':
 i,j=map(int,sys.argv[1:]);src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/supplied_sr_action_ambiguity_20261029/generated')/f'input_{i}_{j}.txt';q=parse(src);r,w=finish(q,G/f'rows_{i}_{j}.txt');(R/f'menu_{i}_{j}.json').write_text(json.dumps(r,indent=2)+'\n');(G/f'witness_{i}_{j}.json').write_text(json.dumps(w,separators=(',',':'))+'\n')
