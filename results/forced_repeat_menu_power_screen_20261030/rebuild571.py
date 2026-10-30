import pathlib,shutil,os,json,subprocess,sys,datetime,itertools
P=pathlib.Path(__file__).resolve().parent
D=P/'generated'/'empty_rebuild'
if D.exists():shutil.rmtree(D)
D.mkdir();(D/'generated').mkdir()
for f in ['power571.py','generate571.cjs']:shutil.copyfile(P/f,D/f)
shutil.copyfile(P/'generated/scan571',D/'generated/scan571');os.chmod(D/'generated/scan571',0o755)
os.symlink(P/'generated/mirror',D/'generated/mirror',target_is_directory=True)
subprocess.run([sys.executable,'-c',"import power571; power571.run('pilot',571000000,8)"],cwd=D,check=True)
def canon(x):return json.dumps(json.loads(json.dumps(x)),sort_keys=True,separators=(',',':'))
def lines(p):return [json.loads(s) for s in p.read_text().splitlines()]
checks={'expected':'canonical JSON equality for 8 packets per dose and scores rebuilt in empty directory','packets':canon(lines(P/'generated/pilot_packets.jsonl'))==canon(lines(D/'generated/pilot_packets.jsonl')),'scores':canon(json.load(open(P/'generated/pilot_scores.json')))==canon(json.load(open(D/'generated/pilot_scores.json'))),'development_replay':canon(json.load(open(P/'generated/development_first.json')))==canon(json.load(open(P/'generated/development_scores.json')))}
# Check generalized rank-(n-1) probability by brute enumeration of n draws.
checks['power_oracle']=all(sum(sum(x<k for x in draw)>=n-1 for draw in itertools.product(range(n),repeat=n))==k**n+n*k**(n-1)*(n-k) for n in range(2,6) for k in range(n+1))
checks['status']='PASS' if all(checks[k] for k in ['packets','scores','development_replay','power_oracle']) else 'FAILED_CONTROL'
(P/'REBUILD.json').write_text(json.dumps(checks,sort_keys=True,indent=2)+'\n');print(json.dumps(checks),flush=True)
