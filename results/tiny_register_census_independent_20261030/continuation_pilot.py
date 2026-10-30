import json,subprocess,time,pathlib,sys,datetime
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));import oracle
G=P/'generated';G.mkdir(exist_ok=True)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cell(n,y,a,o=0):
 return json.loads(subprocess.check_output([str(G/'depth_census'),str(n),str(y),str(a),str(o)],text=True))
def key(r):return [r[k] for k in ('tables','covered','minimized','guaranteed','nonabelian','connected','same_input_merges')]
def check(r):
 c,h=oracle.census(r['n'],r['y'],r['a'],r['observable']);assert key(r)==c,(r,c);assert r['group_orders']==h
 return True
if __name__=='__main__':
 print(now(),flush=True);start=time.monotonic();rows=[]
 for n in range(1,4):
  for y in range(2,6):
   for a in range(1,3):rows.append(cell(n,y,a))
 for n in range(1,4):rows.append(cell(n,4,3))
 rows.append(cell(4,4,2));rows.append(cell(6,6,2,1))
 # Oracle complete domains through N=2 and all N=3/A=1; A=2 additionally Y<=3.
 verified=[]
 for r in rows:
  if not r['observable'] and r['n']<=3:check(r);verified.append([r['n'],r['y'],r['a'],r['observable']])
 out={'started':now(),'rows':rows,'literal_oracle_cells':verified,'elapsed':time.monotonic()-start}
 (G/'continuation_pilot.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
