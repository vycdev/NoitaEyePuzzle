from nulls904 import *
def run():
 checkpoint('stage3_cost_before');t=time.monotonic();native=Native();rows=[];packets=[]
 for A in read(R/'HELDOUT.json')['passing_alphabets']:
  p=plant(A,SETS[A]['P'][0],904310000+A)
  for q in [p,none(A,904320000+A),output759(p,904330000+A),uniform(A,904340000+A)]:
   ls,lr=native.labels(q['ciphertext'],A);full=countwords(A,ls,[-1]*6);probe=native.search(q['ciphertext'],A,[-1]*6,cap=3.,labelset=ls)
   rate=probe['tested_words']/max(probe['seconds'],1e-9);row=dict(A=A,kind=q['kind'],seed=q['seed'],label_filter=lr,full_word_checks=full,probe=probe,words_per_second=rate,full_forecast_one_worker_seconds=full/rate+lr['seconds'] if rate else lr['seconds'])
   # Exact finite stable-order counts for each supplied-symbol width.
   row['width_counts']={str(width):countwords(A,ls,q['key']['w'][:6-width]+[-1]*width) for width in range(1,7)}
   rows.append(row);packets.append(q);print('cost',A,q['kind'],'labels',len(ls),'full_words',full,'rate',round(rate),'forecast_s',round(row['full_forecast_one_worker_seconds']),flush=True)
 write(G/'cost_packets.json',packets)
 # Rate is pessimistic among nonzero full-key probes; use fixed-position
 # supplied prefix only for a pilot if necessary. Gate would remain full key.
 rate=min(r['words_per_second'] for r in rows if r['probe']['tested_words'])
 peak=max(r['full_forecast_one_worker_seconds'] for r in rows);width=next((w for w in range(6,0,-1) if max(r['width_counts'][str(w)]/rate+r['label_filter']['seconds'] for r in rows)<=45),1)
 out=dict(rows=rows,conservative_rate=rate,full_peak_one_worker_seconds=peak,full_peak_two_worker_hours=peak/7200,pilot_unknown_symbols=width,pilot_supplied_positions=list(range(6-width)),pilot_budget_seconds=600,null_per_record_one_worker_limit_seconds=600,gate_all_six_symbols_unknown=True,label='BURST_SIZED' if peak/7200>6 else 'COST_SIZED',seconds=time.monotonic()-t,forecasts='Exact number of surviving stable-order word completions / slowest observed measured rate. Conditional on benchmark packets; no worst-case guarantee.',pilot_nulls='8 NONE plus4 759 plus4 uniform for8 plants')
 write(R/'COST.json',out);charge('stage3_cost_probes',time.monotonic()-t);checkpoint('stage3_cost_complete',label=out['label'],pilot_width=width,full_peak_two_worker_hours=out['full_peak_two_worker_hours'])
if __name__=='__main__':run()
