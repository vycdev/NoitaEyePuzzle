"""Authenticate only explicitly authorized 621 source closure; never open spent rows."""
import pathlib, subprocess, hashlib, json, datetime, difflib, shutil
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]; OLD='results/action_strength_dose_20261030'; COMMIT='7640baa0'
def git(*a): return subprocess.check_output(['git',*a],cwd=ROOT)
def sha(b): return hashlib.sha256(b).hexdigest()
names=git('ls-tree','-r','--name-only',COMMIT,OLD).decode().splitlines()
allowed=[p for p in names if pathlib.Path(p).suffix in ('.py','.cjs') or p in [OLD+'/PROTOCOL.json',OLD+'/THEORY.md',OLD+'/AUTHENTICATION_PUBLIC_FIXTURE.json'] or '/reused611/' in p and pathlib.Path(p).suffix=='.json']
receipts=[]
for p in allowed:
 b=git('show',COMMIT+':'+p); live=(ROOT/p).read_bytes(); assert b==live,p
 dest=D/pathlib.Path(p).relative_to(OLD); dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 receipts.append(dict(source=p,destination=str(dest.relative_to(ROOT)),sha256=sha(b),bytes=len(b),matches_commit=True))
(D/'AUTHENTICATION_621.json').write_text(json.dumps(dict(commit=git('rev-parse',COMMIT).decode().strip(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=receipts,spent_pilot_read=False),indent=2)+'\n')
for x in ('tmp','cache','public','authenticated_fixture'): (D/'generated'/x).mkdir(parents=True,exist_ok=True)
public=json.loads((D/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text()); copied=[]
for q in public['files']:
 src=ROOT/q['path'];b=src.read_bytes();assert len(b)==q['bytes'] and sha(b)==q['sha256'],q['path']
 rel=q['path'].split('/generated/',1)[1]
 dest=D/'generated'/rel if rel.startswith('public/') else D/'generated/authenticated_fixture'/src.name
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);copied.append(dict(source=q['path'],destination=str(dest.relative_to(ROOT)),sha256=sha(b),bytes=len(b)))
(D/'AUTHENTICATION_PUBLIC_FIXTURE.json').write_text(json.dumps(dict(status='PASS',files=copied),indent=2)+'\n')
# Changes restricted to task paths, namespace, clock budget, power/stage order.
for name in ('worker621.cjs','controls621.cjs','controls621.py','reused611/common599.py'):
 p=D/name;s=p.read_text().replace('621000000','632000000').replace('621000101','632000101').replace('621000102','632000102').replace('621000103','632000103')
 s=s.replace('621000000,CELLS','632000000,CELLS').replace('2026-10-30T09:14:57+00:00','2026-10-30T09:36:06+00:00').replace('CAP=10800','CAP=7200')
 s=s.replace('outside621 closure','outside632 closure')
 p.write_text(s)
p=D/'study621.py';s=p.read_text().replace("('FAILED_CONTROL','UNPOWERED','NO_ELIGIBLE_CELL')","('FAILED_CONTROL','UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL')");p.write_text(s)
p=D/'controls621.py';s=p.read_text().replace("'UNPOWERED','NO_ELIGIBLE_CELL'","'UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL'").replace('31*9','31*10').replace('logic_numerical_repairs=1','logic_numerical_repairs=0');p.write_text(s)
p=D/'PROTOCOL.json';z=json.loads(p.read_text());z.update(step=632,namespace=632000000,start_utc='2026-10-30T09:36:06Z',cap_awake_seconds=7200,input_allowlist=['authenticated621 source closure and theory','authenticated611 physical fixture','nine authenticated public books','own632 artifacts','ledger pending handoffs administratively after research seal'],forbidden_steps=[601,602,'606-610','612-631 except explicitly authorized621 code/theory/authentication'])
z['source']=z['source'].replace('621000000','632000000');z['pilot'].update(base=632100000,power='Exact whole CANDIDATE at n512, arm9/64,K02/128,null1/128; arm and K0 joints independent Bin(512,51/128), joints-within5points included; >=.80 to confirm; otherwise selection still runs, SELECTION_ONLY if eligible',runtime='double forecast; drop d3 then k6 then k32 only if necessary')
z['selection']['base']=632200000;z['confirmation'].update(base=632300000,n=512);z['verdict_order'].insert(2,'SELECTION_ONLY')
(D/'PROTOCOL.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
diff=[]
for q in receipts:
 p=D/pathlib.Path(q['source']).relative_to(OLD)
 if not p.exists():continue
 old=git('show',COMMIT+':'+q['source']).decode();new=p.read_text()
 if old!=new:diff.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=q['source'],tofile=str(p.relative_to(ROOT))))
(D/'DIFF_AGAINST_621.patch').write_text(''.join(diff))
print('Authenticated',len(receipts),'source/config files and',len(copied),'public/physical inputs; no pilot rows read')
