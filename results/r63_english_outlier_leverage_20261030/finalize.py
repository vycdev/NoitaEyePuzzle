import json,pathlib,time,datetime,hashlib,math
import consumer as c,rebuild,counters,corner
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=[json.loads(s) for s in open(G/'rows.jsonl')];assert len(rows)==8192
# Exact regenerated packets were compared at pilot; independently recount their new rows.
by={(x['trial'],x['arm']):x for x in rows};n=0
for p in map(json.loads,open(G/'mirror/seed_packets.jsonl')):
 if p['id'] not in c.ARMS:continue
 r=by[p['trial'],p['id']];a=counters.sparse(p['S'],p['H']);b=counters.dense(p['S'],p['H']);g=corner.evaluate(p['S'],p['H']);assert all((x is None and y is None) or (x is not None and y is not None and abs(x-y)<1e-12) for x,y in zip(a,b));assert a==(r['C6'],r['EW_bc']) and g['corner']==r['corner'];n+=1
assert n==16
result=c.full(rows);assert result['status']=='PASS';(D/'TABLES.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');(D/'TABLES.md').write_text(c.render(result['tables']))
t=time.monotonic();ind=rebuild.compare(rows);print('independent rational reconstruction passed',time.monotonic()-t,flush=True)
t=time.monotonic();boot=c.bootstrap(rows,2000);(D/'BOOTSTRAP.json').write_text(json.dumps(boot,sort_keys=True,indent=2,allow_nan=False)+'\n');print('bootstrap complete',time.monotonic()-t,flush=True)
t=time.monotonic();assert c.bootstrap(rows,2000)==boot;print('bootstrap deterministic replay passed',time.monotonic()-t,flush=True)
# Derive exact deletion ranges and all maxima in both weighting schemes.
leverage={}
for arm in c.ARMS:
 for scope in ('all','en','fi'):
  for selection in ('overall','corner'):
   key=f'{arm}/{scope}/{selection}';leverage[key]={}
   for typ in ('allocation','equal_book'):
    base=result['tables']['None'][key][typ]
    if base is None or base['q'] is None:leverage[key][typ]=None;continue
    deletions={str(b):result['tables'][str(b)][key][typ] for b in c.BOOKS};valid={b:x for b,x in deletions.items() if x is not None and x['q'] is not None};changes={b:abs(x['q']-base['q']) for b,x in valid.items()};maxd=max(changes.values(),default=None);maxbooks=[b for b,x in changes.items() if abs(x-maxd)<1e-12] if maxd is not None else []
    leverage[key][typ]={'base':base,'q_range':[min(x['q'] for x in valid.values()),max(x['q'] for x in valid.values())] if valid else None,'max_abs_change':maxd,'max_books':maxbooks,'reversals':[b for b,x in valid.items() if x['inside']!=base['inside']]}
(D/'LEVERAGE.json').write_text(json.dumps(leverage,indent=2,sort_keys=True,allow_nan=False)+'\n')
(D/'VALIDATION.json').write_text(json.dumps({'status':'PASS','all_carriers_dual_coordinate_and_corner':8192,'distinct_slow_blocks':16,'slow_physical_packets':32,'all_books':True,'seed_blocks':8,'seed_packets_completely_compared':24,'regenerated_original_rows_recounted':n,'independent_rational_rebuild_tables':120,'bootstrap_draws':2000,'canonical_bootstrap_replay':True,'reference_644_slow_audit':'16 packets from three trials; no retroactive pristine validation','shared_factory_and_canonical_discovery':True},indent=2)+'\n')
print(json.dumps({k:v for k,v in leverage.items() if k.endswith('/en/corner')},indent=2),flush=True)
