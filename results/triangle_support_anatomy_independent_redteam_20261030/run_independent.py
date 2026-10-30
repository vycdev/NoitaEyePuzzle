import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import collections,csv,datetime,hashlib,json,pathlib,subprocess,sys,time
from anatomy import detect,summarize,independent_triangles
from physical import verify
P=pathlib.Path(__file__).resolve().parent; G=P/'generated';ROOT=P.parents[1];START=datetime.datetime.fromisoformat('2026-10-30T00:43:18+00:00'); CAP=10800;RESERVE=1200
SEL=json.loads((P/'INPUT_SELECTION.json').read_text())['selection'];TRIALS=[x['trial'] for x in SEL]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),elapsed=used,remaining=CAP-used)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 assert used<CAP-RESERVE, 'delivery reserve reached'
 return used
def digest(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def readrows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def nullcheck(q,p):
 perm=q['null_receipt']['P'];assert sorted(perm)==list(range(83));opens=[24,24,24,5,9,5,20,20,20]
 for i,(a,b) in enumerate(zip(q['S'],p['S'])):
  assert collections.Counter(a)==collections.Counter(b) and a[:opens[i]+1]==b[:opens[i]+1] and all(x!=y for x,y in zip(a,a[1:]))
 for h in p['H']:
  for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert q['S'][i][start:start+h['length']]==[perm[x] for x in p['S'][i][start:start+h['length']]]
def generate(directory,trials):
 directory.mkdir(parents=True,exist_ok=False);(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
 jobs=[dict(id=a,trial=t,stage='main',control=False,make_null=True) for t in trials for a in ['LF4','K0']];src=directory/'jobs.json';dst=directory/'packets.jsonl';dump(src,jobs)
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 with (directory/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),str(src),str(dst),str(time.time()+CAP-RESERVE-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds())],cwd=ROOT,env=env,stdout=f,stderr=f,check=True)
 return readrows(dst)
def score(qs,directory,slow):
 out=[];by={(q['trial'],q['id']):q for q in qs};chars=0
 assert len(by)==len(qs)
 for q in qs:
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  H=detect(q['S']);z=summarize(q['S'],H);ind=independent_triangles(q['S'],H)
  assert all(z[k]==v for k,v in ind.items()),(q['trial'],q['id'],z,ind)
  if slow:assert H==detect(q['S'],slow=True)
  out.append(dict(trial=q['trial'],id=q['id'],language=q['language'],passages=H,**z))
  print('scored',q['trial'],q['id'],flush=True)
 dump(directory/'scores.json',out);dump(directory/'physical.json',dict(original_characters=chars,own_nulls=sum(q['control'] for q in qs)))
 return out
# The first five floors below are shared producer context, imported after seal.
def compare(scores,qs):
 producer=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/generated/main_packets.jsonl')
 expected='cef0237f2082b259a3dc1079d149196a7c02810086621ed48da86be17c952a9b';assert digest(producer)['sha256']==expected
 selected={(q['trial'],q['id']):q for q in readrows(producer) if q['trial'] in TRIALS and q['id'] in ['LF4','K0','LF4_NULL','K0_NULL']};assert len(selected)==64
 for q,s in zip(qs,scores):
  p=selected[q['trial'],q['id']]
  for k in ['S','H','language','book','source_hash']:assert q[k]==p[k],(q['trial'],q['id'],k)
  assert s['passages']==p['H'],(q['trial'],q['id'],'independent passages')
  if not q['control']:
   for k in ['pt','key','trace','key_hash']:assert q[k]==p[k],(q['trial'],q['id'],k)
  else:assert q['null_receipt']==p['null_receipt']
 csvpath=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lf_reader_triangle_floor_20261030/PAIRED.csv')
 rows={int(r['trial']):r for r in csv.DictReader(csvpath.open()) if int(r['trial']) in TRIALS};assert len(rows)==16
 by={(s['trial'],s['id']):s for s in scores}
 for t in TRIALS:
  for a in ['LF4','K0']:
   s=by[t,a];r=rows[t];assert int(r[a+'_triangle_agreements'])==s['max_support'];assert int(r[a+'_triangle_failures'])==s['conflicts']
 return rows

def report(scores,rows):
 by={(s['trial'],s['id']):s for s in scores};lines=['# Independent triangle support anatomy — step 395','','Synthetic-only fixed sixteen-group descriptive replication. No readable unknown text appeared or was sought.','', '| Arm | Sixth-floor passes | No triangles | Short overlap | Long, repeated labels | Support ≥25 | Support distribution |','|---|---:|---:|---:|---:|---:|---|']
 for a in ['LF4','K0','LF4_NULL','K0_NULL']:
  ss=[s for s in scores if s['id']==a];hist=collections.Counter(s['max_support'] for s in ss);cat=collections.Counter(s['category'] for s in ss)
  lines.append(f"| {a} | {sum(s['sixth_floor'] for s in ss)}/16 | {cat['no_triangles']} | {cat['short_overlap']} | {cat['repeated_label_long_overlap']} | {cat['support_at_least_25']} | {dict(sorted(hist.items()))} |")
 lines+=['','| Trial | Language | Arm | Max support | Max overlap | Unordered triangles | Conflicts | Sixth floor |','|---:|---|---|---:|---:|---:|---:|---|']
 for s in scores:lines.append(f"| {s['trial']} | {s['language']} | {s['id']} | {s['max_support']} | {s['max_overlap']} | {s['triangles']} | {s['conflicts']} | {s['sixth_floor']} |")
 pairs=[t for t in TRIALS if rows[t]['K0_joint']=='True' and rows[t]['LF4_joint']=='False'];anyfail=sum(not by[t,'LF4']['sixth_floor'] for t in pairs)
 sole=0
 for t in pairs:
  r=rows[t];a='LF4'; sole+= (not by[t,a]['sixth_floor'] and all(float(r[a+'_'+k])>=v for k,v in [('passages',18),('extras',13),('max_offsets',4),('closures',69),('noncommuting',119)]))
 lines += ['',f'K0-only joint passes: {len(pairs)}; LF4 triangle support is a failure in {anyfail} and the sole failure in {sole}. The first five floors and joint status are shared producer context, not independently certified here.','', 'The first eight EN and first eight FI frozen-main IDs were selected before metrics. Factory, physical key construction and null RNG are reused; scoring and geometry are separate implementations. Physical verification is a separate face-to-site replay of the shared keys, not independent encoder construction. The null is feasibility-conditioned and has no uniformity certificate. Categories are mutually exclusive: absent triangles are not also counted as short overlaps. Whole groups, not individual triangles, are the descriptive unit. No family discrimination, recovery credit or weight change is implied.']
 return '\n'.join(lines)+'\n'

def main():
 clock('before pre-pilot checks')
 for name in ['controls.py','artificial.py']:
  subprocess.run([sys.executable,str(P/name)],check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TMPDIR':str(G)})
 # Exercise the entire report path before looking at any selected packet.
 template=[];rows={}
 for t in TRIALS:
  rows[t]={}
  for a in ['LF4','K0']:
   rows[t].update({a+'_joint':'False',**{a+'_'+k:'0' for k in ['passages','extras','max_offsets','closures','noncommuting']}})
  for a in ['LF4','K0','LF4_NULL','K0_NULL']:template.append(dict(trial=t,id=a,language='en' if t%9<3 else 'fi',sixth_floor=False,category='no_triangles',max_support=0,max_overlap=0,triangles=0,conflicts=0))
 text=report(template,rows);assert text.count('| 3702')==64 and 'No readable unknown text' in text
 names=['anatomy.py','serialization.py','artificial.py','controls.py','run_independent.py','worker.cjs','encoders.cjs','source.cjs','tc109.cjs','block_null.cjs','physical.py','INPUT_CLOSURE.json','INPUT_SELECTION.json']
 dump(P/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_pilot=True,selected=SEL,runtime_rule='2 x pilot elapsed x 8 for all 16 groups and full regeneration, plus 1200 s delivery; fail closed',pins={n:digest(P/n) for n in names},producer_outcomes_closed=True,report_template_exercised=True))
 clock('pre-pilot controls and freeze checkpoint')
 start=clock('before two-group pilot');qp=generate(G/'pilot',TRIALS[:2]);sp=score(qp,G/'pilot',True);elapsed=clock('pilot checkpoint')-start
 forecast=2*elapsed*8;dump(P/'PILOT.json',dict(groups=TRIALS[:2],packets=len(qp),independent_detector_and_counter_agree=True,elapsed_seconds=elapsed,doubled_forecast_seconds=forecast,outputs={k:digest(G/'pilot'/k) for k in ['packets.jsonl','scores.json','physical.json']}))
 assert elapsed*16+RESERVE < CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),'pilot forecast cannot fit before delivery reserve'
 clock('before full reconstruction');q=generate(G/'main',TRIALS);s=score(q,G/'main',False)
 assert len(q)==len(s)==64
 pilot={(x['trial'],x['id']):x for x in sp};assert all(pilot[x['trial'],x['id']]==x for x in s if x['trial'] in TRIALS[:2])
 dump(P/'OUTPUT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_producer_comparison=True,packets=digest(G/'main'/'packets.jsonl'),scores=digest(G/'main'/'scores.json'),physical=digest(G/'main'/'physical.json')))
 clock('full score sealed checkpoint')
 rows=compare(s,q);(P/'REPORT_DRAFT.md').write_text(report(s,rows));clock('producer comparison checkpoint')
 clock('before empty-storage full rebuild');q2=generate(G/'rebuild',TRIALS);s2=score(q2,G/'rebuild',False);assert q2==q and s2==s
 dump(P/'REBUILD.json',dict(empty_directory=True,all_packets_equal=q2==q,all_records_equal=s2==s,packet_count=len(q2),rebuild_packets=digest(G/'rebuild'/'packets.jsonl'),rebuild_scores=digest(G/'rebuild'/'scores.json')))
 clock('empty-storage rebuild checkpoint')
if __name__=='__main__':main()
