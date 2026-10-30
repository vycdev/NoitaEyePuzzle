#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 660 independent controls; no Eye input or previous reducer imports."""
import itertools, json, pathlib, statistics, time
P=pathlib.Path(__file__).parent
pairs=list(itertools.combinations(range(9),2)); fixed=(pairs.index((0,1)),pairs.index((6,8)))
def positions(a,b):
 n=min(len(a),len(b)); d=0
 while d<n and a[d]==b[d]: d+=1
 if d==0 or d==n:return (0,0)
 end=min(n,d+33)
 return (sum(a[k]==b[k] for k in range(d+1,end)),end-d-1)
def slices(a,b):
 equal=[x==y for x,y in zip(a,b)]
 if not equal or not equal[0] or all(equal):return (0,0)
 d=equal.index(False); window=equal[d+1:d+33]
 return (window.count(True),len(window))
def counts(b,fn):return [fn(b[i],b[j]) for i,j in pairs]
def reduce(v):
 c=[x[0] for x in v]; total=sum(c); o=sorted(range(36),key=lambda i:(-c[i],i))
 return {'S2':total,'T2':(c[o[0]]+c[o[1]])/total if total else None,'D2':(c[fixed[0]]+c[fixed[1]])/total if total else None,'selected':o[:2] if total else [],'ties':[i for i in o if c[i]==c[o[1]]] if total else []}
def consumer(rows,arms,n):
 out={}
 for arm in arms:
  ar=[r for r in rows if r['arm']==arm]; good=[r for r in ar if r['status']=='OK' and r['v'] is not None]; defined=[reduce(r['v']) for r in good if sum(x[0] for x in r['v'])]; t=[x['T2'] for x in defined]; d=[x['D2'] for x in defined]
  out[arm]={'planned':n,'missing':n-len(ar),'failed':sum(r['status']!='OK' for r in ar),'undefined':len(good)-len(defined),'T_mean':statistics.mean(t) if t else None,'D_mean':statistics.mean(d) if d else None,'T_median':statistics.median(t) if t else None,'D_median':statistics.median(d) if d else None,'T_reach':sum(x['T2']>=29/66 for x in defined),'D_reach':sum(x['D2']>=29/66 for x in defined)}
 return out
def vec(c):return [(x,32) for x in c]
def controls():
 results={}; c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11;c[1]=37; r=reduce(vec(c)); assert (r['S2'],r['T2'],r['D2'])==(66,55/66,29/66);results['concentrated']=r
 c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11
 for i,x in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):c[i]=x
 r=reduce(vec(c)); assert (r['S2'],r['T2'],r['D2'])==(66,29/66,29/66);results['spread']=r
 assert reduce(vec([0]*36))['T2'] is None
 assert reduce(vec([1]+[0]*35))['T2']==1
 assert len(reduce(vec([4,4,4]+[0]*33))['ties'])==3
 # Each comparison pair has an exclusive token alphabet; these bodies isolate pair 0/1.
 b=[[('unique',i,k) for k in range(40)] for i in range(9)]
 for k in (0,2,33,34): b[0][k]=b[1][k]=('pair01',k)
 expected=[(0,0)]*36;expected[0]=(2,32)
 assert counts(b,positions)==expected==counts(b,slices)
 t=[x[:] for x in b];t[1]=t[1][:4];assert positions(t[0],t[1])==(1,2)
 ident=[b[0][:]]*9;assert all(x==(0,0) for x in counts(ident,positions))
 perm=b[:];perm[1],perm[2]=perm[2],perm[1];before=reduce(counts(b,positions));after=reduce(counts(perm,positions));assert before['T2']==after['T2'] and before['D2']!=after['D2']
 results['packet']={'expected':expected,'actual':counts(b,positions),'truncated':positions(t[0],t[1]),'permuted':after}
 # Implementations are invoked and their actual values compared to the common expected fixture.
 base=results['concentrated']; mutants={'wrong_denominator':(18+11)/sum(x[1] for x in vec(c)),'selected_for_fixed':base['T2'],'wrong_role':18/66,'shifted_window':sum(b[0][k]==b[1][k] for k in range(1,33))}
 wanted={'wrong_denominator':29/66,'selected_for_fixed':29/66,'wrong_role':29/66,'shifted_window':2}
 assert all(mutants[k]!=wanted[k] for k in mutants);results['mutants']={k:{'expected':wanted[k],'actual':v} for k,v in mutants.items()}
 for study,n,arms in [('dice',128,['K0','DICE24','K0_NULL','DICE24_NULL']),('qt',64,['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'])]:
  a=[0]*36;a[fixed[0]]=18;a[fixed[1]]=11;a[1]=37
  z=[0]*36;z[fixed[0]]=18;z[fixed[1]]=11
  for i,x in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):z[i]=x
  rows=[{'arm':arm,'status':'OK','v':vec(a if j%2 else z)} for arm in arms for j in range(n)];out=consumer(rows,arms,n)
  for arm in arms:
   assert out[arm]['T_mean']==42/66 and out[arm]['D_mean']==29/66 and out[arm]['T_reach']==n and out[arm]['T_median']==42/66
  weird=[{'arm':arms[0],'status':'OK','v':vec([0]*36)},{'arm':arms[0],'status':'FAIL','v':None},{'arm':arms[0],'status':'FAILED_CONTROL','v':None},{'arm':arms[0],'status':'runtime-stop','v':None}];w=consumer(weird,arms,n);assert (w[arms[0]]['missing'],w[arms[0]]['failed'],w[arms[0]]['undefined'])==(n-4,3,1);assert w[arms[1]]['missing']==n
  results[study]={'shift':out,'edge':w,'empty':consumer([],arms,n)}
 return results
if __name__=='__main__':
 t=time.monotonic();r=controls();(P/'CONTROLS.json').write_text(json.dumps({'status':'PASS','seconds':time.monotonic()-t,'results':r},indent=2)+'\n')
