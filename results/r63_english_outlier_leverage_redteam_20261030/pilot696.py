import json,time,pathlib,subprocess,os,datetime,collections
from pipeline696 import score,compare_saved
from physical696 import verify
from discovery696 import discover
from consumer696 import validate_pairs,report,render,markdown
from rebuild696 import rebuild
D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030');G=D/'generated';origin=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
sel=json.load(open(D/'SELECTION.json'));ids=set(sel['pilot_trials']);seed=set(sel['seed_trials']);timing={};t=time.monotonic();packets={};rows={};replay={}
for line in open(origin/'packets.jsonl'):
 p=json.loads(line)
 if p['trial'] in ids and p['id'] in ('R_6_3','K0') and not p['control']:packets[(p['trial'],p['id'])]=p
 if p['trial'] in seed and p['id'] in ('R_6_3','K0','R_6_3_NULL'):replay[(p['trial'],p['id'])]=p
timing['load_packets']=time.monotonic()-t;t=time.monotonic()
for line in open(origin/'rows.jsonl'):
 r=json.loads(line)
 if r['trial'] in ids and r['id'] in ('R_6_3','K0'):rows[(r['trial'],r['id'])]=r
timing['load_rows']=time.monotonic()-t
assert len(packets)==len(rows)==36 and len(replay)==24
out=[];ts=time.monotonic()
for trial in sel['pilot_trials']:
 pair=[packets[trial,a] for a in ('R_6_3','K0')];validate_pairs(pair);entry={'trial':trial,'language':pair[0]['language'],'book':pair[0]['book']['id']}
 for p in pair:
  z=score(p);compare_saved(z,rows[trial,p['id']]);entry[p['id']]={'value':z['C6' if p['id']=='R_6_3' else 'EW_bc'],'corner':z['corner']}
 out.append(entry)
timing['both_coordinate_routes_floor_lag_36']=time.monotonic()-ts
t=time.monotonic();chars=sum(verify(p) for p in packets.values());timing['physical_36']=time.monotonic()-t
t=time.monotonic();chosen=[packets[trial,a] for trial in sel['pilot_trials'][:2] for a in ('R_6_3','K0')]
for p in chosen:assert discover(p['S'])==p['H']
timing['slow_discovery_4']=time.monotonic()-t
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046];t=time.monotonic();first=report(out,books);second=rebuild(out,books)
(G/'pilot_blocks.json').write_text(json.dumps(out,indent=2)+'\n')
if render(first)!=render(second) or markdown(first)!=markdown(second):
 (D/'PILOT_REBUILD_DISCREPANCY.json').write_text(json.dumps({'witnesses':[{'primary':json.loads(render(a)),'independent':json.loads(render(b))} for a,b in zip(first,second) if render(a)!=render(b)][:3],'json_equal':render(first)==render(second),'markdown_equal':markdown(first)==markdown(second)},indent=2)+'\n');raise ValueError('pilot rebuild mismatch')
timing['pilot_primary_and_independent_rebuild']=time.monotonic()-t
jobs=json.load(open(origin/'jobs.json'));chosen=[q for q in jobs if q['trial'] in seed and q['id'] in ('R_6_3','K0')];assert len(chosen)==16
sd=G/'seed_replay';sd.mkdir(exist_ok=False);(sd/'jobs.json').write_text(json.dumps(chosen,separators=(',',':')));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str((G/'mirror/public').resolve()),TMPDIR=str(G.resolve()),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
t=time.monotonic();proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'mirror/worker621.cjs'),str((sd/'jobs.json').resolve()),str((sd/'packets.jsonl').resolve()),str(int(time.time()+1800))],env=env,capture_output=True,text=True)
timing['seed_regeneration_8_blocks']=time.monotonic()-t
if proc.returncode:raise RuntimeError(proc.stderr)
actual=[json.loads(line) for line in open(sd/'packets.jsonl')];assert len(actual)==24
for p in actual:assert p==replay[p['trial'],p['id']],(p['trial'],p['id'])
summary={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'INCOMPLETE','trials':sel['pilot_trials'],'books':sorted(set(x['book'] for x in out)),'paired_blocks':len(out),'originals':len(packets),'physical_characters':chars,'slow_discoveries':len(chosen),'seed_blocks':len(seed),'regenerated_objects':len(actual),'timing':timing,'remaining':'Pilot still needs full-size bootstrap, planted full-path reversal/shift and runtime gate; no release.'}
(D/'PILOT_PARTIAL.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
