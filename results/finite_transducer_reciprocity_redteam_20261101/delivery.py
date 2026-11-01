"""Administrative seals/manifest/summary only; never runs a scientific algorithm."""
import sys,json,hashlib,subprocess,datetime
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(name,x):(D/name).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True)
def load(name):return json.loads((D/name).read_text())
if sys.argv[1]=='seal':
 commits={}
 for name,commit in [('paper','542144a37109ba9eec3e54e0351021588a1b865c'),('freeze','06826d92')]:
  commit=git('rev-parse',commit).strip();raw=git('cat-file','commit',commit);files={}
  for line in git('ls-tree','-r',commit,'--',str(D.relative_to(ROOT)),'results/prefix_acceptance_normalizer_20261101/boot754.py').splitlines():
   info,path=line.split('\t');files[path]=info.split()[2]
  commits[name]=dict(commit=commit,utc=git('show','-s','--format=%cI',commit).strip(),raw_commit=raw,blobs=files)
 dump('FROZEN_PINS.json',commits)
 seals={}
 for name in ('cold_a','cold_b','mutant_second','mutant_inverse','main_a','main_b'):
  seals[name]=load('generated/'+name+'/SEAL.json')
  for stream,value in seals[name].items():assert sha(D/'generated'/name/stream)==value['sha256']
 assert load('COLD_COMPARISON.json')['pass_all'] and load('MAIN_COMPARISON.json')['pass_all']
 dump('SCIENCE_SEALED.json',dict(utc=now(),freeze=commits['freeze']['commit'],routes=seals,source_unchanged=not git('diff',commits['freeze']['commit'],'--',*[str(D.relative_to(ROOT)/x) for x in ('support.py','consumer.py','engines.py','worker.py','supervise.py','prepare.py','owned_probe.py')]),historical_detailed_proof_or_certificates_accessed=False))
 print('SCIENCE_SEALED '+now())
elif sys.argv[1]=='summary':
 receipts=[load(x.upper()+'.json') for x in ('cold_a','cold_b','mutant_second','mutant_inverse','main_a','main_b')]
 totals=Counter()
 children=load('OWNED_CHILDREN.json')['children']
 for c in children:totals.update(c.get('accounting',{}))
 certs=[json.loads(x) for x in (D/'generated/main_a/certificates.jsonl').read_text().splitlines()]
 summary=dict(utc=now(),models=148,base=1196,traces=receipts[0]['rows'],added=receipts[0]['rows']-1196,yes=receipts[0]['decisions']['YES'],no=receipts[0]['decisions']['NO'],witness_lengths=dict(Counter(len(c['witness']) for c in certs if c['witness'] is not None)),reachable_pairs=sum(len(c['nodes']) for c in certs),labelled_edges=sum(len(n['edges']) for c in certs for n in c['nodes']),empty=148,oracle_words=load('ORACLE.json')['words'],oracle_models=load('ORACLE.json')['models'],lawful_controls=len(load('CONTROLS.json')['lawful']),rejection_controls=len(load('CONTROLS.json')['faults']),science_accounting=dict(totals),measured_supervised_cpu=sum(c.get('cpu',0) for c in children),conservative_inclusive_cpu=260+sum(c.get('cpu',c.get('conservative_cpu',0)) for c in children),supervised_children=sum('pid' in c for c in children),all_journal_children=len(children),collected=sum(c['collected'] for c in children),mutants={r['route']:{k:r['consumer'][k] for k in ('field_checks','physical_field_errors','physical_path_fail','inverse_source_fail','unchanged','empty_unchanged','mismatch_keys')} for r in receipts if r['mutant']},cold_bytes=sum(x['a_bytes'] for x in load('COLD_COMPARISON.json')['streams']),main_bytes=sum(x['a_bytes'] for x in load('MAIN_COMPARISON.json')['streams']))
 dump('SUMMARY.json',summary);print(json.dumps(summary,indent=2))
elif sys.argv[1]=='manifest':
 files=[]
 for p in sorted((D/'generated').rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 dump('GENERATED_MANIFEST.json',dict(utc=now(),files=files,bytes=sum(x['bytes'] for x in files),regeneration='REGENERATE.md; frozen input and scientific sources; no historical bulk required'))
 print('MANIFEST',len(files),sum(x['bytes'] for x in files))
else:raise SystemExit('unknown administrative mode')
