from pd1086_action_oracle import *

def reference(m,ct,truth,planted_h):
 target=[[planted_h[a]for a in row]for row in truth];found=set();hmaps=list(itertools.product(range(len(m['actions'])),repeat=m['A']))if m['rule']=='unknown'else[classes(m)]
 for sig in itertools.permutations(range(m['n'])):
  for hm in hmaps:
   text=[];ok=True
   for bi,row in enumerate(ct):
    deck=list(sig);pt=[]
    for t,g in enumerate(row):
     choices=[a for a,x in enumerate(m['bank'])if deck[x]==g]
     if len(choices)!=1:ok=False;break
     a=choices[0]
     if hm[a]!=target[bi][t]:ok=False;break
     pt.append(a);old=deck;deck=[old[m['actions'][hm[a]][x]]for x in range(m['n'])]
    if not ok:break
    text.append(tuple(pt))
   if ok:found.add(tuple(text))
 return found

def main():
 clock('action_oracle_controls_before');rows=[]
 for kind in ['oracle','multi']:
  for name in ['TOPDECK','H27']:
   for n in [7,8]:
    p=G/f'controls/cp_{kind}_{name}_{n}.json';x=read(p);m=x['recipe'];expected=reference(m,x['ciphertext'],x['plaintext'],x['classmap']);r=conditional(m,x,f'control_{kind}_{name}_{n}',cap=60);o=read(ROOT/r['output']['path']);actual={tuple(map(tuple,w['text']))for w in o['witnesses']};assert r['status']=='COMPLETE'and actual==expected;rows.append(dict(**r,input_artifact=pin(p),all_namings=math.factorial(n),exact_class_sets=True))
 write(R/'ACTION_CONTROLS1086.json',dict(status='PASS',rows=rows,scope='Supplied-action conditional matching against all7!/8!physicalnamesandall2^3Hmaps,includingmulti-answercases. No recovery or gate credit.'));clock('action_oracle_controls_complete',cases=len(rows))
if __name__=='__main__':main()
