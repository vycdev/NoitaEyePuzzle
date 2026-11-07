"""One frozen actual-input legality/recovery call and twelve fixed comparisons."""
from lp1180_model import *
from lp1180_stage2 import make_null

def import_eye():
 p=ROOT/'generated/m101_1175/inputs/eye_once.json';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;write(G/'inputs/eye1180.json',dict(ciphertext=ct));return ct

def checkpins():
 f=read(R/'DECODER_FREEZE1180.json')
 for p in f['code']+f['binaries']+f['inherited_code']:assert pin(p['path'])==p,p

def main():
 clock('stage4_start');sel=read(R/'SELECTION1180.json')['selected'];cfg=read(R/f'{sel}_MODEL1180.json');gate=read(R/'OWNER_GATE1180.json');route='ONE_GATED_R_DECODE' if gate['status']=='PASS' and gate['rung']=='R' else 'CRIB_MENU_DRAFT' if gate['status']=='PASS' else 'UNGATED_LEGALITY_ONLY'
 write(R/'FREEZE1180.json',dict(route=route,model=cfg,decoder=pin(R/'DECODER_FREEZE1180.json'),gate=pin(R/'OWNER_GATE1180.json'),packet_sha256=SHA,eye_calls=1,eye_cap=900,control_cap=300,controls=dict(iid=list(range(1180600700,1180600704)),opening_conditioned=list(range(1180600800,1180600804)),parent=list(range(1180300000,1180300004))),label='SURVIVAL_EXCESS iff exact Eye firstdeath >= max(all12exactcontrolfirstdeaths)+20; else NO_EXCESS. Any needed unknown/censoredhorizon -> INDETERMINATE, no fabricatedrank.',known='Allnine lengths, openings, mask,83labels,no doubles, copycores areprior. No heldout ninth-messageclaim.',readability='Any fullSAT key independently physically replayed/re-encrypted, report-onlyA27v3 under inheritedfrozenrule; exacttext/rule/commitALERT if accepted.',code=pin(ROOT/'scripts/lp1180_stage4.py')))
 if route=='CRIB_MENU_DRAFT':
  write(R/'CRIB_MENU_REQUEST_DRAFT1180.json',dict(selected=sel,rung=gate['rung'],paid_bits=cfg['total_paid_bits'],draft='For a later owner-directed task, select a concrete opening plaintext crib menu. No Eye crib guessed or actual-input decoder run here.'));write(R/'EYE1180.json',dict(route=route,status='UNRUN_CRIB_ONLY_GATE'));checkpoint('stage4 written crib request draft no Eye run');return
 checkpoint('FREEZE1180 before one actual input call and fixed12control comparisons');checkpins();ct=import_eye();r=call(dict(config=cfg,ct=ct,first_death=True),900,'eye_once');fulltext=None
 if r['status']=='SAT':
  o=read(ROOT/r['output']['path']);assert replay(cfg,o['key'],o['sigma'],o['plaintext'])==ct;r['independent_reencryption']=True;op=G/'outputs/eye_readability.json';m=child('scripts/lp1180_readability.py',[ROOT/r['output']['path'],op],60,'eye_readability');assert m['reason']=='EXIT';r['A27v3_report_only']=read(op);r['readable_candidate']=read(op)['accepted_v3'];fulltext=[''.join(ABC[a] for a in row) for row in o['plaintext']];print('FULL_EYE_SAT_TEXT',json.dumps(fulltext),flush=True)
  if r['readable_candidate']:write(R/'ALERT1180.json',dict(exact_text=fulltext,key=o['key'],sigma=o['sigma'],rule=cfg,readability=r['A27v3_report_only'],commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True))
 rows=[]
 for kind,base in [('iid',1180600700),('opening_conditioned',1180600800),('parent',1180300000)]:
  for i in range(4):
   if kind=='parent':p=make_null(ct,base+i,f'eye_parent_{i}');cc=read(ROOT/p['path'])['ciphertext']
   else:cc=random_packet(base+i,kind=='opening_conditioned');p=None
   rr=call(dict(config=cfg,ct=cc,first_death=True),300,f'eye_control_{kind}_{i}');rows.append(dict(kind=kind,seed=base+i,parent_packet=p,result=rr));write(R/'EYE1180.json',dict(route=route,eye=r,controls=rows,fulltext=fulltext))
 vals=[x['result']['first_death_cell'] for x in rows];e=r['first_death_cell'];rank=dict(less=sum(v<e for v in vals),equal=sum(v==e for v in vals),greater=sum(v>e for v in vals),total=12) if e is not None and all(v is not None for v in vals) else None;label=('SURVIVAL_EXCESS' if e>=max(vals)+20 else 'NO_EXCESS') if rank else 'INDETERMINATE';write(R/'EYE1180.json',dict(route=route,eye=r,controls=rows,rank=rank,label=label,fulltext=fulltext,scope='Exact frozen-family legality only; no broad cipher exclusion. Ungated route supplies no plaintext recovery claim.'));clock('stage4_complete',status=r['status'],first_death=e,label=label);checkpoint('stage4 one Eye verdict and twelve matched survival comparisons')
if __name__=='__main__':main()
