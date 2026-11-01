print('786_CIPHER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base786 import *
import ctypes as C
M751=None;P759=None;N759=None;PHY=None
def init():
 global M751,P759,N759,PHY
 if M751 is not None:return
 M751=module751();P759=load_module('run759_786',ROOT/'results/map_corner_redteam_20261031/run759.py')
 N759=C.CDLL(str(G/'core759.dylib'));N759.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 PHY=C.CDLL(str(G/'codec786.dylib'));PHY.encode786.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*4+[C.c_void_p];PHY.physical786.argtypes=[C.c_void_p,C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*3
 os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='786000000')
def mode(k):return 1 if k['kind']=='RAIL' else 2 if k['kind']=='IRREG' else 0
def codec(k,s,decode=False):
 init();out=(C.c_int*len(s))();rc=PHY.encode786(M751.ints(s),len(s),M751.ints(k['deck']),M751.ints(k['read']),M751.ints(sum(k['actions'],[])),M751.ints(k['S']),len(k['read']),k.get('d',0),mode(k),int(decode),out);assert rc==0,('encode786',rc);return list(out)
def physical(q):
 init();k=q['key'];n=0
 for p,c in zip(q['pt'],q['S']):
  assert PHY.physical786(M751.ints(p),M751.ints(c),len(p),M751.ints(k['deck']),M751.ints(k['read']),M751.ints(sum(k['actions'],[])),M751.ints(k['S']),len(k['read']),k.get('d',0),mode(k))==0;n+=len(p)
 return n
def packet(s,k,id,trial,ordinal,stage):
 init();pt=s['pt'];ct=[codec(k,p) for p in pt];q=dict(trial=trial,index=ordinal,id=id,stage=stage,control=False,book=s['book'],language=s['language'],pt=pt,S=ct,key=k,key_hash=digest(k),source_hash=digest(pt),source_trial=s.get('trial',trial),law=s['law'],V=s['A'],token_scale=s.get('token_scale',1))
 q['packet_hash']=digest([trial,id,stage,q['key_hash'],q['source_hash'],ct]);physical(q);assert [codec(k,c,True) for c in ct]==pt;return q
def null_packet(q):
 init();H=M751.detect(q['S']);mask=[0]*1027;fixed=[0]*1027
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for h in H:
  for t in range(h['start'],h['end']):mask[OFF[h['i']]+t]=1;mask[OFF[h['j']]+t+h['offset']]=1
 a=M751.ints(sum(q['S'],[]));out=(C.c_int*1027)();permutation=(C.c_int*83)();info=(C.c_int*11)();seed=int(digest([786000000,'null',q['trial'],q['id']])[:16],16)
 rc=N759.null759(a,M751.ints(mask),M751.ints(fixed),M751.ints(OFF),M751.ints(L),seed,out,permutation,info)
 if rc:return None,dict(event='NO_VALUE',trial=q['trial'],id=q['id']+'_NULL',code=rc,parent_hash=q['packet_hash'])
 S=[list(out)[o:o+l] for o,l in zip(OFF,L)];P=list(permutation)
 for i,(old,new) in enumerate(zip(q['S'],S)):
  assert collections.Counter(old)==collections.Counter(new);assert new[:OPEN[i]+1]==old[:OPEN[i]+1];assert all(a!=b for a,b in zip(new,new[1:]));assert all(not mask[OFF[i]+t] or new[t]==P[old[t]] for t in range(L[i]))
 n=dict(trial=q['trial'],index=q['index'],id=q['id']+'_NULL',stage=q['stage'],control=True,book=q['book'],language=q['language'],S=S,source_hash=q['source_hash'],parent_hash=q['packet_hash'],parent_id=q['id'],null_receipt=dict(P=P,seed=seed,accepted=info[0],free_positions=info[1],attempts=list(info)[2:],method='759 unedited null759 channel'))
 n['packet_hash']=digest([n['trial'],n['id'],n['stage'],n['parent_hash'],S]);return n,None
def score(q):
 init();r,H=M751.score(q);ss=r.pop('sizes');r['component_sizes']=ss;r['graph_M']=r['M'];r['M']=len(merged(H));r['merged_windows']=r['M'];r['X']=len(H)-r['M'];r['closures_m']=cycles(merged(H));r['class_histogram']={str(k):v for k,v in collections.Counter(ss).items()};r.update(P759.returns(q['S']));r['raw_bins']=r['bins'];r['rank_bins']=[0]*5
 forks=[(i,j,next(z for z,(a,c) in enumerate(zip(q['S'][i],q['S'][j])) if a!=c)) for i,j in itertools.combinations(range(9),2)]
 for b,(lo,hi) in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]):
  for t in range(max(L)):
   u=P759.UF(9);vertices=set()
   for i,j,f in forks:
    if lo<=t-f<=hi and t<min(L[i],L[j]) and q['S'][i][t]==q['S'][j][t]:u.union(i,j);vertices.update([i,j])
   r['rank_bins'][b]+=len(vertices)-len({u.root(x) for x in vertices})
 old=P759.gates(r);r.update(old);r['largest']=max(ss,default=1);r['n5']=ss.count(5)
 r['merged_gates']=dict(merged_windows=r['M']>=12,merged_closures=r['closures_m']>=7,noncommuting=r['hits']['noncommuting'],triangle_agreements=r['hits']['triangle_agreements']);r['MF']=all(r['merged_gates'].values());nf={k:v for k,v in r['gates'].items() if k not in P759.FLOORS};r['CMm']=r['MF'] and all(nf.values());r['CM5']=r['CM'] and r['largest']<=5;r['CMm5']=r['CMm'] and r['largest']<=5;r['RUN5']=r['largest']<=5 and r['n5']>=12;r['FS5']=r['RUN5'] and r['joint'] and nf['S2_band'];r['CM5F']=r['CM5'] and r['RUN5'];r['CMm5F']=r['CMm5'] and r['RUN5'];r['NOBIN5F']=r['NOBIN'] and r['RUN5'];r['NOBINm']=r['MF'] and all(v for k,v in nf.items() if k not in ['bin1','bin2']);r['first_failed_merged']=next((k for k,v in {**r['merged_gates'],**nf}.items() if not v),'PASS');r['LATE4']=r['bins'][3]>=28 and r['bins'][2]<=24;r['LATE5']=45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24
 r['O']=sum(r['raw'][1:11:2]);r['V']=sum(r['raw'][:11:2]);r['Omega']=r['O']/(r['O']+r['V']) if r['O']+r['V'] else None;r['histogram_distance']=sum(abs(ss.count(k)-v) for k,v in [(2,41),(3,17),(4,35),(5,18)])+sum(x>5 for x in ss);g=graph(H);r['class_confinement']=g['confinement'];r['bodies_in_no_class']=g['bodies_in_no_class'];r['B15']=abs(r['b']-110.904)<=15
 r.update({k:q[k] for k in ['trial','index','id','stage','control','language','book','packet_hash','source_hash']});r['parent_hash']=q.get('parent_hash');r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);return r,H
