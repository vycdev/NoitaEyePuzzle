import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *

def main():
 t0=time.monotonic();clock('stage3_before');assert load(P/'STAGE2_CHECKPOINT.json')['status']=='PASS';bands=load(P/'ALLOCATION.json')['bands'];data=[];allrows=[]
 with(G/'feature_rows.jsonl').open('w')as f:
  for q in stream(G/'panel_packets.jsonl'):
   p=q['packet'];r=row(p,q['cell'],q['family'],q['stage'],with_features=True);f.write(json.dumps(r,separators=(',',':'))+'\n');allrows.append(r)
  for p in stream(G/'fresh/packets.jsonl'):
   fam=p['id'].split('_w')[0];cell=f'fresh/{p["machine"]}/{fam}/w{p["w"]}';r=row(p,cell,fam,'fresh',with_features=True);f.write(json.dumps(r,separators=(',',':'))+'\n');allrows.append(r)
 data=[r for r in allrows if inband(r,bands)];assert all(r['family']!='SITES'for r in data)
 splits=[('machine/'+m,lambda r,m=m:r['machine']!=m)for m in MACHINES]+[('placement/'+f,lambda r,f=f:r['family']!=f)for f in('BIN','SHIFT','PERMUTED','PROSE')]
 predictions={};models={};gates={};comparators={}
 for name,accept in splits:
  clock('fit_'+name.replace('/','_'));train=[r for r in data if fold(r)==0 and accept(r)];held=[r for r in data if fold(r)==1];fit_allowed(train);model=choose(train);models[name]=model;pr=[]
  for r in held:
   z=decorated(r);z['estimate']=float(np.mean(score(model,r['X'])));pr.append(z)
  if name.startswith('machine/'):
   machines=[name.split('/')[1]]
  else:machines=MACHINES
  gout={};cout={}
  for machine in machines:
   cal=[r for r in pr if r['machine']!=machine]
   res=residual_interval([r['t']-r['estimate']for r in cal]);cres=residual_interval([r['t']-r['cluster_share']for r in cal]);ev=[]
   for r in pr:
    if r['machine']!=machine:continue
    if name.startswith('placement/')and r['family']not in(name.split('/')[1],'STRICT_R0','R0'):continue
    z=copy.deepcopy(r);z['estimate_lower'],z['estimate_upper']=interval(z['estimate'],res);z['cluster_share_lower'],z['cluster_share_upper']=interval(z['cluster_share'],cres);z['residual_source_machines']=sorted(set(r['machine']for r in cal));z['calibration_uids']=[r['uid']for r in cal];assert machine not in z['residual_source_machines'];ev.append(z)
   gout[machine]=dict(**gate(ev),residual_interval=res,calibration_n=len(cal));cout[machine]=dict(**gate(ev,'cluster_share'),residual_interval=cres,calibration_n=len(cal))
   for z in ev:z.pop('calibration_uids')
   predictions[name+'/'+machine]=ev
  gates[name]=gout;comparators[name]=cout;print(json.dumps(dict(fit=name,training=len(train),held=len(held),gate=gout)),flush=True)
 save('MODELS.json',models);save('GATES.json',dict(score=gates,cluster_share=comparators,bands=bands,matching_only=True))
 with(G/'heldout_predictions.jsonl').open('w')as f:
  for k,rows in predictions.items():
   for r in rows:f.write(json.dumps(dict(fit=k,row=r),separators=(',',':'))+'\n')
 # These serialized production rows flow through the same real table validator.
 for rows in predictions.values():validate_table(rows)
 machine_pass={m:gates['machine/'+m][m]['pass_gate']for m in MACHINES};family_pass={f:all(gates['placement/'+f][m]['pass_gate']for m in MACHINES)for f in('BIN','SHIFT','PERMUTED','PROSE')}
 passed=all(machine_pass.values())and all(family_pass.values())
 # Immutable Stage3 seal: no feature, penalty, band or threshold can change now.
 s=load(P/'CONTROL_LEDGER.json');s.update(gate_pass=passed,complete=True,repairs=load(P/'REPAIRS.json'),machine_gate=machine_pass,placement_gate=family_pass);save('CONTROL_LEDGER.json',s);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
 from auc_boot758 import auc_boot
 auc_boot(predictions)
 from power758 import power
 power(predictions,gates)
 save('STAGE3_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models_sha=sha(P/'MODELS.json'),gates_sha=sha(P/'GATES.json'),feature_rows_sha=sha(G/'feature_rows.jsonl'),control_ledger_sha=sha(P/'CONTROL_LEDGER.json'),code={p.name:sha(p)for p in P.glob('*.py')},features=FEATURES,penalties=PENALTIES,bands=bands,score_gate_pass=passed,new_Eye_features_computed=False))
 checkpoint('stage3',t0,status='PASS',feature_blocks=len(allrows),matched_blocks=len(data),machine_pass=machine_pass,placement_pass=family_pass,label_before_Eye='MIXED_OR_DIRECTION_PENDING'if passed else'STAT_WEAK')
if __name__=='__main__':main()
