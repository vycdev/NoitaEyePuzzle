"""Mandatory exact finite gate and task-local supplied-key controls."""
from cdcl import *
import random,copy
OLD=R/'results/known_text_propagator_rung_20261029'
def signature(k):return ''.join(str(x)+',' for x in k['r'])+'|'+''.join(str(x)+',' for x in k['S'])+'|'+''.join(''.join(str(x)+',' for x in u)+';' for u in k['U'])
def read_numeric(path):
 ts=iter(path.read_text().split());n=int(next(ts));A=int(next(ts));m=int(next(ts));cycle=int(next(ts));next(ts);next(ts);next(ts);B=int(next(ts));known=[]
 for _ in range(B):
  L=int(next(ts));pt=[int(next(ts)) for _ in range(L)];ct=[int(next(ts)) for _ in range(L)];known.append(dict(pt=pt,ct=ct))
 return dict(N=n,A=A,m=m,cell='uniform-tiny' if cycle else 'generic-tiny',known=known)
def tiny():
 clock('before Stage2 tiny exact solution-set gate')
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());rows=[]
 for n,A,m in ((5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)):
  for corrupt in (0,1):
   label=f'tiny_n{n}_a{A}_m{m}_{corrupt}';paths=[]
   for suffix in ('.txt','.brute.txt'):
    rel='generated/'+label+suffix;path=OLD/rel;pin=next(x for x in manifest['files'] if x['path']==rel);assert sha(path)==pin['sha256'] and path.stat().st_size==pin['bytes'];paths.append(path)
   p=read_numeric(paths[0]);save(f'generated/{label}.packet.json',p);expected=set(paths[1].read_text().splitlines());c=CNF(p,180);actual=set();replays=0
   while True:
    o=c.solve()
    if o['status']=='UNSAT':break
    assert o['status']=='SAT';k=o['key'];legal(k,p);replays+=1;sig=signature(k);assert sig not in actual;actual.add(sig);c.block_key(k)
   ok=actual==expected
   rows.append(dict(id=label,exact_set_equality=ok,expected_count=len(expected),actual_count=len(actual),replayed=replays,solution_set_sha256=hashlib.sha256('\n'.join(sorted(actual)).encode()).hexdigest(),stats=c.stats()))
   c.s.delete();save('TINY_GATE.json',dict(pass_gate=all(r['exact_set_equality'] for r in rows),complete=len(rows)==10,cases=rows));clock(f'checkpoint Stage2 tiny {label} pass={ok}');assert ok
 return rows
def full_key(tag,A,uniform):
 rng=random.Random(288100000+tag);n=83;m=8;order=list(range(n));rng.shuffle(order);S=[0]*n
 for x,y in zip(order,order[1:]+order[:1]):S[x]=y
 r=order[::2][:A]
 if not uniform:r=rng.sample(range(n),A);rng.shuffle(S)
 U=[]
 for a in range(A):
  for _ in range(10000):
   u=S[:]
   for _ in range(m):
    x,y=rng.sample(range(n),2);u[x],u[y]=u[y],u[x]
   if all(u[b]!=r[a] for b in r):break
  else:raise AssertionError('generation cap')
  U.append(u)
 k=dict(D=list(range(n)),r=r,S=S,U=U);known=[]
 for L in (98,102,117):
  pt=[rng.randrange(A) for _ in range(L)];known.append(dict(pt=pt,ct=encrypt(k,pt)))
 p=dict(N=n,A=A,m=m,cell='uniform-m8' if uniform else 'generic-m8',known=known);legal(k,p);return p,k
def controls():
 clock('before Stage2 full-size supplied-key and illegal-action controls');rows=[]
 for tag,A,uniform in ((0,27,True),(1,30,True),(2,27,False)):
  p,k=full_key(tag,A,uniform)
  for label in ('valid','corrupt_observation','wrong_parity','excess_distance'):
   pp=copy.deepcopy(p);kk=copy.deepcopy(k);expected=label=='valid'
   if label=='corrupt_observation':pp['known'][-1]['ct'][-1]=(pp['known'][-1]['ct'][-1]+1)%83
   if label=='wrong_parity':
    x,y=[i for i in range(83) if i not in kk['r']][:2];t=list(range(83));t[x],t[y]=t[y],t[x];kk['U'][0]=[kk['S'][i] for i in t]
   if label=='excess_distance':
    # An 11-cycle: support11<=16, distance10>8, parity even. Lazy audit must reject.
    t=list(range(83));sites=[i for i in range(83) if i not in kk['r']][:11]
    for x,y in zip(sites,sites[1:]+sites[:1]):t[x]=y
    kk['U'][0]=[kk['S'][x] for x in t]
   if label in ('wrong_parity','excess_distance'):
    for b in pp['known']:b['ct']=encrypt(kk,b['pt'])
   clock(f'before Stage2 control {tag} {label}');c=CNF(pp,90,kk);o=c.solve();accepted=o['status']=='SAT';assert accepted==expected,(tag,label,o)
   if accepted:legal(o['key'],pp)
   rows.append(dict(tag=tag,N=83,A=A,uniform=uniform,seed=288100000+tag,control=label,expected=expected,status=o['status'],independent_replayed_characters=317 if accepted else 0,stats=c.stats()));c.s.delete();save('FULL_CONTROLS.json',dict(pass_controls=True,complete=len(rows)==12,cases=rows));clock(f'checkpoint Stage2 control {tag} {label}')
 return rows
if __name__=='__main__':
 import sys
 try:
  tiny();controls();save('ENCODING_GATE.json',dict(status='PASS',tiny_cases=10,full_controls=12,correction_attempt=1));clock('Stage2 encoding gate complete')
 except Exception:
  import traceback
  save('ENCODING_GATE.json',dict(status='FAIL',error=traceback.format_exc(),correction_attempt=1));raise
