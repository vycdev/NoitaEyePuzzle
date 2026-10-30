import hashlib,json,pathlib,collections,datetime,sys
root=pathlib.Path(__file__).resolve().parents[2]
old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/saved_qt_lf4_run_census_20261030/INPUTS.json')
pins=json.loads(old.read_text())
manifest={'597':root/'results/qt_locked_cells_independent_replication_20261030/GENERATED_MANIFEST.json','598':root/'results/lf4_k0_corner_rate_precision_20261030/GENERATED_MANIFEST.json'}
paths={}; checks=[]
for x in pins['files']:
 p=pathlib.Path(x['path']); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); assert (len(b),h)==(x['bytes'],x['sha256'])
 entries=json.loads(manifest[x['study']].read_text())['files']; m=[z for z in entries if z['path'].endswith('/main/'+p.name)]; assert len(m)==1 and (m[0]['bytes'],m[0]['sha256'])==(len(b),h)
 paths[x['study'],p.name]=p; checks.append({'study':x['study'],'file':str(p),'bytes':len(b),'sha256':h,'original_manifest':str(manifest[x['study']])})
lengths=pins['lengths']; allcounts={}
for study in ['597','598']:
 def j(p): return json.loads(p.read_text())
 jobs=j(paths[study,'jobs.json']); packets=[json.loads(s) for s in paths[study,'packets.jsonl'].read_text().splitlines()]; scores=j(paths[study,'scores.json']) if study=='597' else [json.loads(s) for s in paths[study,'scores.jsonl'].read_text().splitlines()]
 arms=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'] if study=='597' else ['K0','LF4_TC6']; expected={(t,a) for t in jobs['trials'] for a in arms} if study=='597' else {(x['trial'],x['id']) for x in jobs}
 assert len(expected)==(320 if study=='597' else 512)==len(packets)==len(scores)
 assert {(x['trial'],x['id']) for x in packets}==expected=={(x['trial'],x['id']) for x in scores}
 by=collections.defaultdict(list); sm={(x['trial'],x['id']):x for x in scores}
 for x in packets:
  assert x['stage']=='main' and x['control'] is False and len(x['pt'])==len(x['S'])==9
  assert [len(a) for a in x['pt']]==[len(a) for a in x['S']]==lengths
  assert x['book']['language']==x['language']==('en' if x['trial']%9<3 else 'fi')
  s=sm[x['trial'],x['id']]; assert s['language']==x['language'] and s['book']==x['book']
  def hashj(q): return hashlib.sha256(json.dumps(q,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
  assert hashj(x['pt'])==x['source_hash'] and hashj(x['key'])==x['key_hash']
  by[x['trial']].append(x)
 for t, xs in by.items():
  assert len(xs)==len(arms) and len({x['source_hash'] for x in xs})==1 and all(x['pt']==xs[0]['pt'] and x['book']==xs[0]['book'] for x in xs)
  assert all(x['key']['deck']==xs[0]['key']['deck'] and x['key']['read']==xs[0]['key']['read'] and x['key']['S']==xs[0]['key']['S'] for x in xs)
 allcounts[study]={'blocks':len(by),'carriers':len(packets),'families':arms,'languages':dict(collections.Counter(x['language'] for x in packets))}
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':checks,'population':allcounts,'roles':pins['body_order'],'lengths':lengths}
(root/'results/saved_long_run_state_anatomy_20261030/INPUT_AUTHENTICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out['population']))
