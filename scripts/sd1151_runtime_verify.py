"""Final exposed runtime/COUNT bridges before any new recovery seed."""
from sd1151_admission import rank83
from sd1151_countgate import *
from sd1151_reference import verify,reference
from sd1151_power import prepare_workspace,standalone,held_key_proof
from sd1151_consumer import consumer

def main():
 clock('runtime_verify_before');rnk=rank83();assert rnk==83;token=[]
 for name in ('N_WORD','N_BIGRAM'):
  lex=M97['lexicon'](name);states,T=token_automaton(name);calls=0
  for word in itertools.product(range(83),repeat=2):
   state=0
   for a in word:
    state=T[state][a]
    if state<0:break
   ref=M97['tokenize'](name,''.join(lex[a] for a in word))==list(word);assert ref==(state>=0);calls+=1
  for a in range(27,33):
   split=[ABC.index(c) for c in lex[a]];state=0
   for j in split:
    state=T[state][j]
    if state<0:break
   assert state<0 and M97['tokenize'](name,lex[a])!=split
  token.append(dict(id=name,exhaustive_pairs=calls,literal_long_token_faults=6,states=len(states),equal=True))
 workspace=prepare_workspace();z=read(G/'witnesses/T_LINEAR_G_NAT.json');ip=G/'runtime_test_input.json';op=G/'runtime_test_output.json';write(ip,dict(name='T_LINEAR',ciphertext=z['ciphertext']));out=standalone(ip,op);assert out['status']=='SAT';assert reference('T_LINEAR',out['key'],out['plaintext'])==z['ciphertext']
 for name in ('CK_CT_LAST','CK_CT_FIRST'):
  p=G/f'witnesses/{name}_G_NAT.json'
  if p.exists():a=read(p);assert held_key_proof(name,a['key']) is None
 # Causal fixed-key decoder first deaths independently bracketed on iid packets.
 first=[]
 for name in ('T_LINEAR','CK_CT_LAST','CK_CT_TAIL4','CK_CT_SUM','CK_CT_FIRST'):
  for case in range(6):
   rng=random.Random(1151099000+case);ct=[[rng.randrange(83) for _ in range(n)] for n in L];o=consumer(name,ct,15);assert o['status']=='UNSAT';h=o['first_death']['death'];assert h is not None
   def pref(H):
    pp=[]
    for row in ct:
     if H<=0:break
     pp.append(row[:H]);H-=len(pp[-1])
    return pp
   assert consumer(name,pref(h),15)['status']=='UNSAT';assert consumer(name,pref(h-1),15)['status']=='SAT';first.append(dict(id=name,case=case,first_death=h,bracket_verified=True))
 write(R/'RUNTIME_VERIFY1151.json',dict(status='PASS',CA_LINEAR_exact_rank=rnk,token_language=token,solver_workspace=workspace,standalone_input_only_test=True,first_death_brackets=first))
 # Refresh all standalone COUNT arithmetic after the partial-block bound correction.
 rows=[countgate(n) for n in read(R/'SOURCESAT_SPEC1151.json')['scope_order']];write(R/'COUNTGATE1151.json',dict(rows=rows,rule='UnchangedCOUNTGATE1141:E49>=1 and Eclasses1027<=1e-6. Exact values or rigorous worst-end bounds, no independent-key survival assumption.'))
 clock('runtime_verify_complete')
if __name__=='__main__':main()
