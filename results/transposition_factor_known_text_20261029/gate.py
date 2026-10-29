from compact import *
from replay import replay

def read_numeric(path):
 ts=iter(path.read_text().split());n=int(next(ts));A=int(next(ts));m=int(next(ts));cycle=int(next(ts));next(ts);next(ts);next(ts);B=int(next(ts));known=[]
 for _ in range(B):
  L=int(next(ts));pt=[int(next(ts)) for _ in range(L)];ct=[int(next(ts)) for _ in range(L)];known.append(dict(pt=pt,ct=ct))
 return dict(N=n,A=A,m=m,cell='uniform-tiny' if cycle else 'generic-tiny',known=known)

def tiny(enc):
 rows=[]
 for n,A,m in ((5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)):
  for bad in (0,1):
   label=f'tiny_n{n}_a{A}_m{m}_{bad}';clock(f'before Stage2 {enc} {label}')
   p=read_numeric(G/(label+'.txt'));expected=set((G/(label+'.brute.txt')).read_text().splitlines());actual=set();checks=[]
   c=Compact(p,enc,cap=180)
   while True:
    o=c.solve()
    if o['status']=='UNSAT':break
    assert o['status']=='SAT',o
    k=o['key'];check=replay(k,p)
    assert all(encrypt(k,b['pt'])==b['ct'] for b in p['known'])
    sig=signature(k);assert sig not in actual;actual.add(sig);checks.append(check);c.block_key()
   row=dict(encoding=enc,id=label,expected_count=len(expected),actual_count=len(actual),exact_solution_set_equal=actual==expected,replayed_witnesses=len(checks),replayed_characters=sum(x['independent_decoded_characters'] for x in checks),solution_set_sha256=hashlib.sha256('\n'.join(sorted(actual)).encode()).hexdigest(),stats=c.stats());rows.append(row);c.s.delete()
   save(f'TINY_{enc}.json',dict(complete=len(rows)==10,pass_gate=all(x['exact_solution_set_equal'] for x in rows),cases=rows));clock(f'checkpoint Stage2 {enc} {label}')
   assert actual==expected,(enc,label,row)
 return rows

def controls(enc):
 rows=[]
 for tag,A,uniform in ((0,27,True),(1,30,True),(2,27,False)):
  seed=344000000+tag;p,k=full_key(seed,A,uniform)
  for label in ('valid','corrupt_observation','wrong_parity','excess_distance'):
   clock(f'before Stage2 {enc} supplied {tag} {label}')
   pp=copy.deepcopy(p);kk=copy.deepcopy(k)
   if label=='corrupt_observation':pp['known'][-1]['ct'][-1]=(pp['known'][-1]['ct'][-1]+1)%83
   if label in ('wrong_parity','excess_distance'):
    sites=[i for i in range(83) if i not in kk['r']];t=list(range(83))
    if label=='wrong_parity':t[sites[0]],t[sites[1]]=sites[1],sites[0]
    else:
     sites=sites[:11]
     for x,y in zip(sites,sites[1:]+sites[:1]):t[x]=y
    kk['U'][0]=[kk['S'][x] for x in t]
    for b in pp['known']:b['ct']=encrypt(kk,b['pt'])
   save(f'generated/control_{tag}_{label}.packet.json',pp);save(f'generated/control_{tag}_{label}.key.json',kk)
   c=Compact(pp,enc,cap=90,fixed=kk);o=c.solve();expected='SAT' if label=='valid' else 'UNSAT'
   check=replay(o['key'],pp) if o['status']=='SAT' else None
   if check:assert all(encrypt(o['key'],b['pt'])==b['ct'] for b in pp['known'])
   rows.append(dict(encoding=enc,seed=seed,control=label,status=o['status'],expected=expected,pass_control=o['status']==expected,replay=check,stats=c.stats()));c.s.delete()
   save(f'CONTROLS_{enc}.json',dict(complete=len(rows)==12,pass_controls=all(x['pass_control'] for x in rows),cases=rows));clock(f'checkpoint Stage2 {enc} supplied {tag} {label}')
   assert o['status']==expected,(enc,tag,label,o)
 return rows

if __name__=='__main__':
 try:
  clock('before Stage2 binding exact gate')
  results=[]
  for enc in ('F1','F2'):
   t=tiny(enc);c=controls(enc);results.append(dict(encoding=enc,tiny_passed=len(t),supplied_controls_passed=len(c)))
  save('ENCODING_GATE.json',dict(status='PASS',encodings=results,corrections=0));clock('checkpoint Stage2 all exact gates pass')
 except Exception:
  import traceback
  save('ENCODING_GATE.json',dict(status='FAIL',defect=traceback.format_exc(),rule='Stop: no pilot or development permitted.'));raise
