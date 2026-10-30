"""Close the binding failed rehearsal; never run a downstream stage."""
import pathlib,json,hashlib,math,datetime,subprocess,sys
import pipeline as A
P=A.P;G=A.G;R=A.R
def main():
 A.clock('stage1_failed_control_checkpoint')
 fixtures=A.get(G/'fixtures.json')
 partial=[json.loads(s) for s in (G/'fixture_route/statistics.jsonl').read_text().splitlines()]
 assert len(partial)==1 and partial[0]['id']=='fixture-zero'
 # Counter-only explanation of the fixed fixture after the stop; no shuffle,
 # new packet, source draw, bootstrap or gate rerun is performed here.
 raw='\n'.join('\n'.join(['9']+[str(len(s))+' '+' '.join(map(str,s)) for s in p['S']]) for p in fixtures)+'\n'
 (G/'fixed_fixture_counter_input.txt').write_text(raw)
 check=subprocess.run([str(G/'independent')],input=raw,text=True,capture_output=True,check=True)
 (G/'fixed_fixture_counter_output.txt').write_text(check.stdout)
 bases=[[float(x) for x in s.split()] for s in check.stdout.splitlines()]
 assert len(bases)==2 and bases[0][3]==partial[0]['scores']['top1']==0 and bases[1][3]>=5183
 certificate=dict(status='COUNTER_GUARANTEE_ONLY; full-route fixture FAILED_CONTROL',
 proof='The baseline has zero qualifying windows, independently exhaustively enumerated. In bodies0/1, the73 positions starting25 alternate two disjoint label pairs. They admit a bijection with2 distinct symbols,0 literal equalities,length73,strength71 and product5183. Any maximal extension has at least that length and strength, so an emitted cross-body window gives top1>=5183>0. This guarantees the scalar increase; it does not guarantee the16-shuffle normalization route terminates.',
 witness=dict(bodies=[0,1],starts=[25,25],length=73,distinct=2,strength=71,literal_equalities=0,score_lower_bound=5183),
 baseline_top1=bases[0][3],positive_top1=bases[1][3],independent_counter_diagnostic='Post-stop fixed-fixture enumeration only; no rehearsal PASS or downstream credit',
 null_failure_proof='Body0 free tail has37 copies of one label and36 of another. Only one of C(73,37) distinct orders has no adjacent double. The protected boundary is a different label. Therefore each uniform Fisher-Yates proposal succeeds with probability1/C(73,37); union-bound probability of any success in10000 proposals <=10000/C(73,37).',
 shuffle_one_attempt_probability=f'1/{math.comb(73,37)}',shuffle_10000_success_probability_upper_bound=10000/math.comb(73,37))
 A.put(P/'GUARANTEED_POSITIVE.json',certificate)
 bad=json.loads(json.dumps(fixtures[0]));bad['id']='fixture-fault';bad['S'][0][40]=83
 A.put(G/'fault_fixture.json',bad)
 A.put(G/'SERIALIZED_FIXTURES_WITH_PROOF.json',dict(packets=fixtures,fault=bad,positive_proof=certificate,fault_execution='NOT RUN after preceding binding failure'))
 failure=dict(verdict='FAILED_CONTROL',stage=1,operation='exporter -> measure ->16 protected-block shuffles -> rejection sampler',exception='Error: NULL_CAP',node_exit_status=1,
 source_packets_generated=0,physical_packets_generated=0,fixture_packets_serialized=2,fixture_rows_complete=1,
 failure_fixture='fixture-positive',failed_body=0,attempt_cap=10000,
 downstream=dict(development='NOT RUN',confirmation='NOT RUN',natural_bands='NOT GENERATED',Eye='NOT MEASURED',Eye_nulls='NOT RUN',dose='NOT IDENTIFIABLE'),
 selected_statistic=None,development_MDD=None,confirmed_MDD=None,zero_false_exceedance_rate=None,
 Eye_cache_reads=0,Eye_cache_hashes=0,Eye_statistic_applications=0,scoreboard={},park_through_step=551,
 guaranteed_positive=certificate,partial_rows=partial,
 control_limits='The positive counter guarantee holds, but the actual serialized route fails before bootstrap/finalizer. Null/random fixture completed; fault execution, full branch rehearsal and confirmation independent comparison are NOT RUN. Post-stop enumeration explains the fixture without changing or regrading it.')
 A.put(P/'FAILURE.json',failure)
 A.put(P/'STATUS.json',dict(stage='closed',verdict='FAILED_CONTROL',Eye_reads=0,park_through_step=551))
 A.put(P/'OUTPUT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),verdict='FAILED_CONTROL',files={n:A.pin(P/n) for n in ['PROTOCOL.json','START.json','statistic.cjs','worker.cjs','independent.cpp','pipeline.py','FAILURE.json','GUARANTEED_POSITIVE.json']},Eye_reads=0))
 doc=dict(controls=failure,selection=dict(selected=None,development_MDD='NOT MEASURED',confirmed_MDD='NOT MEASURED',zero_FER='NOT MEASURED'),natural_bands=dict(K0='NOT GENERATED',LF4_TC6='NOT GENERATED'),eye=dict(value='NOT MEASURED',null_rank='NOT MEASURED',cache_reads=0),final=A.finalize('FAILED_CONTROL'))
 A.write_report(doc)
 d=G/'empty_report_rebuild';d.mkdir(exist_ok=False)
 # Reconstruct the report from serialized failure and partial rows, rather than
 # read any bulk source packet or Eye-containing cache.
 failure2=A.get(P/'FAILURE.json');assert failure2['partial_rows']==[json.loads(s) for s in (G/'fixture_route/statistics.jsonl').read_text().splitlines()]
 rebuilt=dict(controls=failure2,selection=doc['selection'],natural_bands=doc['natural_bands'],eye=doc['eye'],final=A.finalize(failure2['verdict']))
 A.write_report(rebuilt,d)
 for n in ['REPORT_INPUT.json','REPORT.md']:assert (P/n).read_bytes()==(d/n).read_bytes()
 A.put(P/'REBUILD.json',dict(status='PASS',scope='Failed-control report and no-change finalizer reconstructed from serialized failure/partial rows in empty task directory; no statistic rerun or Eye read',files={n:A.pin(P/n) for n in ['REPORT_INPUT.json','REPORT.md']}))
 A.clock('closeout_report_checkpoint')
 print('FAILED_CONTROL; one partial fixture row, zero natural packets, zero Eye reads, no scoreboard change')
if __name__=='__main__':main()
