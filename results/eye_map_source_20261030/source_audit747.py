from source747 import *
clock('stage1_source_audit_before');records=[];feasible={}
for placement in ('PROPORTIONAL','UNIFORM'):
 for s in DIALS:
  v=[]
  for t in balanced(747002000,16):
   p=generate(t,s,placement);assert p['status']=='PASS';v.append(p)
  feasible[placement+'/'+str(s)]=True
  for p in v:records.append({k:p[k] for k in ('trial','s','realized_s','placement','diagnostics','redraws','source_hash','runs','book')})
with (G/'source_audit.jsonl').open('w') as f:
 for p in records:f.write(json.dumps(p)+'\n')
cap=load(P/'CAPACITY.json');z=dict(status='PASS',sources=len(records),feasible=feasible,physical_ciphers_before_audit=0,geometry_capacity=dict(witness=cap['maximum'],upper=cap['upper'],proved_maximum=cap['proved']),by_placement_dial={k:dict(n=sum(p['placement']+'/'+str(p['s'])==k for p in records),divergence={f:qs([p['diagnostics'][f] for p in records if p['placement']+'/'+str(p['s'])==k]) for f in ('letter_TV','order2_TV')},redraws=sum(p['redraws'] for p in records if p['placement']+'/'+str(p['s'])==k)) for k in feasible},scope='Letter-level source, not grammar. Geometry at200 fixed before ciphertext; other placements sampled without cipher feedback. Exact s counts explicitly tied pairs, not all accidental same-clock agreements.')
save('SOURCE_AUDIT.json',z);save('SOURCE_CONSTRUCTION_SEAL.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(P/n) for n in ['INPUT.json','PROTOCOL.json','source747.py','gibbs747.cpp','PLACEMENT_TEMPLATES.json']]))
clock('stage1_source_audit_checkpoint');print(json.dumps(dict(sources=len(records),feasible=feasible)))
