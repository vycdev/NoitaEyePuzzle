"""Independent first-four label census and conservative replay forecasts."""
from engrt949_native import *
from engrt949_domains import *

def build():
 p=ROOT/'scripts/engrt949_replay.cpp';commands=[]
 for flags,out in [(['-DENGRT949_LIBRARY','-dynamiclib'],G/'replay.dylib'),([],G/'replay')]:
  args=['clang++','-O3','-std=c++17']+flags+[str(p),'-o',str(out)];subprocess.run(args,check=True);commands.append(args)
 write(R/'REPLAY_BUILD.json',dict(source_sha256=sha(p),sealed_model_sha256=sha(ROOT/'scripts/engrt949_enum.cpp'),commands=commands))

def labels_and_forecast():
 stage_start=time.monotonic()
 verdict=read(R/'VERDICT.json');assert verdict['label']=='ENGINE_SOUND';lib=C.CDLL(str(G/'replay.dylib'));lib.labels949.argtypes=[C.c_int,P,P,P];lib.labels949.restype=C.c_uint64
 engines={A:Engine(G/f'engine{A}.dylib')for A in [27,30]}
 for e in engines.values():e.lib.labels898.argtypes=[P,P,P,P]
 freeze=read(R/'PACKETS.json');comparisons=read(R/'COMPARE.json')['rows'];rows=[];ind=Independent()
 if(R/'SUPPLEMENT_PACKETS.json').exists():
  assert read(R/'VERDICT_SUPPLEMENT.json')['label']=='ENGINE_SOUND'
  extra=read(R/'SUPPLEMENT_PACKETS.json');freeze['rows']+=extra['rows'];freeze['domains']+=extra['domains']
 # Every main packet's full 82*83*720 first-four-affine label domain is checked.
 for p in freeze['rows']:
  assert used()+time.monotonic()-stage_start<5700,'LABEL_CENSUS_BUDGET_RESERVE'
  inp=read(R/p['path']);A=p['A'];rule=p['rule'];ct=inp['ciphertext'];buf=(C.c_int*(720*6806*3))();work=C.c_uint64();t=time.monotonic();n=lib.labels949(A,arr(sum(ct,[])),buf,C.byref(work));expected=[list(buf[3*i:3*i+3])for i in range(n)];seconds=time.monotonic()-t
  e=engines[A];e.init(A,rule);actualbuf=(C.c_int*(720*6806*3))();stats=(C.c_uint64*3)();actualn=e.lib.labels898(arr(sum(ct,[])),None,actualbuf,stats);actual=[list(actualbuf[3*i:3*i+3])for i in range(actualn)];assert actual==expected,('LABEL_SET_MISMATCH',p['id'])
  path=G/f'labels/{p["id"]}.json';write(path,expected);row=dict(packet=p['id'],A=A,rule=rule,labels=n,full_unknown_keyword_keys=work.value,labels_exact=True,independent_label_seconds=seconds,output=str(path.relative_to(R)),sha256=sha(path));rows.append(row)
  write(R/'LABEL_COMPARE.json',dict(label='RUNNING',rows=rows));print(p['id'],'labels',n,flush=True)
 forecasts=[]
 for A in [27,30]:
  for rule in RULES:
   probes=[]
   for p in freeze['rows']:
    if p['A']!=A or p['rule']!=rule or p['kind']!='EYESHAPED':continue
    inp=read(R/p['path']);lab=next(x for x in rows if x['packet']==p['id']);labels=read(R/lab['output']);assert labels
    # Time only warmup-valid labels: the explicit main domains also contain
    # deliberately wrong labels, which would bias a full-replay forecast fast.
    keys=[]
    for j in range(8):
     r,m,o=labels[(j*(len(labels)-1))//7];total=totalroute(A,r);lo=(j%3)*(max(0,total-256))//2
     keys.extend(unrank(A,r,i)+(m,o)for i in range(lo,min(total,lo+256)))
    keys=sorted(set(keys));t=time.monotonic();result=ind.search(A,rule,inp['ciphertext'],keys);elapsed=time.monotonic()-t;assert not result['hits']
    path=G/f'replay_timing/{p["id"]}.json';write(path,dict(keys=keys,profiles=result['profiles'],seconds=elapsed,keys_legal=0))
    probes.append(dict(packet=p['id'],keys=len(keys),seconds=elapsed,keys_per_second=len(keys)/elapsed,full_keys=lab['full_unknown_keyword_keys'],label_seconds=lab['independent_label_seconds'],warmup_valid_labels_only=True,selection='8 equally spaced independent labels;256-word start/middle/end shards cyclically',output=str(path.relative_to(R)),sha256=sha(path)))
   slowest=min(x['keys_per_second']for x in probes);keys=max(x['full_keys']for x in probes);hours=1.5*keys/slowest/3600+max(x['label_seconds']for x in probes)/3600
   forecasts.append(dict(A=A,rule=rule,probes=probes,slowest_keys_per_second=slowest,maximum_synthetic_label_work=keys,one_worker_hours=hours,over_48_hours=hours>48,forecast='extrapolation, not a bound; synthetic labels and rejection mix; explicit profile I/O excluded; no Eye access'))
 write(R/'LABEL_COMPARE.json',dict(label='PASS',rows=rows,all_nominal_affine_route_checks=len(rows)*720*6806));write(R/'REPLAY_FORECAST.json',dict(rows=forecasts,cheapest=min(forecasts,key=lambda r:r['one_worker_hours'])))
 # A finite capped smoke test exercises the unsubmitted streaming CLI on a synthetic packet.
 p=next(p for p in freeze['rows']if p['A']==27 and p['rule']=='H2'and p['kind']=='EYESHAPED');inp=read(R/p['path']);source=G/'replay_smoke_packet.txt';source.write_text(' '.join(map(str,sum(inp['ciphertext'],[])))+'\n');t=time.monotonic();result=subprocess.run([str(G/'replay'),'27',str(RULES.index('H2')),str(source),str(G/'replay_smoke'),'200'],capture_output=True,text=True,check=True);receipt=json.loads(result.stdout);assert receipt['label']=='INCOMPLETE'and receipt['tested_keys']==200
 profiles=[json.loads(s)for s in(G/'replay_smoke.profiles.jsonl').read_text().splitlines()];visited=[(tuple(k),dd)for level,k,dd in profiles if level==8];labels=read(R/next(x['output']for x in rows if x['packet']==p['id']));byroute={r:[]for r in range(720)}
 for r,m,o in labels:byroute[r].append((m,o))
 expected=[]
 for w in itertools.product(range(27),repeat=6):
  expected.extend(w+(m,o)for m,o in byroute[routeof(w)])
  if len(expected)>=200:expected=expected[:200];break
 assert [k for k,dd in visited]==expected,'STREAMING_CLI_KEY_ORDER'
 for k,dd in visited:assert ind.decode(27,'H2',inp['ciphertext'],k)[1]==dd,'STREAMING_CLI_DEPTH'
 actual_hits=[json.loads(s)for s in(G/'replay_smoke.hits.jsonl').read_text().splitlines()];expected_hits=ind.search(27,'H2',inp['ciphertext'],expected)['hits'];assert signature([[h['key'],h['plaintext']]for h in actual_hits])==signature(expected_hits)
 write(R/'REPLAY_SMOKE.json',dict(**receipt,seconds=time.monotonic()-t,packet=p['id'],actual_input=False,independent_first200_key_sequence_exact=True,independent_key_text_sets_exact=True,all200_body_depth_profiles_exact=True))
 lines=['# Unsubmitted independent Eye replay contract — step949','','Earned by finite ENGINE_SOUND comparisons only. No Eye data was read and no replay was submitted. A later owner-directed step must supply the authorized packet, pins, framing and completed gate evidence. This program never loads a default repository input.','','Build: `clang++ -O3 -std=c++17 scripts/engrt949_replay.cpp -o <owned generated>/replay`. Run: `replay A rule_index explicit_1027_integer_packet output_prefix 0`. Rule indices T1=0,H2=1,H3=2,B3=3,L1=4,B2=5. Input is exactly nine concatenated bodies with the frozen lengths. Zero cap means exhaustive. A positive key cap is a smoke test and can only report INCOMPLETE.','','The program computes first-four label legality independently by literal initial card positions for all 720 routes and 6,806 affine maps, then assigns all six keyword coordinates in coordinate order. It uses the separately authored physical decoder on every body in order; no lazy keyword binding, memoization, rank windows or cross-body rejection. It streams every legal key/full text and each visited prefix profile. Only COMPLETE with tested_keys=expected_keys and empty hits earns an empty verdict. Independently re-encrypt every emitted key before interpreting it. Preserve output hashes, counters, all stderr and exact source/input pins. A later wrapper must make a durable deterministic shard plan and restart contract before a multi-day run; this single-process program currently has no resume facility.','','Forecasts below extrapolate the slower of the two fresh Eye-shaped synthetic parents, charge a 1.5 safety factor and one numerical worker. Actual Eye labels/rejection mix are unexamined. Full profile I/O is excluded, so these are compute forecasts, not complete wall-time promises. No forecast authorizes an actual run.','','|A|Rule|Synthetic max keys|Slowest keys/s|Compute hours|Above48h|','|---|---|---:|---:|---:|---|']
 for x in forecasts:lines.append(f"|{x['A']}|{x['rule']}|{x['maximum_synthetic_label_work']}|{x['slowest_keys_per_second']:.2f}|{x['one_worker_hours']:.3f}|{x['over_48_hours']}|")
 cheapest=min(forecasts,key=lambda r:r['one_worker_hours']);lines+=['',f"Cheapest measured rule/alphabet: {cheapest['rule']} A{cheapest['A']}, {cheapest['one_worker_hours']:.3f} compute hours. Forecasts exceeding 48 hours are explicitly marked. The required all-prefix stream can dominate storage/time; a later step should predeclare histogram/hash-only output if the owner permits that narrower audit contract.",'',f"Program SHA256: `{sha(ROOT/'scripts/engrt949_replay.cpp')}`; model SHA256: `{sha(ROOT/'scripts/engrt949_enum.cpp')}`."]
 (R/'INDEPENDENT_EYE_REPLAY.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':stage('stage5_'+sys.argv[1],{'build':build,'check':labels_and_forecast}[sys.argv[1]])
