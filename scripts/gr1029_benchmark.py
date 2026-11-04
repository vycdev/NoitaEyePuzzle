from gr1029_runner import *
clock('stage1_benchmark_start')
results=[]
for i in range(4):
 for kind in ['null','plant']:
  old=[json.loads(s)for s in(OG/f'outputs/pilot_{i}_{kind}_grow.jsonl').read_text().splitlines()];prior=[r for r in old if r['type']=='frontier'];waves=len(prior)
  rows,call=run(f'price_final_{i}_{kind}',read(OG/f'inputs/pilot_{i}_{kind}.json'),flags=['--waves',str(waves)],cap=60,binary=G/'grow2_v6')
  new=[r for r in rows if r['type']=='frontier'];assert len(new)==waves
  for n,o in zip(new,prior):
   assert [(p[0],p[2])for p in n['prefixes']]==[(p[0],p[2])for p in o['prefixes']]
   assert all(abs(p[1]-q[1])<1e-6 for p,q in zip(n['prefixes'],o['prefixes']))
  speed=prior[-1]['seconds']/new[-1]['seconds'];results.append(dict(case=i,kind=kind,A=27 if i<2 else 30,waves=waves,old_seconds=prior[-1]['seconds'],new_seconds=new[-1]['seconds'],speedup=speed,equal_retained_codes_word_counts_scores=True,call=call))
  write(G/'BENCHMARK_PROGRESS1029.json',results)
controls=read(R/'CONTROLS1029.json');assert controls['status']=='PASS'and controls['binary']['sha256']==sha(G/'grow2_v6')
passed=all(r['speedup']>=10 for r in results)
write(R/'ENGINE1029.json',dict(status='PASS'if passed else'FAIL_SPEED',controls=pin(R/'CONTROLS1029.json'),source=pin(ROOT/'scripts/gr1029_engine.cpp'),binary=pin(G/'grow2_v6'),results=results,minimum_speedup=min(r['speedup']for r in results),aggregate_speedup=sum(r['old_seconds']for r in results)/sum(r['new_seconds']for r in results),criterion='All8 plant/null completed-wave sets match; each case cumulative completed-wave native time at least10x faster. Same width8192, same order5 assets and unchanged legal-key sets.',beam_width_price=8192,beam_wave_price_seconds=max(r['new_seconds']for r in results),next_stage_admitted=passed,cache_rule='Exact keyword and full letter prefix checked after direct-map hash lookup; hash match alone is insufficient. Packet epoch and explicit independent body resets.64MiB joint-state cache plus bounded physical-body trace tables.',fast_case='Exact no-forced-move condition checked against every body next glyph. Sparse global naming rows are advanced incrementally; otherwise full-message forced propagation runs. Every child tests only parent keyword survivors.',development='v1 correct3.53x;v2 correct4.74x;v3 cache-key defect caught by equality check, no plant/gate use;v4 correct11.70x English;v5 no-forced-move specialization controls pass, Finnish9.75x;v6 direct short-trace reads, full controls repeated. All outputs retained in generated.'))
clock('stage1_complete',status='PASS'if passed else'FAIL_SPEED',minimum_speedup=min(r['speedup']for r in results))
