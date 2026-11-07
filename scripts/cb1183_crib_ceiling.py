"""Post-seal synthetic recovery ceiling from the supplied wrong crib cells.

This diagnostic never reads the Eye packet or changes a ranked menu, model,
consumer, cap or verdict. A decoder satisfying a supplied crib must inherit
all of that crib's differences from the planted text.
"""
from cb1183_common import *
def main():
 assert(R/'DEV_SEALS1183.json').exists()and(R/'POWER1183.json').exists()
 rows=[]
 for seed in [1183100000,1183100001]:
  a=read(G/f'answers/plant_{seed}.json');es=read(G/f'outputs/dev_{seed}.beam.json')['entries'][:256];N=sum(map(len,a['plaintext']));errs=[]
  for e in es:
   err=sum(ABC.index(c)!=a['plaintext'][b][t]for b,s in enumerate(e['prefixes'])for t,c in enumerate(s[:min(12,OPEN[b])]))
   errs.append(err)
  lo=min(errs);rows.append(dict(seed=seed,candidates=len(es),supplied_cells=sum(min(12,n)for n in OPEN),minimum_already_wrong_crib_cells=lo,maximum_possible_full_text_correct=N-lo,total=N,maximum_possible_accuracy=(N-lo)/N,could_reach98_with_any_key=lo<=N-math.ceil(.98*N),argument='Any returned plaintext matching any frozen top256 C12 crib has at least this many incorrect planted character positions, regardless of remaining letters or legal key. Residual equivalence cannot remove these counted character differences.'))
 write(R/'CRIB_CEILING1183.json',dict(rows=rows,post_seal=True,posthoc_synthetic_diagnostic=True,no_new_calls_or_gate_credit=True,no_Eye_access=True))
if __name__=='__main__':main()
