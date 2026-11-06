"""Exactly one Eye naming/selection sweep per freshly gated open family."""
from ph1102_gate import *

def freeze():
 clock('stage4_freeze_before');f=read(R/'GATE_FREEZE1102.json');passed=[]
 for fam in f['gate_families']:
  p=R/f'{fam}_GRADE1102.json';pushed(p)
  if read(p)['passed']:passed.append(fam)
 assert passed
 write(R/'EYE_FREEZE1102.json',dict(before_naming_search=True,families=passed,member_subset=f['members'],gate_freeze=pin(R/'GATE_FREEZE1102.json'),gates=[pin(R/f'{fam}_GRADE1102.json') for fam in passed],parent=read(R/'EYE_NULL_INPUT_SEAL1102.json')['parent'],nulls=read(R/'EYE_NULL_INPUT_SEAL1102.json')['nulls'],packet_budget_seconds=240,member_budget_seconds=30,class_cap=65536,selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),readout='Complete legal union only, unchanged1076ranking and top5;A27v3reportonly; UNRESOLVEDneverlanguage-ranked. ExactlyoneEyeandfourstrictparent-null sweeps per passedfamily. Natural text stopTier1; no solve claim.',script=pin(Path(__file__))))
 checkpoint('stage4 seal one Eye sweep per newly gated family before naming access')

def eye(fam):
 clock('stage4_family_before',family=fam);fp=R/'EYE_FREEZE1102.json';pushed(fp);f=read(fp);assert fam in f['families'];guard=R/f'{fam}_EYE_ACCESS1102.json';assert not guard.exists();write(guard,dict(status='NAMING_SWEEP_STARTED',Eye_sweeps=1))
 members=[e for e in read(ROOT/f['member_subset']['path']) if e['member']['family']==fam];rows=[]
 for label,p in [(f'null{x["i"]}',x['input']) for x in f['nulls']]+[('Eye',f['parent'])]:
  clock('stage4_packet_before',family=fam,packet=label);ct=read(ROOT/p['path'])['ciphertext'];sw=sweep(ct,members,f'{fam}_Eye_{label}',budget=240);rows.append(dict(packet=label,sweep=sw));clock('stage4_packet_complete',family=fam,packet=label,classes=sw['legal_classes'],unresolved=sw['unresolved'])
 write(R/f'{fam}_EYE_OUTPUT_SEAL1102.json',dict(rows=rows,before_readout=True));write(guard,dict(status='NAMING_SWEEP_SEALED',Eye_sweeps=1,null_sweeps=4));checkpoint(f'stage4 seal sole {fam} Eye and four null naming sweeps before readout')

def readout(fam):
 clock('stage4_readout_before',family=fam);p=R/f'{fam}_EYE_OUTPUT_SEAL1102.json';pushed(p);rows=read(p)['rows'];cards=[]
 # Exact old public v3 training text, never fetched or changed.
 ns=dict(globals(),ALPH=ABC,_MODEL=None);defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns)
 for bid in [11,84]:
  src=ROOT/f'generated/bs1094/books/A27_{bid}.txt';dst=G/f'books/A27_{bid}.txt';assert src.exists();dst.write_bytes(src.read_bytes())
 for row in rows:
  sw=row['sweep'];sel=sw['selection'];top=[]
  if sel['status']=='SELECTED':
   selected=read(ROOT/sel['selected']['path']);ct=read(ROOT/(read(R/'EYE_FREEZE1102.json')['parent']['path'] if row['packet']=='Eye' else next(x['input']['path'] for x in read(R/'EYE_FREEZE1102.json')['nulls'] if row['packet']=='null'+str(x['i']))))['ciphertext']
   for w in selected['top5']:
    replay_witness(w['member'],ct,w,physical(w['member'],ct));text=[''.join(ABC[a] for a in body) for body in w['text']];v3=ns['features'](w['text']);top.append(dict(plaintext=text,naming=w['naming'],member=w['member'],A27_v3=v3,exact9body_reencryption=True));print('EYE_TOP',fam,row['packet'],canon(text),canon(v3),flush=True)
  cards.append(dict(packet=row['packet'],legal_classes=sw['legal_classes'],unresolved=sw['unresolved'],member_statuses=sw['member_statuses'],top5=top))
 out=G/f'outputs/{fam}_Eye_readout.json';write(out,dict(rows=cards));write(R/f'{fam}_EYE1102.json',dict(rows=[{k:v for k,v in c.items() if k!='top5'} for c in cards],readout=pin(out),report_only_v3_accepts=sum(w['A27_v3']['accepted_v3'] for c in cards for w in c['top5']),Eye_sweeps=1));clock('stage4_complete',family=fam);checkpoint(f'stage4 report {fam} legal classes, unresolved counts and top five texts')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:globals()[sys.argv[1]](sys.argv[2])
