"""Full reduced-alphabet key-set companion; serial, synthetic only."""
from fnc972_common import *
from fnc972_native import Engine
from fnc972_reference import encrypt,decode
from fnc972_controls import sig

def main():
 clock('stage1_full_alphabet_companion_before');t=time.monotonic();eng=Engine();rng=random.Random(972030000);rows=[]
 for rule in RULES:
  A=3;N=11;w=[rng.randrange(A)for _ in range(6)];q=list(range(N));rng.shuffle(q);pt=[[rng.randrange(A)for _ in range(10)]for _ in range(2)];ct=encrypt(pt,w,q,rule,A,N);selected=rng.sample(range(N),3);sites=[q[c]for c in selected];allowed=[[int(p==q[c]or(c in selected and p in sites))for p in range(N)]for c in range(N)];crib=[r[:3]for r in pt];expected=set();tuples=0
  for ww in itertools.product(range(A),repeat=6):
   for perm in itertools.permutations(sites):
    qq=q[:]
    for c,p in zip(selected,perm):qq[c]=p
    text=decode(ct,ww,qq,rule,A,N);tuples+=1
    if text is not None and all(a[:len(b)]==b for a,b in zip(text,crib)):expected.add((ww,tuple(qq),tuple(tuple(v)for v in text)))
  z=eng.run(ct,rule,A,crib,cap=30,maxhits=0,N=N,domain=A,allowed=allowed,canonical=False);assert z['exhaustive']and set(map(sig,z['hits']))==expected,('FAILED_CONTROL_FULL_SMALL',rule,z['status'])
  for h in z['hits']:assert encrypt(h['plaintext'],h['word'],h['q'],rule,A,N)==ct
  path=G/f'controls/full_{rule}.json';write(path,dict(ciphertext=ct,crib=crib,allowed=allowed,result=z,expected=[list(x)for x in sorted(expected)]));rows.append(dict(rule=rule,N=N,A=A,full_word_alphabet=True,tuple_trials=tuples,keys=len(expected),text_classes=len({x[2]for x in expected}),nodes=z['stats']['nodes'],exact_sets=True,sha256=sha(path)));clock('stage1_full_alphabet_companion_cell',rule=rule,keys=len(expected))
 write(R/'FULL_SMALL_CONTROLS.json',dict(label='ENGINE_SOUND',rows=rows,tuple_trials=sum(r['tuple_trials']for r in rows),scope='All3^6word keys and3!naming assignments, N11/A3, two10-character reset bodies,3-letter cribs. Complements the earlier36 binary-word exact-set cases. No engine/source/budget change.'))
 charge('stage1_full_alphabet_companion',time.monotonic()-t);clock('stage1_full_alphabet_companion_checkpoint')
if __name__=='__main__':main()
