#!/Users/vycdev/eyeloop/venv/bin/python
import csv, json, itertools, hashlib, sys, pathlib, fractions, collections
P=pathlib.Path(__file__).parent; G=P/'generated'; R=fractions.Fraction

def actions(n,cls):
 m=(n-1)//2; out=[]
 for p in itertools.permutations(range(m)):
  for q in itertools.permutations(range(m)):
   t=list(range(n)); inv=0
   for i in range(m):
    t[2*i]=2*p[i];t[2*i+1]=2*q[i]+1
    inv+=sum(p[i]>p[j] for j in range(i+1,m))+sum(q[i]>q[j] for j in range(i+1,m))
   if (cls=='support4' and sum(i!=x for i,x in enumerate(t))<=4) or (cls=='TC8' and inv%2==0): out.append(tuple(t))
 return sorted(out)
def physical(t0,t1, omit=None, reverse=False):
 n=len(t0); us=[[ (x+1)%n for x in t] for t in (t0,t1)]; o=[0]*8;r=[0]*8;f=[0]*8
 def update(d,u):
  if not reverse:return [d[u[i]] for i in range(n)]
  return [u[d[i]] for i in range(n)]
 for suffix in itertools.product(range(2),repeat=8):
  if suffix==omit:continue
  d=update(list(range(n)),us[0]); e=update(list(range(n)),us[1]);live=True
  for k,c in enumerate(suffix):
   hit=d[2*c]==e[2*c];o[k]+=hit;r[k]+=live;f[k]+=live and hit;live=live and not hit;d=update(d,us[c]);e=update(e,us[c])
 return o+r+f

def readrows(path):
 with open(path,newline='') as fp:
  for row in csv.DictReader(fp):
   yield (int(row['N']),row['cls'],tuple(map(int,row['T0'].split('|'))),tuple(map(int,row['T1'].split('|')))),[int(row[x+str(i)]) for x in 'orf' for i in range(1,9)]
def summarize(rows, require=True):
 groups=collections.defaultdict(dict)
 for k,v in rows:
  n,c,a,b=k
  if (a,b) in groups[n,c]:raise ValueError('duplicate class-labelled action')
  if len(v)!=24 or any(x<0 or x>256 for x in v):raise ValueError('invalid table')
  groups[n,c][a,b]=v
 out=[]; witness=None
 for (n,c),vals in sorted(groups.items(),key=lambda x:(x[0][0],x[0][1]!='support4')):
  acts=actions(n,c)
  if require and set(vals)!=set(itertools.product(acts,repeat=2)):raise ValueError('missing action')
  above=undefined=0; mins=[256]*8;maxs=[0]*8; early=1024
  for (a,b),v in sorted(vals.items()):
   o,r,f=v[:8],v[8:16],v[16:];
   if r[0]!=256 or any(r[i+1]!=r[i]-f[i] for i in range(7)) or any(f[i]>o[i] or f[i]>r[i] for i in range(8)):raise ValueError('risk/path inconsistency')
   mins=[min(x,y) for x,y in zip(mins,o)];maxs=[max(x,y) for x,y in zip(maxs,o)]; early=min(early,sum(o[:4])); fe=sum(f[:4]);se=sum(r[:4]);fl=sum(f[4:]);sl=sum(r[4:]);undef=not(fe and se and sl); rise=not undef and fl*se>fe*sl;undefined+=undef;above+=rise
   # T1 moved-site bound, independently checked in integer units.
   u0=[(x+1)%n for x in a];u1=[(x+1)%n for x in b]; inv=[0]*n
   for i,x in enumerate(u0):inv[x]=i
   moved=sum(inv[u1[i]]!=i for i in range(n)); assert 2*sum(o[:4])>=2*o[0]+3*256*max(0,2-moved)
   if rise and witness is None:witness={'N':n,'cls':c,'T0':list(a),'T1':list(b),'occupancy':o,'risk':r,'first':f,'H':str(R(fl*se,sl*fe))}
  out.append({'N':n,'cls':c,'actions':len(acts),'sets':len(vals),'min_early':str(R(early,1024)),'min':mins,'max':maxs,'rising':above,'undefined':undefined})
 return {'cells':out,'witness':witness}
def prose(s):
 return '\n'.join(f"N{x['N']} {x['cls']}: {x['sets']} sets, minimum {x['min_early']}, rising {x['rising']}, undefined {x['undefined']}." for x in s['cells'])+'\n'
def n83():
 results=[]
 for kind in ('theory41_42','producer42_41','COR38'):
  for A in (27,30):
   if kind=='theory41_42': rails=[list(range(0,81,2)),[i for i in range(83) if i not in range(0,81,2)]]
   elif kind=='producer42_41':rails=[list(range(0,83,2)),list(range(1,83,2))]
   else:rails=[list(range(0,76,2)),list(range(1,76,2))]
   ts=[]
   for a in range(A):
    t=list(range(83))
    for rail in rails:
     for j,x in enumerate(rail):t[x]=rail[(j+a)%len(rail)]
    ts.append(t)
   us=[[ (x+1)%83 for x in t] for t in ts]; inv=[]
   for u in us:
    z=[0]*83
    for i,x in enumerate(u):z[x]=i
    inv.append(z)
   doubles=sum(us[a][2*b]==2*a for a in range(A) for b in range(A));fixed=[];bad=0
   for a in range(A):
    for b in range(A):
     if a==b:continue
     v=[inv[a][us[b][i]] for i in range(83)]; fixed.append(sum(i==v[i] for i in range(83)))
     for c in range(A):
      for d in range(A):bad+=v[us[c][2*d]]==us[c][2*d]
   results.append(dict(kind=kind,A=A,rail_sizes=list(map(len,rails)),ordered_forks=A*(A-1),no_double_violations=doubles,fixed_min=min(fixed),fixed_max=max(fixed),lag2_image_hits=bad,reader_fixed_hits=sum(1 for a in range(A) for b in range(A) if a!=b for c in range(A) if inv[a][us[b][2*c]]==2*c)))
 return results

def mixed_control(t0,t1):
 n=len(t0); u=[[ (x+1)%n for x in t] for t in (t0,t1)]; inv=[]
 for x in u:
  z=[0]*n
  for i,y in enumerate(x):z[y]=i
  inv.append(z)
 physical_tot=[[R(0) for _ in range(8)] for _ in range(3)]; relative_tot=[[R(0) for _ in range(8)] for _ in range(3)]
 for K,pk in [(1,R(1,3)),(2,R(2,3))]:
  for word in itertools.product(range(2),repeat=8):
   weight=pk
   for c in word:weight*=R(1,3) if c==0 else R(2,3)
   D=u[0][:]; E=u[1][:]; delta=[inv[0][u[1][i]] for i in range(n)]; live1=live2=True
   for l,c in enumerate(word):
    a,b=(0,1) if l+1<K else (c,c)
    h1=D[2*a]==E[2*b];h2=delta[2*b]==2*a
    for acc,hit,live in [(physical_tot,h1,live1),(relative_tot,h2,live2)]:
     acc[0][l]+=weight*hit;acc[1][l]+=weight*live;acc[2][l]+=weight*(live and hit)
    live1 &= not h1;live2 &= not h2
    D=[D[u[a][i]] for i in range(n)];E=[E[u[b][i]] for i in range(n)]
    delta=[inv[a][delta[u[b][i]]] for i in range(n)]
 assert physical_tot==relative_tot and any(physical_tot[0][i]>physical_tot[2][i] for i in range(8))
 return [[str(x) for x in a] for a in physical_tot]

def fixtures():
 # Serialized route including semantic comparisons and empty reconstruction.
 t=tuple(range(7)); w=(0,1,4,5,2,3,6); v=physical(t,w); assert v[:8]==[128,128,64,64,160,96,144,80]
 assert physical(t,t)[8:16]==[256,0,0,0,0,0,0,0]
 assert v!=physical(t,w,omit=(0,)*8) and v!=physical(t,w,reverse=True)
 assert v[11]==64 and v[12]==48 and v[15]==4
 # A rational mixture of two path laws: occupancy after prior return differs from live events.
 mix=[R(x,3)+R(y*2,3) for x,y in zip(physical(t,t),v)];assert mix[1]>mix[17]
 sample=[((7,'support4',t,w),v)];s=summarize(sample,False); text=prose(s)
 # Exercise real CSV serialization and reconstruction into an initially empty directory.
 tmp=G/'fixture_rebuild';tmp.mkdir(exist_ok=True)
 for path in tmp.iterdir():path.unlink()
 with (tmp/'table.csv').open('w',newline='') as fp:
  wr=csv.writer(fp);wr.writerow(['N','cls','T0','T1']+[x+str(i) for x in 'orf' for i in range(1,9)]);wr.writerow([7,'support4','|'.join(map(str,t)),'|'.join(map(str,w))]+v)
 rebuilt=summarize(readrows(tmp/'table.csv'),False);assert rebuilt==s and prose(rebuilt)==text
 (tmp/'summary.json').write_text(json.dumps(rebuilt));(tmp/'prose.txt').write_text(prose(rebuilt));assert json.loads((tmp/'summary.json').read_text())==s
 mixed=mixed_control(t,w)
 blob=json.dumps(s,sort_keys=True);assert json.loads(blob)==s
 # Rehashed but wrong numerical claims fail recomputation rather than only a digest.
 wrong=json.loads(blob);wrong['cells'][0]['rising']+=1
 assert hashlib.sha256(json.dumps(wrong).encode()).hexdigest() and wrong!=summarize(sample,False)
 assert prose(wrong)!=text
 try:summarize(sample+sample,False);raise AssertionError('duplicate not detected')
 except ValueError:pass
 try:summarize(sample,True);raise AssertionError('missing action not detected')
 except ValueError:pass
 return {'physical_oracle':True,'identity_zero_late_risk':True,'repeated_return_and_boundaries':True,'omitted_path':True,'reversed_orientation':True,'duplicate_label':True,'missing_action':True,'rehash_summary_and_prose':True,'rational_nonuniform_mixed_K':mixed,'serialized_empty_rebuild':True}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='fixtures': print(json.dumps(fixtures(),indent=2))
 if mode=='pilot':
  rows=list(readrows(G/'pilot.csv'));s=summarize(rows); assert len(rows)==400
  for k,v in rows:assert physical(k[2],k[3])==v
  print(json.dumps(s,indent=2))
 if mode=='summary':
  s=summarize(readrows(G/'exhaustive.csv')); (G/'summary.json').write_text(json.dumps(s,indent=2)+'\n');(G/'prose.txt').write_text(prose(s));print(json.dumps(s,indent=2))
 if mode=='n83': print(json.dumps(n83(),indent=2))
