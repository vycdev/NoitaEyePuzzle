from m77_1032_source import *
clock('stage2_source_preflight_before');rows=[]
for model in MODELS:
 ans=read(G/f'answers/control_{model}_0.json');a=ans['A'];text,rec=condition(f'dev2_{model}',model,a,ans['text'],ans['w'],width=131072,cap=60)
 if text is not None:
  ct=physical(model,83,a,ans['w'],ans['q'],text=text)[1];checks=invariants(text,ct);rec['invariants']=checks
  assert all(checks.values()),('constructed source failed',model,checks)
  null,certificate=make_null(ct,1032050000+MODELS.index(model));assert certificate['status']=='CERTIFIED'
  rec['null_certificate']=certificate
  write(G/f'development_{model}.json',dict(**ans,text=text,ct=ct,null=null,certificate=certificate))
 rows.append(rec);write(R/'SOURCE_PREFLIGHT_V2_1032.json',dict(rows=rows,status='PASS'if all(r.get('invariants')and all(r['invariants'].values())for r in rows)else'CONSTRUCTION_BEAM_FAILED',scope='Exposed source construction control only; no recovery/gate credit.'))
clock('stage2_source_preflight_complete',constructed=sum('invariants'in r for r in rows))
