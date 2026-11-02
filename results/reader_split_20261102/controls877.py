from study877 import *

def fixture(target):
 # Saved complete row fixtures exercise the production first-match rule.
 rs=[];n=1024
 for text in TEXTS:
  for cell in CELLS:
   rate=300 if cell=='111'else 0
   if target=='NAMING_SUFFICES'and cell=='001':rate=250
   if target=='K0_FRAME_KEEPS'and cell=='101':rate=250
   if target=='READER_MIXED'and cell in ['001','101']:rate=140
   for i in range(n):rs.append(dict(id=cell+'_'+text,trial=i,index=i,language='en'if i%2==0 else'fi',source_hash='fixture_'+text,LATE5=i<rate,CMm5=i<rate//5,packet_hash=cell+'_'+text+'_'+str(i)))
   for i in range(512):rs.append(dict(id=cell+'_'+text+'_NULL',parent_id=cell+'_'+text,trial=i,index=i,language='en'if i%2==0 else'fi',source_hash='fixture_'+text,LATE5=False,CMm5=False,parent_hash=cell+'_'+text+'_'+str(i)))
 z=primitives(rs);flags={}
 if target=='FAILED_CONTROL':flags['controls']=False
 if target=='INCOMPLETE':flags['complete']=False
 if target=='UNPOWERED':flags['powered']=False
 if target=='NOT_BUILT':flags['built']=False
 got=decide(z,**flags);assert got==target,(target,got);return dict(target=target,got=got,flags=flags,primitives=z)

def run_controls():
 checkpoint('controls_faults_before');tic=time.monotonic();records=list(lines(G/'controls/part0/packets.jsonl'));clean=finalize(records,powered=False);assert clean['label']=='UNPOWERED'and clean['error']is None,clean
 parents=[p for p in records if not p['control']];p0=next(p for p in parents if p['id']=='111_SB3L');results={};saved=[]
 def test(name,p):
  z=finalize([p],powered=False);assert z['label']=='FAILED_CONTROL'and z['error'],(name,z);results[name]=dict(label=z['label'],reason=z['error']);saved.append(dict(fault=name,packet=p,result=z))
 p=copy.deepcopy(p0);p['key']['d']=0;test('rotation_at_delay0',p)
 p=copy.deepcopy(p0);p['key']['S']=copy.deepcopy(next(p for p in parents if p['id']=='000_SB3L')['key']['S']);test('frame_swapped',p)
 p=copy.deepcopy(p0);p['key']['read']=copy.deepcopy(next(p for p in parents if p['id']=='000_SB3L')['key']['read']);test('bank_swapped',p)
 p=copy.deepcopy(p0);p['wrong_shift']=True;test('wrong_shift_decoder',p)
 p=copy.deepcopy(p0);p['key'].update(actions=[list(range(83))for _ in p['key']['read']],S=list(range(83)),guard=False)
 p['S']=[[p['key']['deck'][p['key']['read'][a]]for a in body]for body in p['pt']];p['row']=observe(p['S']);assert p['row']['doubles']>0;test('legality_dropped',p)
 cap=next((p for p in parents if p['row']['closures']>69),None)
 if cap is None:
  # Repeated identical synthetic ciphertext bodies create a closure-rich real packet.
  cap=copy.deepcopy(p0);seq=cap['S'][0]*2;cap['S']=[seq[:n]for n in L];cap['row']=observe(cap['S'])
 assert cap['row']['closures']>69
 p=copy.deepcopy(cap);p['row']['closures']=69;test('closure_capped',p)
 p=copy.deepcopy(p0);p['text_selected_on_outcome']=True;test('text_chosen_on_outcome',p)
 p=copy.deepcopy(p0);p['build_status']='NOT_BUILT';p['row']['LATE5']=False;p['row']['CMm5']=False;test('not_built_zero',p)
 p=copy.deepcopy(next(p for p in records if p['control']));p['parent_id']='111_FSL'if p['parent_id']!='111_FSL'else'000_FSL';test('null_wrong_cell',p)
 with(G/'fault_fixtures.jsonl').open('w')as f:
  for x in saved:f.write(canon(x)+'\n')
 labels={target:fixture(target)for target in LABELS};write(G/'label_fixtures.json',labels)
 write(D/'CONTROLS.json',dict(passed=True,clean_label=clean['label'],faults=results,label_branches={k:v['got']for k,v in labels.items()},real_packets=len(records),seconds=time.monotonic()-tic));checkpoint('controls_complete',passed=True,seconds=time.monotonic()-tic)
if __name__=='__main__':run_controls()
