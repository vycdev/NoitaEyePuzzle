"""Independent literal certificates for every sealed production member death."""
from mc1109_independent import *
import functools
original=literal_partitions
# Local finite censuses depend on the public member and offsets only.
@functools.lru_cache(None)
def cached(fam,key,times):return original(model(fam,key),list(times))
# certify_death's module namespace is intentionally explicit.
import mc1109_independent
mc1109_independent.literal_partitions=lambda m,times:cached(m['family'],m['key'],tuple(times))

def main():
 progress='--progress' in sys.argv;path=G/('pilot_progress.json'if progress else'pilot_rows.json');rows=read(path)['rows'];death=[r for r in rows if r['verdict']['status']=='EMPTY'];certs=[]
 for i,r in enumerate(death):
  m=model(r['family'],r['key']);ct=read(G/f'pilot/{r["family"]}_{r["tag"]}.json')['ciphertext'];cert=certify_death(m,ct,r['verdict']);certs.append(dict(family=r['family'],key=r['key'],tag=r['tag'],k=r['k'],certificate=cert))
  if i%10==0:print(json.dumps(dict(certified=i+1,total=len(death))),flush=True)
 out=dict(status='PASS',source=pin(path),rows=certs,calls=len(rows),all_member_deaths=len(certs),independent=True,implementation=pin(ROOT/'scripts/mc1109_independent.py'))
 write(G/('progress_death_certificates.json'if progress else'production_death_certificates.json'),out);print(json.dumps(dict(status='PASS',deaths=len(certs))),flush=True)
if __name__=='__main__':main()
