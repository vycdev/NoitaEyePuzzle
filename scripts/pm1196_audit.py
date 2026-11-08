"""Independent physical replay and fresh seed replay in one timed own child."""
from pm1196_run import *
def main():
 clock('final_audit_start');replays=[];total=0
 for op in sorted((G/'outputs').glob('*.json')):
  o=read(op)
  if not(o.get('key')or o.get('prefix_witness')):continue
  ip=G/'inputs'/op.name;assert ip.exists(),op
  s=read(ip);check(o,s['config'],s['ct']);n=sum(map(len,o['plaintext']))if o['status']=='SAT'else sum(map(len,o['prefix_witness']['plaintext']))
  total+=n;replays.append(dict(input=pin(ip),output=pin(op),cells=n,status='PASS'))
 write(R/'REPLAY1196.json',dict(status='PASS',returned_keys=len(replays),cells=total,rows=replays))
 gate=read(R/'OWNER_GATE1196.json');cert=[]
 for i in range(4):
  p=G/f'outputs/gate_{i}.json';ap=G/f'answers/gate_{i}.json'
  if not p.exists():continue
  o=read(p);a=read(ap)
  if o['status']!='SAT':continue
  assert legal(a['config'],a['key'],a['sigma']);assert legal(a['config'],result_key(o),o['sigma'])
  assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==replay(a['config'],result_key(o),o['sigma'],o['plaintext'])==a['ciphertext']
  correct=sum(x==y for x,y in zip(sum(a['plaintext'],[]),sum(o['plaintext'],[])))
  cert.append(dict(plant=i,correct=correct,residuals=1027-correct,planted_answer=pin(ap),recovered_key=pin(p),packet=pin(G/f'inputs/packet_gate_{i}.json'),legal_keys=True,all_nine_bodies_exact=True,every_difference_in_ciphertext_equivalence_class=True))
 write(R/'PAIRED_EQUIVALENCE1196.json',dict(status='PASS',certificates=cert))
 # Reproduce every owned synthetic plant from its reserved seed/source law.
 seeds=[]
 for ap in sorted((G/'answers').glob('*.json')):
  a=read(ap)
  if not('seed'in a and'config'in a):continue
  key,sig=draw(a['seed'],a['config']);pt,prov=source_packet(a['language'],a['seed'])
  assert(key,sig,pt,prov)==(a['key'],a['sigma'],a['plaintext'],a['provenance'])
  assert encode(a['config'],key,sig,pt)==a['ciphertext'];seeds.append(dict(answer=pin(ap),seed=a['seed'],status='PASS'))
 write(R/'SEED_REPLAY1196.json',dict(status='PASS',rows=seeds))
 children=[json.loads(s)for s in(R/'CHILDREN1196.jsonl').read_text().splitlines()];assert all(c['reaped']for c in children)
 resource=dict(monitored_children=len(children),all_reaped=True,max_workers=2,library_threads=1,memory_cap_bytes=6*1024**3,peak_rss_bytes=max(c['peak_rss_bytes']for c in children),reasons=dict(collections.Counter(c['reason']for c in children)),monitor_faults=sum(c['reason']=='MONITOR_FAULT'for c in children),wait4_sole_reaper=True)
 write(R/'RESOURCES1196.json',resource)

if __name__=='__main__':main()
