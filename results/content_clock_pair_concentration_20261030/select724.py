import pathlib,json,hashlib,datetime
D=pathlib.Path(__file__).parent;P=D/'ALLOWLIST.json';x=json.loads(P.read_text());root=pathlib.Path(x['archive_root']);pins=[]
for entry in x['exact_file_allowlist']:
 path=root/entry['path'];h=hashlib.sha256();n=0
 with path.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 assert h.hexdigest()==entry['sha256'] and n==entry['bytes'];pins.append(entry)
ids=sorted(set(x['membership']['null']['K0_NULL']) & set(x['membership']['null']['UP_SUM2_NULL']) & set(x['membership']['null']['DOWN_SUM2_NULL']))
assert len(ids)==1024
# IDs are 701's documented book/language selector, metadata only.
def choose(quotas):
 return [t for residue in range(9) for t in [z for z in ids if z%9==residue][:quotas[residue]]]
pilot=choose([3,3,3,2,2,2,1,1,1]);audit=choose([3,3,2,2,2,1,1,1,1]);seeds=choose([2,1,1,1,1,1,1,0,0]);assert len(pilot)==18 and len(audit)==16 and len(seeds)==8
out={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'authentication':pins,'common_support_count':len(ids),'selection_basis':'trial modulo 9, ascending IDs; first three book residues EN, remaining six FI','pilot_18':pilot,'audit_16':audit,'seed_8':seeds}
(D/'AUTH_SELECTION.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('pins pass, common',len(ids),'pilot',len(pilot),'audit',len(audit),'seed',len(seeds))
