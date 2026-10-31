print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
from run753 import *
DOSES=['all_actions_readers','three_actions','two_actions','one_action','readers_only','plaintext_30pct','opening_plaintext']
def map_units(tag):
 # Evaluator-only process. Outputs are never accepted by child753's cube guard.
 packet=read(f'generated/solver/packet{tag}.input.json');p=packet['params'];rep,answer,_=make_case(p['n'],p['a'],p['m'],1,tag);assert (json.dumps(rep,sort_keys=True,indent=2)+'\n')==(ROOT/f'generated/solver/packet{tag}.input.json').read_text()
 save(f'generated/evaluator/packet{tag}.answer.json',answer)
 c=__import__('adapter749').install();sat=__import__('adapter749').module('sat753_oracle_map',ROOT/'generated/code/sat555.py');norm,labels,h=sat.normalized(packet)
 key=answer['key'];flat=[x for row in answer['plaintext'] for x in row];order=list(dict.fromkeys(flat));order+=sorted(set(range(p['a']))-set(order),key=lambda j:h[key['read'][j]])
 names={a:i for i,a in enumerate(order)};R=[h[key['read'][j]] for j in order];U=[[h[key['actions'][j][x]] for x in labels] for j in order]
 all_u=[(f'U{j}_{x}',U[j][x]) for j in range(p['a']) for x in range(p['n'])];readers=[(f'R{j}',v) for j,v in enumerate(R)]
 pt=[(f'p{b}_{t}',names[v]) for b,row in enumerate(answer['plaintext']) for t,v in enumerate(row)]
 opens=[max(p['prefix'][sum(8-k for k in range(min(b,j)))+abs(j-b)-1] for j in range(9) if b!=j) for b in range(9)]
 specs=[all_u+readers,all_u[:3*p['n']],all_u[:2*p['n']],all_u[:p['n']],readers,pt[:int(.3*len(pt))],[(f'p{b}_{t}',names[v]) for b,row in enumerate(answer['plaintext']) for t,v in enumerate(row[:opens[b]])]]
 for dose,units in zip(DOSES,specs):save(f'generated/oracle/{tag}_{dose}.json',dict(tag=tag,dose=dose,assign=units,oracle_only=True))
 return [dict(dose=dose,unit_count=len(units)) for dose,units in zip(DOSES,specs)]

def main():
 now=clock('stage2_before');start=next(json.loads(s) for s in (ROOT/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='stage2_before');set_stage_deadline(1500-(now['awake_seconds']-start['awake_seconds']));rows=[];maps={tag:map_units(tag) for tag in [749200000,749200001]};save('ORACLE_MAP.json',maps)
 for tag in [749200000,749200001]:
  for d in maps[tag]:
   now=clock('stage2_case_check')
   if now['awake_seconds']-start['awake_seconds']+93>1500:rows.append(dict(tag=tag,**d,status='NOT_RUN',blocker='Stage2 time limit'));continue
   r=run(tag,f'oracle_{tag}_{d["dose"]}',90,'first','baseline',f'generated/oracle/{tag}_{d["dose"]}.json',oracle=True);r.update(d);rows.append(r);save('ORACLE_UNGRADED.json',rows)
 barrier=dict(sealed=True,ended_tags=[r['tag'] for r in rows]);save('ORACLE_OUTPUT_SEAL.json',dict(**barrier,outputs=[dict(output=r.get('output'),sha256=r.get('output_sha256')) for r in rows]))
 for r in rows:
  if r.get('output'):grade(r,barrier)
 failed=any(r.get('dose')=='all_actions_readers' and r.get('first_class') is None for r in rows)
 save('ORACLE_ROWS.json',rows);save('ORACLE_STATUS.json',dict(status='FAILED_CONTROL' if failed else 'PASS',report_only=True,labels_read_oracle_rows=False,checkpoint=clock('stage2_checkpoint')))
if __name__=='__main__':main()
