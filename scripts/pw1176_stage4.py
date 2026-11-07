"""One frozen widened Eye call plus fixed same-family horizon controls."""
from pw1176_packets import *
from pw1176_stage1 import import_eye,SHA
def main():
 clock('stage4_start');cfg=read(R/'W_MODEL1176.json');name=cfg['base'];gate=read(R/'W_GATE1176.json');route='ONE_GATED_R_DECODE' if gate['status']=='PASS' and gate['rung']=='R' else 'CRIB_MENU_DRAFT' if gate['status']=='PASS' else 'UNGATED_LEGALITY'
 write(R/'FREEZE1176.json',dict(route=route,model=cfg,decoder=pin(R/'DECODER_FREEZE1176.json'),gate=pin(R/'W_GATE1176.json'),packet_sha256=SHA,eye_call='One full1027cell exact call with deterministicfirstdeath inside900seconds if gatedR, or one600second ungated legality call. No recovery claim on ungated route.',controls='4iid,4opening-conditioned,4strict Eye-parentnulls, exactfirstdeath600seconds each.',random_iid=list(range(1176600300,1176600304)),random_conditioned=list(range(1176600400,1176600404)),parent_nulls=list(range(1176300000,1176300004)),label='SURVIVAL_EXCESS only if Eye firstdeath>=max12controls+20, else NO_EXCESS.',known_facts='All9lengths, openingtree, mask,83labels,no adjacent doubles and historical copied-core facts are prior knowledge. No heldout message claim.',readability='Every fullSAT key independently replayed/re-encrypted; A27v3 report-only, frozen accepted_v3. Human-language text printed and ALERT retained if accepted.',code=[pin(ROOT/f'scripts/{n}.py') for n in ('pw1176_wide','pw1176_stage4','pw1176_common')]))
 if route=='CRIB_MENU_DRAFT':
  write(R/'CRIB_MENU_REQUEST_DRAFT1176.json',dict(design=name,rung=gate['rung'],paid_bits=cfg['total_paid_bits'],requested='Owner may select a concrete opening-plaintext crib menu in a later task. No guessed Eye crib or Eye run here.',gate=pin(R/'W_GATE1176.json')));write(R/'W_EYE1176.json',dict(route=route,status='UNRUN_CRIB_ONLY_GATE'));checkpoint('stage4 widened crib request draft no Eye run');return
 checkpoint('FREEZE1176 before one widened Eye call and fixed horizon controls');frozen=read(R/'DECODER_FREEZE1176.json');assert all(pin(x['path'])==x for x in frozen['code']);ct=import_eye();r=call(dict(name=name,config=cfg,ct=ct,first_death=True),900 if route=='ONE_GATED_R_DECODE' else 600,'w_eye',True)
 if r['status']=='SAT':
  from pw1176_wide import physical_w
  o=read(ROOT/r['output']['path']);assert physical_w(cfg,o['key'],o['sigma'],o['plaintext'])==ct;r['independent_reencryption']=True
  import m101_1175_readability as lm
  # Exact prior frozen model, copied into owned storage; never a search score.
  lm.G=G;lm.R=R
  for rel in ('lm27.npy','books/TRAIN11.txt','books/TRAIN84.txt'):
   dst=G/rel;dst.write_bytes((ROOT/'generated/m101_1175'/rel).read_bytes())
  r['A27v3_report_only']=lm.score(o['plaintext']);r['readable_candidate']=r['A27v3_report_only']['accepted_v3'];texts=[''.join(ABC[a] for a in row) for row in o['plaintext']];print('FULL_EYE_SAT_TEXT',json.dumps(texts),flush=True)
  if r['readable_candidate']:write(R/'ALERT1176.json',dict(text=texts,key=o['key'],sigma=o['sigma'],rule=cfg,score=r['A27v3_report_only'],commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True))
 rows=[];nulls=read(R/'PARENT_NULLS1176.json')['rows']
 for kind,base in [('iid',1176600300),('opening_conditioned',1176600400),('parent',1176300000)]:
  for i in range(4):
   c=read(ROOT/nulls[i]['path'])['ciphertext'] if kind=='parent' else random_packet(base+i,kind=='opening_conditioned');rr=call(dict(name=name,config=cfg,ct=c,first_death=True),600,f'w_eye_control_{kind}_{i}',True);rows.append(dict(kind=kind,seed=base+i,result=rr));write(R/'W_EYE1176.json',dict(route=route,eye=r,controls=rows))
 vals=[x['result']['first_death_cell'] for x in rows];e=r['first_death_cell'];rank=dict(less=sum(v<e for v in vals),equal=sum(v==e for v in vals),greater=sum(v>e for v in vals),total=len(vals)) if e is not None and all(v is not None for v in vals) else None;label='SURVIVAL_EXCESS' if rank and e>=max(vals)+20 else 'NO_EXCESS';write(R/'W_EYE1176.json',dict(route=route,eye=r,controls=rows,rank=rank,label=label));clock('stage4_complete',status=r['status'],first_death=e);checkpoint('stage4 widened Eye verdict and12matched first deaths')
if __name__=='__main__':main()
