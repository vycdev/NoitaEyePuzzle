print('DIALS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
def conjugate(z,k,t,n):
 p=list(range(83));old=[x for x in range(83)if x not in z['read']];nw=[x for x in range(83)if x not in k['read']];random.Random(int(digest([763000000,'LOWBANK',t,n]),16)).shuffle(nw)
 for a,x in enumerate(z['read']):p[x]=k['read'][a]
 for x,y in zip(old,nw):p[x]=y
 inv=[0]*83
 for x,y in enumerate(p):inv[y]=x
 return [[p[u[inv[x]]]for x in range(83)]for u in z['actions']]
def lowkey(low,lang,t):
 pool=low[lang];sel=[pool[int(digest([763000000,'LOW',t,n]),16)%len(pool)]for n in range(5)];k=sel[0]['key'];tabs=[conjugate(z['key'],k,t,n)for n,z in enumerate(sel)]
 return dict(id='K0_LOW_BRANCH',kind='K0_BRANCH',deck=k['deck'],read=k['read'],spare=next(x for x in range(83)if x not in k['read']),tables=tabs,d=0,guard=True,selected_saved_trials=[z['saved_trial']for z in sel])
def railpacket(s,key,stage):
 k=key;route_=route(s['pt']);rr=[-1]*s['A']
 for a,n in route_['second'].items():rr[int(a)]=n
 ct=[];actions=R.ints(sum((sum(t,[])for t in k['tables']),[]));dll=C.CDLL(str(G/'dials763.dylib'));dll.railbranch763.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
 # Independent inverse-label decode with delayed queue and dynamic rail reader.
 for pt in s['pt']:
  out=R.ints([0]*len(pt));assert dll.railbranch763(R.ints(pt),len(pt),R.ints(k['deck']),actions,R.ints(k['S']),s['A'],route_['first'],R.ints(rr),out)==0;ct.append(list(out));loc=np.argsort(k['deck']).tolist();inv=[[np.argsort(u).tolist()for u in tab]for tab in k['tables']];si=np.argsort(k['S']).tolist();queue=[-1]*3;rt=0;decoded=[]
  for c,v in enumerate(out):
   shift=sum(a+1 for a in queue if a>=0);read=[2*((a+shift)%41)for a in range(s['A'])];a=read.index(loc[v]);decoded.append(a)
   if c==2 and a==route_['first']:rt=1
   if c==5 and rt!=1:rt=route_['second'].get(str(a),2)
   u=si if queue[0]<0 else inv[rt][queue[0]];loc=[u[x]for x in loc];queue=queue[1:]+[a]
  assert decoded==pt
 q=dict(trial=s['trial'],index=s['index'],id='R_6_3_BRANCH',machine='R_6_3_BRANCH',w=s['w'],stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=ct,key=dict(k,routing=route_),key_hash=digest(k),source_hash=s['source_hash']);q['packet_hash']=digest([q['trial'],q['id'],stage,q['key_hash'],q['source_hash'],ct]);assert all(x!=y for b in ct for x,y in zip(b,b[1:]));return q

def main():
 clock('report_dials_before');native();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(P/'dials763.cpp'),'-o',str(G/'dials763.dylib')],check=True)
 low=load(ROOT/'results/branch_return_20261031/generated/low_keys.json');folder=G/'report_dials';folder.mkdir(exist_ok=True);rs=[];leg=[]
 if not(G/'main/sources.jsonl').exists():save('REPORT_DIALS_NOT_RUN.json',dict(reason='map cohort not run',status='NOT_RUN'));return
 with Keys()as keys,(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf:
  for s in stream(G/'main/sources.jsonl'):
   if s['w']!=2 or s['index']>=512:continue
   t=s['trial'];lk=lowkey(low,s['language'],t);q=packet(s,lk,'K0_LOW_BRANCH','report');physical(q);r=measured(q);rs.append(r);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n')
   tabs=[];base=None
   for n in range(5):
    kk=keys.call(s['A'],t if n==0 else 763800000000+t*8+n)['R_6_3'];base=kk if n==0 else base;tabs.append(kk['actions'])
   # All R63 action tables use the same even rail and odd destinations.
   assert all(all(u[p]%2==1 for p in range(0,81,2))for tab in tabs for u in tab)
   rk=dict(base,tables=tabs);q=railpacket(s,rk,'report');r=measured(q);rs.append(r);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');leg.append(dict(trial=t,low_saved_trials=lk['selected_saved_trials']))
   if(s['index']+1)%64==0:clock('report_dials_progress',n=s['index']+1)
  # Exactly256 saved prose sources, paired with their existing K0 originals.
  n=0
  for q0 in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
   if q0['control']or q0['id']!='K0':continue
   s=dict(trial=763600000+n,index=n,w=2,language=q0['language'],book=q0['book'],pt=q0['pt'],source_hash=digest(q0['pt']),A=len(q0['key']['read']));kk=keys.call(s['A'],s['trial']);q=packet(s,kk['K0_BRANCH'],'K0_BRANCH_PROSE','report');physical(q);r=measured(q);r['paired_saved_K0_trial']=q0['trial'];r['saved_K0']=dict(T_short=len(short(q0['S'])),share=share(q0['S']),**{k:v for k,v in R.score(q0['S']).items()if k in (*R.FLOORS,'joint','CM')});rs.append(r);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');n+=1
   if n==256:break
 save('REPORT_DIAL_TABLES.json',tables(rs));save('REPORT_DIAL_ASSIGNMENTS.json',dict(status='REPORT_ONLY',n_each=512,prose=256,low_law='five saved751 LOW keys selected independently with replacement per language by sha256[763000000,LOW,trial,n]; first deck/bank, remaining action tables conjugated onto bank; complement shuffle sha[763000000,LOWBANK,trial,n]',R63_law='five independently constructed unchanged R63 tables, same even rail and trunk deck; causal current fork letter switches active action table, existing delayed3 queue and reader retained; no reset',assignments=leg));clock('report_dials_complete')
if __name__=='__main__':main()
