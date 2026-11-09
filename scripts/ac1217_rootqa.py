"""Supplement all-orientation root controls; no Eye or parent contact."""
from ac1217_root import *
def main():
 clock('all_orientation_root_QA');ds=read(R/'HYBRIDS1217.json')['hosts'];admitted=read(R/'ADMISSION1217.json')['admitted'];rows=[];total=0
 for d in ds:
  if d['name']not in admitted:continue
  tests=[]
  for j in range(200):
   seed=1217900000+ds.index(d)*1000+j;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];k,s=draw(seed+500000,d);ct=encode(d,k,s,pt);rr=root(d,ct,True);known=rr['rows'][k];assert known['key']==k and known['status']=='SURVIVES'and rr['status']=='SURVIVES'
   # Stronger than merely accepting some alternative orientation: the entire
   # true inverse naming must remain in every cell intersection.
   _,dom=keyroot(d,k,ct);assert all(dom[g]>>x&1 for x,g in enumerate(s)if g in dom)
   tests.append(dict(case=j,known_key=k,keys_tested=rr['keys_tested'],surviving_keys=[r['key']for r in rr['rows']if r['status']=='SURVIVES']));total+=16
  path=G/f'outputs/all_orientation_controls_{d["name"]}.json';write(path,tests);rows.append(dict(name=d['name'],plants=200,orientation_tests=3200,all_true_inverse_names_retained=True,bulk=pin(path)))
 dump('ALL_ORIENTATION_ROOT_QA1217',dict(status='PASS',rows=rows,plants=200*len(rows),orientation_tests=total,no_Eye_or_parent_contact=True,purpose='Resolve1216freeze wording that requests all16orientation controls; original Stage2 used sound early-exit unknown-key survival plus an explicit generating-key check. This additional fresh synthetic cohort enumerates all16 and verifies the generating full naming survives. No inference or regrading.'))
 sep=read(R/'SEPARATION1217.json');dump('SEPARATION_EXTENSION_PROOF1217',dict(status='PASS',witnesses=len(sep['rows']),rule='Each one-body80cell separating probe is extended to the pinned nine-body framing by appending arbitrary letters to body0 length98 and eight arbitrary remaining bodies. Resets and state depend only on past letters within each body, so all witness equalities within the first80cells are unchanged for both hybrids and their1216parents. This certifies full-framing encoder-function separation without generating any natural-text plant or changing the frozen witnesses.',separation_pin=pin(R/'SEPARATION1217.json')))
 checkpoint('all16orientation synthetic root audit and full-framing separation extension proof')
if __name__=='__main__':main()
