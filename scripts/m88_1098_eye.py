"""One owner-gated Eye sweep per frozen small-key puzzle family."""
from m88_1098_campaign import *
defs(ROOT/'scripts/bs1094_eye.py',{'load_eye'},globals())
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def eye(name):
 clock('stage3_eye_before',family=name);gp=R/f'{name}_GRADE1098.json';pushed(gp);assert read(gp)['passed'];guard=R/f'{name}_EYE_ACCESS1098.json';assert not guard.exists(),'Sole family Eye authorization already consumed'
 f=read(R/f'{name}_FREEZE1098.json');write(R/f'{name}_EYE_FREEZE1098.json',dict(before_parent_access=True,family=name,gate=pin(gp),family_freeze=pin(R/f'{name}_FREEZE1098.json'),parent_sweeps=1,null_seeds=[1098050000+100*NAMES.index(name)+k for k in range(4)],packet_sha256=PACKET_SHA,prediction='At least one complete legal all-nine-body class in this exact finite-key family; all nine structural facts already known, no copied-plaintext equality constraints used.',same_settings=True,readout='Per-member EMPTY,CLASSES orUNRESOLVED counts; all complete legalclasses if<=5, else top5 under frozenEnglishselector. Independent all-witness reencryption; A27v3reportonly.',wrapper=pin(Path(__file__))))
 checkpoint(name+' freeze sole gated Eye sweep and four parent-null sweeps')
 write(guard,dict(status='READING_AFTER_GATE',parent_sweeps=0));ct,source=load_eye();ip=G/f'inputs/{name}_eye.json';write(ip,dict(ciphertext=ct));nulls=[]
 for k,seed in enumerate(read(R/f'{name}_EYE_FREEZE1098.json')['null_seeds']):
  child,cert=make_null(member(name,f['member_keys'][0]),ct,seed);np_=G/f'inputs/{name}_eye_null{k}.json';cp=R/f'{name}_EYE_NULLCERT{k}_1098.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=k,seed=seed,input=pin(np_),certificate=pin(cp)))
 write(R/f'{name}_EYE_NULL_INPUT_SEAL1098.json',dict(parent=pin(ip),rows=nulls,before_calls=True));checkpoint(name+' seal four strict Eye-parent null inputs')
 results=[]
 for row in nulls:results.append(dict(i=row['i'],sweep=sweep(name,read(ROOT/row['input']['path'])['ciphertext'],f'{name}_eye_null{row["i"]}')))
 write(R/f'{name}_EYE_NULL_OUTPUT_SEAL1098.json',dict(rows=results,before_parent_sweep=True));checkpoint(name+' seal four whole-key null sweeps before parent')
 silent=all(all(r['call']['status']=='COMPLETE' and r['call']['classes']==0 for r in sweep_rows(q['sweep'])) for q in results)
 if not silent:
  write(guard,dict(status='BLOCKED_BY_NULL',parent_sweeps=0));write(R/f'{name}_EYE1098.json',dict(family=name,verdict='UNRESOLVED_NULL',parent_sweeps=0));checkpoint(name+' record null-blocked Eye status');return
 write(guard,dict(status='PARENT_SWEEP_STARTED',parent_sweeps=1,source=source));sw=sweep(name,ct,f'{name}_eye_parent');write(R/f'{name}_EYE_CLASS_SEAL1098.json',dict(sweep=sw,before_readout=True));write(guard,dict(status='SEALED',parent_sweeps=1,source=source));checkpoint(name+' seal sole complete-key Eye sweep before readout')
def readout(name):
 clock('stage3_readout_before',family=name);p=R/f'{name}_EYE_CLASS_SEAL1098.json';pushed(p);sw=read(p)['sweep'];cards=[];ns=dict(globals(),ALPH=ABC,_MODEL=None);defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns)
 for row in sweep_rows(sw):
  call=row['call']
  if call['status']!='COMPLETE' or not call['classes']:continue
  obj=read(ROOT/call['output']['path']);sel,order=ranked(obj,f'{name}_eye_member{row["key"]}');ct=read(ROOT/call['input']['path'])['ciphertext'];m=member(name,row['key']);top=[]
  for i in order[:5]:
   w=obj['witnesses'][i];replay_witness(m,ct,w,physical(m,ct));text=[''.join(ABC[a] for a in body) for body in w['text']];card=ns['features'](w['text']);top.append(dict(plaintext=text,naming=w['naming'],A27_v3=card,exact9body_reencryption=True));print('EYE_CLASS',name,row['key'],canon(text),canon(card),flush=True)
  cards.append(dict(key=row['key'],selection=sel,printed='ALL' if len(order)<=5 else 'TOP5',top5=top))
 rp=G/f'outputs/{name}_eye_readout.json';write(rp,dict(rows=cards));status=sw['status_counts'];verdict='UNRESOLVED' if status.get('UNRESOLVED',0) else 'EYE_CLASSES' if status.get('NONEMPTY',0) else 'EYE_EMPTY';write(R/f'{name}_EYE1098.json',dict(family=name,verdict=verdict,parent_sweeps=1,members=len(sweep_rows(sw)),status_counts=status,readout=pin(rp),sweep=sw,A27_v3_report_only_passes=sum(c['A27_v3']['accepted_v3'] for r in cards for c in r['top5'])));clock('stage3_family_complete',family=name,verdict=verdict,status_counts=status);checkpoint(name+' sole Eye sweep '+verdict)
def summary():
 names=read(R/'GATES1098.json')['gated'];rows=[read(R/f'{name}_EYE1098.json') for name in names];write(R/'EYE_SUMMARY1098.json',dict(rows=rows,gated=names,parent_sweeps=sum(r['parent_sweeps'] for r in rows),no_eye_solver_replay=True));clock('stage3_complete',gated=names);checkpoint('stage3 complete gated family Eye sweeps')
if __name__=='__main__':
 if len(sys.argv)==2:globals()[sys.argv[1]]()
 else:globals()[sys.argv[1]](sys.argv[2])
