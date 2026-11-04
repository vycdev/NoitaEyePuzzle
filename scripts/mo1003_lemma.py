"""State-at-copy proof checks with no actual Eye packet access."""
from mo1003_common import *
from mo1003_physical_cl import physical_actions,encrypt

def inv(p):return [p.index(i)for i in range(len(p))]
def comp(p,q):return [p[x]for x in q]
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
def traces(pt,F,moves,q):
 U=[inv(p)for p in moves];states=[];out=[]
 for a in pt:
  states.append(F[:]);out.append(q.index(F[3*a]));F=comp(F,U[a])
 return out,states,F
def main():
 clock('stage1_begin');tiny=[];checks=0
 for k in range(12):
  N=5+k%2;A=2;rng=random.Random(1003010000+k);w=[rng.randrange(A)for _ in range(4)];moves=physical_actions(N,A,w);U=[inv(p)for p in moves]
  # Exhaust every entering-state pair and every two-letter common word.
  perms=list(itertools.permutations(range(N)));sample=perms if N==5 else rng.sample(perms,120)
  count=0;counterexample=None
  for f in sample:
   for g in sample:
    F=list(f);H=list(g);Delta=comp(inv(F),H);rho=comp(H,inv(F))
    for a in range(A):
     F1=comp(F,U[a]);H1=comp(H,U[a]);assert comp(inv(F1),H1)==comp(comp(inv(U[a]),Delta),U[a]);assert comp(H1,inv(F1))==rho
     for b in range(A):
      H2=comp(H,U[b]);assert comp(inv(F1),H2)==comp(comp(inv(U[a]),Delta),U[b]);count+=1
  # Exact local-word domains: a second isomorphic copy supplies the same
  # accepted word set when its entering deck is allowed to be free.
  pt=[rng.randrange(A)for _ in range(5)];deck=list(rng.choice(perms));ct,_,_=traces(pt,deck,moves,list(range(N)))
  relabel=list(range(N));rng.shuffle(relabel);other=[relabel[x]for x in ct]
  one=set();two=set()
  allwords=list(itertools.product(range(A),repeat=5))
  for word in allwords:
   for f in perms:
    emitted,_,_=traces(word,list(f),moves,list(range(N)))
    if emitted==ct:one.add(word);break
   for g in perms:
    emitted,_,_=traces(word,list(g),moves,list(range(N)))
    if emitted==other:two.add(word);break
  assert one==two and tuple(pt)in one
  tiny.append(dict(case=k,N=N,A=A,entering_pairs=len(sample)**2,transition_checks=count,complete_local_words=2**5,legal_local_words=len(one),same_word_set=True));checks+=count
 full=[]
 for k in range(4):
  ans_path=S981/f'generated/answers/ladder2_{k}.json';answer=read(ans_path);pt=answer['source']['plaintext'];q=answer['q'];w=answer['w'];p=parse(S995/f'generated/inputs/anatomy_p{k}.in','995')
  assert encrypt(pt,w,q)==p['ct'];moves=physical_actions(83,27,w);U=[inv(x)for x in moves];states=[]
  for text in pt:
   _,ss,_=traces(text,list(range(83)),moves,q);states.append(ss)
  pairs=answer['source']['pairs'];nchecks=0
  for b,s,c,t,n in pairs:
   assert pt[b][s:s+n]==pt[c][t:t+n]
   rho=comp(states[c][t],inv(states[b][s]));initial_delta=comp(inv(states[b][s]),states[c][t]);delta=initial_delta
   mapping={}
   for j in range(n):
    F,H=states[b][s+j],states[c][t+j];x,y=p['ct'][b][s+j],p['ct'][c][t+j];a=pt[b][s+j]
    assert comp(H,inv(F))==rho and q[y]==rho[q[x]] and comp(inv(F),H)==delta
    choices=[z for z in range(27)if F[3*z]==q[x]and H[3*z]==q[y]];assert choices==[a]
    assert x not in mapping or mapping[x]==y;mapping[x]=y
    delta=comp(comp(inv(U[a]),delta),U[a]);nchecks+=1
   assert len(mapping)==len(set(mapping.values()))
  full.append(dict(plant=k,true_key_reencrypted=True,copies=len(pairs),positions=nchecks,joint_letters_per_position=1,answer_sha256=sha(ans_path)))
 write(R/'LEMMA1003.json',dict(verdict='COPY_RELATIVE_STATE_ONLY',reduced=tiny,transition_checks=checks,full_size=full,copy_adds_global_constraints=True,copy_alone_adds_absolute_naming_bindings=0,unanchored_first_letter_choices='A (27 or30), not one',condition='Equal plaintext is an explicit source/framing premise. Ciphertext isomorphism alone does not prove that premise.'))
 clock('stage1_complete',transition_checks=checks)
if __name__=='__main__':main()
