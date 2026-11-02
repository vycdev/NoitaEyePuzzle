from study879 import *

def fixture(target,part):
 rs=[];selected=['G0W3','G1W3','G2W3'];n=1024
 cells=ACELLS if part=='A'else selected+['G3W3']
 for text in TEXTS:
  for c in cells:
   late=300 if(c.endswith('W1')if part=='A'else c=='G3W3')else 0
   joint=2
   if part=='A':
    if target=='TAPE_ONLY'and c.endswith('W0'):late=200
    if target=='K_SUFFICES'and c.endswith('K1'):late=250
    if target=='TAPE_MIXED'and c.endswith('K1'):late=120
   else:
    if target in ['ESCAPES','ESCAPES_JOINT']and c in selected:late=250
    if target=='DELAY_MIXED'and c in selected:late=120
    if target=='ESCAPES_JOINT'and c in selected:joint=40
   for i in range(n):rs.append(dict(id=c+'_'+text,trial=i,index=i,stage='confirmation'if part=='B'else'mainA',language='en'if i%2==0 else'fi',source_hash='fixture_'+text,LATE5=i<late,CMm5=i<late//5,JOINT51=i<joint,packet_hash=c+'_'+text+'_'+str(i)))
   for i in range(512):rs.append(dict(id=c+'_'+text+'_NULL',parent_id=c+'_'+text,trial=i,index=i,language='en'if i%2==0 else'fi',source_hash='fixture_'+text,LATE5=False,CMm5=False,JOINT51=False,parent_hash=c+'_'+text+'_'+str(i)))
 z=primitive(rs,part,selected);flags={}
 for name,arg in [('FAILED_CONTROL','controls'),('INCOMPLETE','complete'),('UNPOWERED','powered'),('DELAY_CANNOT_REACH','reachable')]:
  if target==name:flags[arg]=False
 got=decide(z,part,selected,**flags);assert got==target,(part,target,got)
 return dict(target=target,got=got,part=part,flags=flags,primitives=z)

def run():
 checkpoint('controls_faults_before');tic=time.monotonic();records=list(lines(G/'controls/part0/packets.jsonl'));parents=[p for p in records if not p['control']]
 clean=finalize(records,'A',powered=False);assert clean['label']=='UNPOWERED'and clean['error']is None,clean
 p0=next(p for p in parents if p['id']=='A1W1_SB3L');results={};saved=[]
 def test(name,ps,**kw):
  z=finalize(ps,'A',powered=False,**kw);assert z['label']=='FAILED_CONTROL'and z['error'],(name,z)
  results[name]=dict(label=z['label'],reason=z['error']);saved.append(dict(fault=name,packets=ps,result=z))
 p=copy.deepcopy(p0);p['wrong_window']=True;test('decoder_window_off_one',[p])
 # Unequal d,w makes this a live fault, not a no-op at G33.
 s={k:p0[k]for k in ['trial','index','language','book','pt','source_hash','plan_hash']}
 p=packet(s,configure(p0['key'],1,3),'G1W3_SB3L','controls');validate_packet(p);p['swap_delay_window']=True;test('delay_window_swapped',[p])
 a=next(p for p in parents if p['id']=='A1K0_SB3L');k=copy.deepcopy(next(p for p in parents if p['id']=='A1K1_SB3L'and p['trial']!=a['trial'])['key'])
 p=packet({x:a[x]for x in ['trial','index','language','book','pt','source_hash','plan_hash']},k,'A1K1_SB3L','controls');test('paired_naming_different_tapes',[a,p])
 p=copy.deepcopy(p0);p['key'].update(actions=[list(range(83))for _ in p['key']['read']],S=list(range(83)),guard=False,window=0)
 p['S']=[[p['key']['deck'][p['key']['read'][a]]for a in b]for b in p['pt']];p['row']=observe(p['S']);assert p['row']['doubles']>0;test('bank_edge_doubles',[p])
 p=copy.deepcopy(next(p for p in parents if p['id']=='A1W0_SB3L'));p['guards']=1;test('guard_in_fixed_W',[p])
 cap=next((p for p in parents if p['row']['closures']>69),None)
 if cap is None:
  cap=copy.deepcopy(p0);seq=cap['S'][0]*2;cap['S']=[seq[:n]for n in L];cap['row']=observe(cap['S']);cap['row']['LATE5_first_fail']=first_fail(cap['row'])
 assert cap['row']['closures']>69
 p=copy.deepcopy(cap);p['row']['closures']=69;test('capped_closures',[p])
 test('selection_reads_confirmation',[p0],selection_rows=[dict(stage='confirmation')])
 p=copy.deepcopy(next(p for p in records if p['control']));p['parent_id']='A0K1_FSL'if p['parent_id']!='A0K1_FSL'else'A1K1_SB3L';test('wrong_null_cell',[p])
 p=copy.deepcopy(p0);p['row'].update(S2=96,LATE5=True);test('out_of_band_reaching',[p])
 with(G/'fault_fixtures.jsonl').open('x')as f:
  for q in saved:f.write(canon(q)+'\n')
 branches={part:{label:fixture(label,part)for label in(LABEL_A if part=='A'else LABEL_B)}for part in ['A','B']};write(G/'label_fixtures.json',branches)
 write(D/'CONTROLS.json',dict(passed=True,clean_label=clean['label'],faults=results,branches={part:{k:v['got']for k,v in br.items()}for part,br in branches.items()},clean_packets=len(records),seconds=time.monotonic()-tic,guard_scope='Fixed K guards are legal; unexpected fixed-name guard is tested on W.'))
 checkpoint('controls_complete',passed=True,seconds=time.monotonic()-tic)
if __name__=='__main__':run()
