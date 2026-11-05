"""Independent packet/output recount. Does not invoke any census or naming."""
from ac1066_common import *
def parse(text):
 it=iter(text.split())
 def take():return next(it)
 n,a,b=int(take()),int(take()),int(take());cap=float(take());limit,en,arm,seed,profile=[int(take())for _ in range(5)];domains=[]
 for k in range(4):domains.append([int(take())for _ in range(int(take()))])
 q=[int(take())for _ in range(n)];ct=[];cr=[]
 for j in range(b):
  length,prefix=int(take()),int(take());ct.append([int(take())for _ in range(length)]);cr.append([int(take())for _ in range(prefix)])
 assert next(it,None)is None
 return dict(n=n,a=a,ct=ct,cr=cr,q=q,domains=domains,cap=cap,arm=arm)
def main():
 clock('stage4_recount_before');journal=[json.loads(v)for v in(G/'CALLS1066.jsonl').read_text().splitlines()];seen=set();totals=collections.defaultdict(lambda:dict(calls=0,roots=0,rejected=0,surviving_pairs=0,surviving_entries=0,language_evaluations=0,naming_branches=0,key_outputs=0));errors=[];rows=[]
 for c in journal:
  assert c['name']not in seen;seen.add(c['name']);ip=c['input'];op=c['output'];assert sha(ip['path'])==ip['sha256']and sha(op['path'])==op['sha256'];p=parse(Path(ip['path']).read_text());s=read(op['path']);roots={x*p['a']+k for x in p['domains'][0]for k in p['domains'][1]};live=s['survivor_ids'];assert len(live)==len(set(live))and set(live)<=roots;assert s['status']=='ROOT_CENSUS'and s['words']==len(roots);assert s['language_evaluations']==s['naming_branches']==s['key_outputs']==0
  assert p['arm']==0 and p['domains'][2:]==[[0],[0]]
  if c['category'].startswith('census_')or c['category']in['calibration_truth','calibration_decoy','price_null']:assert len(roots)==p['a']**2 and list(map(len,p['cr']))==SHAPE
  group=f'A{p["a"]}:{c["category"]}';z=totals[group];z['calls']+=1;z['roots']+=len(roots);z['rejected']+=len(roots)-len(live);z['surviving_pairs']+=len(live);z['surviving_entries']+=bool(live)
  rows.append(dict(name=c['name'],group=group,roots=len(roots),survivors=len(live)))
 outputs=list((G/'outputs').glob('*.json'));assert len(outputs)==len(journal),(len(outputs),len(journal))
 for a in [27,30]:
  path=R/('EYE_CENSUS1066.json'if a==27 else'EYE_CENSUS_A30_1066.json')
  if not path.exists():continue
  e=read(path)
  for kind,g in [('real',e['real']),('decoy',e['decoy'])]+[(z['kind'],z)for z in e['null']['groups']]:
   if g is None:continue
   z=totals[f'A{a}:census_{kind}'];assert z['calls']==g['entries']and z['roots']==g['roots_tested']and z['surviving_pairs']==g['surviving_pairs']and z['rejected']==g['roots_rejected']
 write(G/'independent_recount_rows.json',rows)
 write(R/'RECOUNT1066.json',dict(status='PASS',native_calls=len(journal),roots_tested=sum(z['roots']for z in totals.values()),roots_rejected=sum(z['rejected']for z in totals.values()),surviving_pairs=sum(z['surviving_pairs']for z in totals.values()),groups=dict(totals),outputs_all_accounted=True,independent_packet_parser=True,no_recomputed_census_calls=True,language_evaluations=0,naming_branches=0,key_outputs=0,rows=pin(G/'independent_recount_rows.json')))
 clock('stage4_recount_complete',calls=len(journal))
if __name__=='__main__':main()
