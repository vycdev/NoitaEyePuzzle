"""Read-only post-run source-hash audit; no decoder or model changes."""
from nfn994_common import *
def main():
 clock('stage5_source_freshness_before');start=time.monotonic();metadata=read(R/'SOURCES994.json');hashes=set();ids=set();files=[]
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():walk(str(k));walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,str):ids.add(x);hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',x))
 for row in metadata['historical_lists']:
  p=ROOT/row['path'];raw=p.read_bytes()if p.exists()else b''
  if hashlib.sha256(raw).hexdigest()!=row['sha256']:
   commits=subprocess.check_output(['git','log','--all','--format=%H','--',row['path']],text=True).splitlines();raw=None
   for commit in commits:
    result=subprocess.run(['git','show',commit+':'+row['path']],capture_output=True)
    if result.returncode:continue
    candidate=result.stdout
    if hashlib.sha256(candidate).hexdigest()==row['sha256']:raw=candidate;break
   assert raw is not None,('Missing exact committed source manifest version',row['path'])
  walk(json.loads(raw));files.append(row['path'])
 cases=[]
 for p in sorted(R.glob('*_INPUTS_*.json')):
  for row in read(p)['rows']:
   ans=read(G/'answers'/(row['name']+'.json'));assert ans['source']not in ids and ans['source_normalized_sha256']not in hashes
   cases.append(dict(name=row['name'],kind=ans['kind'],source=ans['source'],source_sha256=ans['source_normalized_sha256'],id_fresh=True,normalized_hash_fresh=True))
 write(R/'SOURCE_FRESHNESS_RECOUNT994.json',dict(status='PASS',source_lists=len(files),cases=cases,grammar_cases=sum(x['kind']=='grammar'for x in cases),document_cases=sum(x['kind']=='document'for x in cases),timing='Post-run independent audit of all case source IDs and normalized hashes against the exact pre-generation manifest versions; no cases changed or regraded.',excluded993='The instruction forbidding993outputs took precedence; no993output was read or searched. Freshness against993is not certified.'))
 charge('separate_source_freshness_audit',time.monotonic()-start);clock('stage5_source_freshness_checkpoint',cases=len(cases))
if __name__=='__main__':main()
