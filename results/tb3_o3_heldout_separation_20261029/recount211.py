"""Recount only preassigned development packets; never score held-out packets."""
import os,sys,json,hashlib,subprocess,math,time,collections,pathlib
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
import split211 as S
import counters211 as C
BASE=pathlib.Path(__file__).resolve().parent; GEN=BASE/'generated';GEN.mkdir(exist_ok=True)
FEATURES=('flatness','b','bc','T_b','T_bc','EW_b','S2','C6','E8','F_early','F_late','log_rate_slope','R_early_over_R_flat','passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
def same(x,y):
 if x is None or y is None:return x is y
 return math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-10)
def main():
 start=time.monotonic();split=json.loads((GEN/'SPLIT.json').read_text()); chosen={(r['cohort'],r['trial']) for r in split if r['split']=='development'}
 packets={}
 for cohort,path,arm in S.FILES:
  for line in path.open():
   q=json.loads(line);key=(cohort,q['trial'])
   if q['id']==arm and key in chosen:
    assert key not in packets;packets[key]=q
 assert set(packets)==chosen and len(packets)==512
 input_path=GEN/'dev_detector_input.jsonl';output_path=GEN/'dev_detector_output.jsonl'
 with input_path.open('w') as f:
  for (cohort,trial),q in sorted(packets.items()):f.write(json.dumps(dict(uid=f'{cohort}|{trial}',S=q['S']),separators=(',',':'))+'\n')
 env=os.environ.copy();env.update(TMPDIR=str(GEN),XDG_CACHE_HOME=str(GEN),PYTHONPYCACHEPREFIX=str(GEN/'pycache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(BASE/'detector211.cjs'),str(input_path),str(output_path)],env=env,check=True)
 detected={d['uid']:d['H'] for line in output_path.open() if (d:=json.loads(line))}
 names={'tc_late_onset|confirm|TB3|none':'121','tc_be3_redteam|confirm|TB3|none':'141','tb3_fresh_shape_marginals|fresh|TB3|none':'166'};saved={}
 path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl')
 for line in path.open():
  r=json.loads(line);cohort=names.get(r['cohort']);key=(cohort,r['trial'])
  if cohort and key in chosen:saved[key]=r
 assert len(saved)==384
 discrepancies=[];rows=[]; maxerr=0.; checked=0
 for key,q in sorted(packets.items()):
  uid=f'{key[0]}|{key[1]}';h=detected[uid]
  if h!=q['H']:discrepancies.append({'uid':uid,'field':'passage_list'})
  v=C.packet_score(q,h);v.update(dict(zip(FEATURES[9:13],v['marginals'])))
  if key[0]!='O3':
   b=saved[key].copy();b.update(dict(zip(FEATURES[9:13],b['marginals'])))
   for feature in FEATURES:
    a,z=v[feature],b[feature];checked+=1
    if not same(a,z):discrepancies.append({'uid':uid,'field':feature,'computed':a,'saved':z})
    elif a is not None and math.isfinite(a) and math.isfinite(z):maxerr=max(maxerr,abs(a-z))
  rows.append({'uid':uid,'cohort':key[0],'trial':key[1],'values':[v[k] for k in FEATURES]})
 with (GEN/'dev_features.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,allow_nan=True,separators=(',',':'))+'\n')
 result={'status':'PASS' if not discrepancies else 'DISCREPANCY','development_packets':len(rows),'cohort_counts':dict(collections.Counter(r['cohort'] for r in rows)),'features':FEATURES,'detector_compared':len(rows),'recount_vs_172_packets':len(saved),'recount_vs_172_fields':checked,'O3_172_comparison':'unavailable: O3 outside 172; independently redetected and rescored','max_abs_error':maxerr,'discrepancies':discrepancies,'seconds':time.monotonic()-start}
 (BASE/'DEVELOPMENT_RECOUNT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
 if discrepancies:sys.exit(1)
if __name__=='__main__':main()
