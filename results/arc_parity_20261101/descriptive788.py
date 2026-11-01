print('788_DESCRIPTIVE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
import ctypes as C
def run():
 checkpoint('descriptive_before');shutil=__import__('shutil')
 with(G/'cap_replay.log').open('wb')as f:rc=subprocess.run([str(G/'watch788'),'cap_replay','180',str(D/'nodeexec788.py'),str(D/'cap_replay788.cjs')],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
 assert rc==0,(G/'cap_replay.log').read_text()
 # Repair only the descriptive corner-R statistic: retain its mean and report
 # the quoted median explicitly. No verdict reads this saved arithmetic.
 old=read(D/'OWNER_COUNTS_RECHECK.json');new=copy.deepcopy(old);values=defaultdict(list)
 for slot in [0,1]:
  for l in(PAST/'generated/main'/f'part{slot}'/'rows.jsonl').open():
   r=json.loads(l)
   if r['id']in old['groups']and r['CMm5']:values[r['id']].append(r['R'])
 for a,v in values.items():new['groups'][a]['corner_R_mean']=float(np.mean(v));new['groups'][a]['corner_R_median']=float(np.median(v));new['groups'][a]['corner_R']=float(np.median(v))
 write(G/'owner_counts_first.json',old);write(D/'OWNER_COUNTS_RECHECK.json',new)
 # The uniform-letter experiment has no book-conditioned parameter. Correct
 # its descriptive book assignment to the exact frozen per-draw stratum; use
 # one native draw for each frozen seed, not32 means attached to a key's book.
 first=read(D/'MOVED_SET.json');write(G/'moved/first_summary.json',first);strata=read(D/'MOVED_STRATA_BEFORE_DRAW.json')['rows'];kk={q['trial']:q for q in map(json.loads,(G/'moved/keys/keys.jsonl').open())};lib=C.CDLL(str(G/'moved788.dylib'));fn=lib.moved788;fn.argtypes=[C.c_int]*2+[C.c_void_p]*3+[C.c_uint64,C.c_int,C.c_void_p];fn.restype=C.c_int
 sums=defaultdict(lambda:np.zeros((4,33,4)));counts=Counter();cache={}
 for j in range(128):
  for a in ['I_ARC','I_SCAT','I_SB3L','K0_F1L']:
   k=makekey(a,kk[788040000+j]['keys'],788040000+j);cache[j,a]=[np.array(k['read'],np.int32),np.array(k['S'],np.int32),np.array(k['actions'],np.int32),k['d']]
 for s in strata:
  j=s['key_index'];A=27 if s['language']=='en'else 30
  for a in ['I_ARC','I_SCAT','I_SB3L','K0_F1L']:
   readv,S,acts,d=cache[j,a];r=np.zeros((4,33,4));assert fn(A,d,readv.ctypes.data,S.ctypes.data,acts.ctypes.data,s['seed'],1,r.ctypes.data)==0
   for group in ['all',s['language'],'book'+str(s['book'])]:sums[a,group]+=r;counts[a,group]+=1
  if s['draw']%256==0:heartbeat()
 groups={}
 for (a,group),v in sums.items():
  avg=v/counts[a,group];groups.setdefault(a,{})[group]=dict(draws=counts[a,group],spacing={str(sp):[dict(d=d,moved=float(row[0]),tie_before_settling=float(row[1]),moved_after_settling=float(row[2]),tie_after_settling=float(row[3]),uniform_site_prediction=1-float(row[2])/83)for d,row in enumerate(avg[si])]for si,sp in enumerate([1,2,4,8])})
 corrected=copy.deepcopy(first);corrected['groups']=groups;corrected['descriptive_correction']='Use all4096 frozen per-draw seeds and book assignments explicitly, instead of attaching a key-mean of32 draws to its book. Uniform-letter model has no book parameter; the key-level book cut was an incomplete description of the frozen stratum plan. Initial summary preserved in generated/moved/first_summary.json. Zero verdict weight.'
 for sp in [1,2,4,8]:
  vals={a:groups[a]['all']['spacing'][str(sp)][16]['moved_after_settling']for a in groups};corrected['mechanism_checks'][str(sp)]=dict(moved_at16=vals,arc_below_scattered=vals['I_ARC']<vals['I_SCAT'],arc_below_anywhere=vals['I_ARC']<vals['I_SB3L'])
 for a in corrected['tied_return_transport']:
  for sp,v in corrected['tied_return_transport'][a].items():
   tab=Counter()
   for slot in [0,1]:tab.update(read(PAST/f'TIED_BIN4_PART{slot}.json')['cells'][a])
   den=obs=pre=post=0.;pred=groups[a]['all']['spacing'][sp]
   for key,num in tab.items():
    scope,d,tie,what=key.split('/');d=int(d)
    if scope=='total'and tie=='1'and what=='opportunities':den+=num;obs+=tab.get(f'total/{d}/1/returns',0);pre+=num*pred[min(d,32)]['tie_before_settling'];post+=num*pred[min(d,32)]['tie_after_settling']
   v.update(observed=obs/den,predicted_before_settling=pre/den,predicted_after_settling=post/den)
 write(D/'MOVED_SET.json',corrected);write(D/'DESCRIPTIVE_CORRECTIONS.json',dict(status='LATE_DESCRIPTIVE',corner_R='mean391 quote must be median; now both printed',moved_strata='4096 individual frozen seeds with exact predeclared book strata; first key-mean summary preserved',verdict_values_changed=0))
 checkpoint('descriptive_complete')
if __name__=='__main__':run()
