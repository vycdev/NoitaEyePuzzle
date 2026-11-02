from common879 import *
checkpoint('price_recount_before');by=collections.defaultdict(list)
for r in lines(G/'law_keys.jsonl'):by[r['F'],r['route'],r['A']].append(r['key']['core_attempts'])
out={}
for(F,route,A),counts in by.items():
 n=len(counts);proposed=[sum(v[a]for v in counts)for a in range(A)];bits=sum(math.log2(p/n)for p in proposed)
 out[f'F{F}_{route}_A{A}']=dict(keys=n,accepted_per_letter=n,proposed_per_letter=proposed,accepted_total=n*A,proposed_total=sum(proposed),sum_letter_log2_proposed_over_accepted=bits,pooled_rate_bits=A*math.log2(sum(proposed)/(A*n)),per_key_log_attempt_mean=sum(sum(math.log2(x)for x in v)for v in counts)/n)
write(D/'ACTION_PRIOR_PRICES.json',dict(prices=out,interpretation='Empirical proposal-prior price,sum over letters log2(total proposals/total accepted),accepted keys128 per cell/alphabet. Per-key log-attempt statistic retained separately;not recovered bits or exact keyspace entropy.'))
checkpoint('price_recount_complete',prices={k:v['sum_letter_log2_proposed_over_accepted']for k,v in out.items()})
