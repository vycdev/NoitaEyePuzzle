import datetime,hashlib,json,pathlib,subprocess,sys,time
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P));import raw
G=P/'generated';pilot=json.loads((G/'pilot.json').read_text());rows=pilot['rows'];keys=lambda r: (r['n'],r['y'],r['a'],r['observable']);cached={keys(r):r for r in rows}
def clock():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert len(pilot['literal_oracle_cells'])==27
assert raw.unrestricted(4,4,2)==cached[4,4,2,False]['tables']
assert raw.observable(6,2)==cached[6,6,2,True]['tables']
# Conservative model: scale worst pilot seconds per table by 4; two full enumerations and fixed delivery reserve.
rate=max(r['seconds']/r['tables'] for r in rows if r['tables']>10000)
forecast=2*4*rate*61525672+1200+300
elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T05:38:42+00:00')).total_seconds()
pass_forecast=forecast+elapsed<10800
receipt={'status':'PASS' if pass_forecast else 'PILOT_STOP','clock':clock(),'oracle_cells':len(pilot['literal_oracle_cells']),'raw_4_4_2':844416,'raw_observable_6':21280,'conservative_seconds':forecast,'elapsed_seconds':elapsed,'pilot_rows':rows}
(P/'PILOT.json').write_text(json.dumps(receipt,indent=2)+'\n');print('pilot',receipt['status'],'forecast',round(forecast),flush=True)
if not pass_forecast:sys.exit(1)
cells=[(n,y,a,False) for n in range(1,5) for y in range(2,6) for a in range(1,3)]+[(n,4,3,False) for n in range(1,5)]+[(n,3,2,False) for n in (5,6)]+[(2,2,1,True)]+[(n,n,2,True) for n in range(3,7)]
allrows=[]
for n,y,a,o in cells:
 k=(n,y,a,o)
 if k in cached:r=cached[k]
 else:r=json.loads(subprocess.check_output([str(G/'census'),str(n),str(y),str(a),str(int(o))],text=True))
 assert r['tables']==(raw.observable(n,a) if o else raw.unrestricted(n,y,a)),k
 allrows.append(r);print(clock(),k,r['tables'],flush=True)
(P/'SEALED_CENSUS.json').write_text(json.dumps({'completed_utc':clock(),'rows':allrows},indent=2)+'\n')
p=(P/'SEALED_CENSUS.json').read_bytes();(P/'SEAL.sha256').write_text(hashlib.sha256(p).hexdigest()+'  SEALED_CENSUS.json\n')
print('sealed',clock(),flush=True)
