print('769_COHORT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Serial paired synthetic cohorts; source and null laws remain pinned."""
from laws769 import *
REFS=['K0_W1','K0_F1','R_6_3_W2','TWIN41_W2']
def make_source(t,i,dial):return B.make_source(t,i,dial)
def packet(s,k,arm,stage):return B.packet(s,k,arm,stage)
def rank_bins(Sq):
 bins=[0]*5
 for b,(lo,hi)in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]):
  for t in range(max(L)):
   uf=R.UF(9);vertices=set()
   for i,j,f in S.TREE:
    if lo<=t-f<=hi and t<min(L[i],L[j])and Sq[i][t]==Sq[j][t]:uf.union(i,j);vertices.update([i,j])
   bins[b]+=len(vertices)-len({uf.root(x)for x in vertices})
 return bins

def measured(q):
 r=augment(B.measured(q));gap=[sum(body[t]==body[t+d]for body in q['S']for t in range(len(body)-d))for d in range(2,13)];total=sum(gap);r.update(gap_counts=gap,Omega=sum(gap[1::2])/total if total else None,rank_bins=rank_bins(q['S']),histogram_distance=sum(abs(r['class_histogram'].get(str(k),0)-v)for k,v in[(2,41),(3,17),(4,35),(5,18)])+sum(v for k,v in r['class_histogram'].items()if int(k)>5))
 return r

def run(stage,n,base,arms,null_counts=None):
 clock(stage+'_start',n=n,arms=arms);B.native();folder=G/stage;folder.mkdir(exist_ok=True);kk=keys([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(n)],folder/'keys');counts=collections.Counter();tim=collections.Counter();t0=time.monotonic();null_counts=null_counts or{}
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  for i in range(n):
   trial=base+i;ss={}
   for arm in arms:
    dial=arm.split('_')[-1]if arm in REFS else'W2'
    if dial not in ss:
     t=time.monotonic();ss[dial]=make_source(trial,i,dial);tim['source_'+dial]+=time.monotonic()-t;sf.write(canon(ss[dial])+'\n')
    s=ss[dial];basekey=kk[trial]['keys']
    if arm in BUILT:k=make_key(arm,basekey['R_6_3'],trial)
    elif arm=='TWIN41_W2':k=ODD.make_key('TWIN41_R6C3',basekey['R_6_3'],trial)
    else:k=basekey['R_6_3'if arm=='R_6_3_W2'else'K0']
    t=time.monotonic();q=packet(s,k,arm,stage);tim['codec']+=time.monotonic()-t;t=time.monotonic();r=measured(q);tim['counter']+=time.monotonic()-t;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if i<null_counts.get(arm,0):
     t=time.monotonic();qn=B.null_packet(q);tim['null_channel']+=time.monotonic()-t;t=time.monotonic();rn=measured(qn);tim['null_counter']+=time.monotonic()-t;pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[rn['id']]+=1
   if(i+1)%32==0:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',trials=i+1,counts=dict(counts),elapsed=time.monotonic()-t0)
 save(stage.upper()+'_TIMING.json',dict(n=n,counts=dict(counts),seconds=time.monotonic()-t0,components=dict(tim),arms=arms,nulls=null_counts));rs=list(rows(folder/'rows.jsonl'));clock(stage+'_complete',counts=dict(counts));return rs

def detect_map(q):
 _,hs,n=R.detect(q['S']);found=0
 for p in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:
  if any(h.i==p['i']and h.j==p['j']and h.d==p['offset']and min(h.t,p['end'])-max(h.s,p['start'])>=24 for h in hs[:n]):found+=1
 return found

def legality():
 clock('stage3_legality_start');B.native();ks=keys([dict(trial=769010000+i,index=i,A=A)for i,A in enumerate([27,30])],G/'legality_keys');rng=np.random.default_rng(769010000);native=[];chars=0
 for j,A in enumerate([27,30]):
  for law in BUILT:
   k=make_key(law,ks[769010000+j]['keys']['R_6_3'],769010000+j);X=set(range(0,82,2));assert all(sorted(U)==list(range(83))and not X&{U[p]for p in X}for U in k['actions']+[k['S']])
   for length in L:
    pt=rng.integers(A,size=length).tolist();ct=codec(k,pt);assert codec(k,ct,True)==pt and all(a!=b for a,b in zip(ct,ct[1:]));chars+=independent(k,pt,ct)
   native.append(dict(law=law,A=A,N=83,key_hash=digest(k),all_actions_safe=True))
 native_first=datetime.datetime.now(datetime.timezone.utc).isoformat();prime=[]
 for N in[7,11,17]:
  A=min(3,N//2);X=list(range(0,N-1,2));Y=[p for p in range(N)if p not in X];Cs=[(p+1)%N for p in range(N)];acts=[]
  for a in range(A):
   P=list(range(N))
   for bank in[X,Y]:
    order=rng.permutation(bank).tolist()
    for z in range(min(3,len(bank)//2)):x,y=order[z*2:z*2+2];P[x],P[y]=P[y],P[x]
   acts.append([Cs[x]for x in P])
  b=dict(deck=rng.permutation(N).tolist(),read=X[:A],actions=acts,S=Cs)
  for law in BUILT:
   k=make_key(law,b,769010000+N);nw=0
   for length in range(1,8):
    for word in itertools.product(range(2),repeat=length):
     pt=list(word);ct=codec(k,pt);assert codec(k,ct,True)==pt and all(a!=b for a,b in zip(ct,ct[1:]));chars+=independent(k,pt,ct);nw+=1
   # Full continuation tree after the proved context flush; one bijection for all branches.
   for pa,pb in[([0,0,1],[1,1,0]),([1],[0,1,0])]:
    tail=[0,1,0];f={};iv={}
    for cont in itertools.product(range(2),repeat=6):
     aa=codec(k,pa+tail+list(cont))[len(pa)+3:];bb=codec(k,pb+tail+list(cont))[len(pb)+3:]
     for x,y in zip(aa,bb):assert(x not in f or f[x]==y)and(y not in iv or iv[y]==x);f[x]=y;iv[y]=x
   prime.append(dict(N=N,A=A,law=law,words=nw,covariance_branch_checks=128))
 # Exact counterexample, persistent occurrence phase, prime7 safe cyclic action.
 a=[0,3,2,5,4,0];b=[2,1,4,3,6,5];assert a[0]==a[-1]and b[0]!=b[-1]
 # Absolute phase drift: construct actual prime7 output words for each public clock phase.
 def drift(phase):
  dd=list(range(7));out=[]
  for t in range(28):
   out.append(dd[0]);p=list(range(7))
   if(t+phase)%5==0:p[0],p[2]=p[2],p[0]
   U=[(x+1)%7 for x in p];dd=[dd[x]for x in U]
  return out
 da,db=drift(0),drift(1);conf=next((([i,j],da[i],db[i],db[j])for j in range(28)for i in range(j)if da[i]==da[j]and db[i]!=db[j]),None);assert conf
 save('LEGALITY.json',dict(status='PASS',native=native,native_before_prime=native_first,prime=prime,physical_characters=chars,persistent_rotor_counterexample=dict(N=7,X=[0,2,4],A=2,C='plus1',P='identity',word=[0]*6,phase0=a,phase1=b,conflict='same0 in first output maps to2, then5; repeats indefinitely'),public_drift_counterexample=dict(N=7,word=[0]*28,phase0=da,phase1=db,conflict=conf),proof='CATALOG universal bank separation and finite-history proof; these are finite binding checks, no universal key enumeration.'))
 clock('stage3_legality_complete',native=len(native),prime_words=sum(x['words']for x in prime),characters=chars)

def menu():
 clock('stage3_menu_before');assert read(D/'LEGALITY.json')['status']=='PASS';save('MENU_MAP_DEFINITION.json',dict(before_draw=True,criterion='at least one committed imposed pair/offset window overlaps a detected rich passage by>=24 clocks, each of64 blocks; full18/floors remain distinct',not_exactmask_selection=True))
 rs=run('menu',64,769030000,BUILT);maps=collections.Counter()
 for q in rows(G/'menu/packets.jsonl'):maps[q['id']]+=detect_map(q)>0
 census=[]
 for arm in BUILT:
  v=[r for r in rs if r['id']==arm];z=summary(v);s2=z['scalar']['S2']['median'];b1=z['raw_bins'][0]['median'];runshare=z['events']['RUN5']['count']/64;band=45<=s2<=95;early=b1<=6;runok=runshare>=.1;safe=all(r['doubles']==0 for r in v)and maps[arm]==64;tier=1 if band and early and runok else 2 if band and(early!=runok)else None
  census.append(dict(arm=arm,S2=s2,bin1=b1,RUN5=runshare,FS5=z['events']['FS5']['count'],joint=z['events']['joint']['count'],map_detected=maps[arm],no_doubles=all(r['doubles']==0 for r in v),tier=tier if safe else None,summary=z))
 eligible=[c for c in census if c['tier']is not None];eligible.sort(key=lambda c:(c['tier'],-c['FS5'],-c['joint'],BUILT.index(c['arm'])));selected=[c['arm']for c in eligible[:3]]
 save('MENU.json',dict(selected=selected,census=census,outcome='ELIGIBLE'if selected else'NO_ELIGIBLE_ARM',tier2_flagged=[c['arm']for c in eligible if c['tier']==2],rule=read(D/'PROTOCOL.json')['menu_rule']));clock('stage3_complete',selected=selected)
if __name__=='__main__':globals()[sys.argv[1]]()
