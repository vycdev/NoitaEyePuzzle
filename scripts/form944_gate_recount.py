"""Post-seal, answer-free positive full-catalogue recount in all12 cells."""
from form944_common import *
from form944_search import Counter
from form944_menu import group_menu
def main():
 clock('stage3_positive_recount_before');t=time.monotonic();seal=read(R/'GATE_SEAL.json');assert len(seal['outputs'])==96;counter=Counter();menu=read(G/'MENU.json')['alphabets'];rows=[]
 for rule in RULES:
  for A in [27,30]:
   case=f'{rule}_{A}_0_PLANT';q=read(G/f'inputs/{case}.json');op=G/f'outputs/{case}.json';assert sha(op)==next(r['sha256'] for r in seal['outputs'] if r['case']==case);z=read(op);groups=group_menu(menu[str(A)]);i=next(i for i,g in enumerate(z['groups']) if g['count']>0);g=z['groups'][i];kn=groups[i]['known'];labels=counter.warm(q['ciphertext'],A,kn);assert labels==g['labels'];reserve(125+time.monotonic()-t);cc=counter.count(q['ciphertext'],A,rule,kn,labels);assert not cc['capped'] and cc['keys']==g['count'] and cc['tested_words']==g['tested_words'];rows.append(dict(case=case,group=i,labels=len(labels),**cc));print('positive recount',rule,A,cc,flush=True)
 write(R/'GATE_POSITIVE_RECOUNT.json',dict(passed=True,answers_opened=False,rows=rows));charge('stage3_positive_full_domain_independent_recount',time.monotonic()-t);clock('stage3_positive_recount_complete',cells=len(rows))
if __name__=='__main__':main()
