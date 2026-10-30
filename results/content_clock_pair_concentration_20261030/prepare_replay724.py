import pathlib,json,hashlib,shutil
D=pathlib.Path(__file__).parent;root=pathlib.Path.cwd();dest=D/'generated/replay2';dest.mkdir(exist_ok=False)
x=json.loads((root/'results/content_clocked_batch_20261030/INPUTS.json').read_text());prefix='results/content_clocked_batch_20261030/'
entries=[z for e in x['code'] if (z:=e.get('copy') or e.get('adapted'))['path']!='results/content_clocked_batch_20261030/worker701.cjs']
extra=json.loads((root/'results/content_clocked_batch_20261030/PRE_PILOT_SEAL.json').read_text())['files']
entries += [z for z in extra if z['path'].endswith('/machines701.cjs')]
for e in entries:
 p=root/e['path'];b=p.read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'];q=dest/e['path'][len(prefix):];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
for e in x['books']:
 pin=e['copy'];p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/pin['path'];b=p.read_bytes();assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'];rel=pin['path'].split('/generated/public/',1)[1];q=dest/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
select=json.loads((D/'AUTH_SELECTION.json').read_text());a=json.loads((D/'ALLOWLIST.json').read_text());jobs=json.loads((pathlib.Path(a['archive_root'])/a['exact_file_allowlist'][0]['path']).read_text());jobs=[j for j in jobs if j['trial'] in select['seed_8'] and j['id'] in ['K0','UP_SUM2','DOWN_SUM2']];assert len(jobs)==24 and all(j['null'] for j in jobs)
(dest/'jobs.json').write_text(json.dumps(jobs,separators=(',',':'))+'\n');print('owned replay storage prepared',len(entries),'pinned files, 9 books,',len(jobs),'jobs')
