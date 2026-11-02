"""Fault rehearsal through the physical row, final-label and report path."""
from common875 import *
from protocol875 import RW,RD,LABELS
from source_census875 import source,select_setting
from law875 import generate,book_for,lex
from stage1_875 import stream
from counter875 import card,tie_bins,tie_bins_independent
from pipeline875 import *
import decision875 as DEC
import sites875 as Sites
import copy
def run():
 clock('stage4_controls_before');start=time.monotonic();bridge=Bridge('controls');packets=[];faults=[];good=[]
 try:
  selected=read(D/'REVISION_SELECTION.json');specs={l:next(s for s in RW+RD if s['id']==x) for l,x in selected.items()}
  for index in range(2):
   trial=875900000+index;ss={l:source(s,trial*1000,index)[0] for l,s in specs.items()}
   for v in ['REAL','BIN','SHIFT','HALF','NONE']:ss[v]=Sites.generate(v,trial,index)
   for machine in ['I_ARC','K0P']:
    k=key(bridge,trial,ss['RW']['A'],machine)
    for law,s in ss.items():
     s=dict(s,law=law);p=packet(s,k,law,machine,trial,index,'controls');assert not DEC.audit(p,s);recount_packet(p);packets.append(p);good.append(law+'__'+machine)
     if law in ['RW','RD']:
      nn=null_packet(p,trial);assert not DEC.audit(nn);recount_packet(nn);packets.append(nn);good.append(law+'__'+machine+'_NULL')
  rows=[p['row'] for p in packets];base=DEC.reduce(rows,dict(complete=True,powered=True,faults=[]));assert base['label'] in LABELS;assert 'REAL__I_ARC' in DEC.render(base)
  def consume(name,pp,check=None):
   found=[]
   if check:
    try:check()
    except (AssertionError,ValueError) as e:found.append(str(e) or 'independent check rejected')
   for p in pp:found+=DEC.audit(p,p.get('control_source'))
   z=DEC.reduce([p['row'] for p in pp],dict(complete=True,powered=True,faults=found))
   assert z['label']=='FAILED_CONTROL',(name,found,z['label'])
   rendered=DEC.render(z);assert rendered.startswith('Label: FAILED_CONTROL')
   faults.append(dict(name=name,label=z['label'],faults=found,report_hash=digest(rendered)))
  # The passage-floor fault changes a real saved fresh row that otherwise passes.
  r=next(r for r in stream(G/'stage1/rows.jsonl') if r['MAPW'] and r['passages']<18)
  pp=copy.deepcopy(packets);pp[0]['row'].update({f:r[f] for f in ['R','J','M','largest','bodies_in_no_class','confinement','passages']});pp[0]['row']['MAPW']=card(r,passage_floor=True)
  consume('passages_floor_restored',pp)
  # A faulty lag counter reads exactly the same plaintext and shifts its bins.
  s=source(specs['RW'],875990001,0)[0];s.update(law='RW',tie_bins=tie_bins(s['pt'],1));assert s['tie_bins']!=tie_bins_independent(s['pt'])
  p=packet(s,key(bridge,875990001,s['A'],'I_ARC'),'RW','I_ARC',875990001,0,'control');p['control_source']=s;consume('tie_counter_lag_plus_one',packets+[p])
  # Actual synthetic forbidden dependency changes a letter before the real codec.
  for leak in ['site','lag']:
   s=source(specs['RW'],seed('canary',leak),0)[0];synthetic_table={'site':37,'lag':43};at=synthetic_table[leak];s['pt'][0][at]=(s['pt'][0][at]+1)%s['A'];s.update(law='RW',generator_inputs=['public book','synthetic '+leak+' table'])
   p=packet(s,key(bridge,875990002,s['A'],'I_ARC'),'RW','I_ARC',875990002,0,'control');p['control_source']=s;recount_packet(p);consume(leak+'_leaking_into_generator',packets+[p])
  Sites.setup();aa=Sites.ANCHORS
  moved=Sites.relocate(aa,'BIN',875990003);bad=list(moved);i,j,t=bad[0];bad[0]=(i,j,t+20)
  consume('relocation_wrong_bin',packets,lambda:Sites.verify_relocation(aa,bad,'BIN',875990003))
  bad=list(moved);i,j,t=bad[0];bad[0]=(i,(j+1)%9,t)
  consume('relocation_wrong_pair',packets,lambda:Sites.verify_relocation(aa,bad,'BIN',875990003))
  bad=sorted(aa,key=lambda h:(-sum(x[:2]==h[:2] for x in aa),h))[:len(aa)//2]
  consume('HALF_frequency_drop',packets,lambda:Sites.verify_relocation(aa,bad,'HALF',875990004))
  pp=copy.deepcopy(packets);next(p['row'] for p in pp if p['row'].get('null_law') is not None)['null_law']='WRONG'
  consume('null_wrong_law',pp)
  consume('selection_uses_confirmation',packets,lambda:select_setting([dict(half='confirmation',setting='bad',MAPW=True,tie_bins=[0]*5)]))
  # Six-copy book phrase exercises exact closure count through the real codec.
  b=book_for(0);lookup={c:i for i,c in enumerate(b['alphabet'])};run=[lookup[c] for c in ''.join(lex(b)[100:110])][:45];s=generate(dict(id='PROSE',law='PROSE'),seed('cycle-canary'),0)
  for i in range(6):s['pt'][i][40:85]=run
  k=dict(deck=list(range(83)),read=list(range(27)),S=list(range(83)),actions=[list(range(83)) for _ in range(27)],d=0,kind='K0',guard=False)
  p=packet(s,k,'KNOWN_CYCLE','K0P',875999999,0,'control')
  for i,row in enumerate(p['S']):p['S'][i]=[(x+7*i)%83 for x in row]
  rr,hh=M.measure(p['S']);augment(p['S'],rr,hh);p['H']=hh;p['row'].update(rr,packet_hash=digest(p['S']));recount_packet(p);assert rr['closures']>69
  pp=copy.deepcopy(packets)+[copy.deepcopy(p)];pp[-1]['row']['closures']=69
  consume('capped_closure_counter',pp,lambda:recount_packet(pp[-1]))
  # All ordered label branches use this same finalizer, after real path controls.
  routed=[]
  for want in LABELS:
   state=dict(complete=True,powered=True,faults=[]);sf=dict(map_part=False,no_map=False,revision_map={'RW':False,'RD':False});rr=copy.deepcopy(rows)
   if want=='FAILED_CONTROL':state['faults']=['canary']
   elif want=='INCOMPLETE':state['complete']=False
   elif want=='UNPOWERED':state['powered']=False
   elif want in ['REVISION_JOINS','MAP_ONLY']:sf['map_part']=True
   elif want=='NO_MAP':sf['no_map']=True
   if want=='REVISION_JOINS':
    sf['revision_map']['RW']=True;rr=[]
    for index in range(16):
     for c,event in [('RW__I_ARC',True),('REAL__I_ARC',True),('RW__I_ARC_NULL',False)]:rr.append(dict(cell=c,index=index,CMm5=event,LATE5=event))
   got=DEC.verdict(rr,state,sf);assert got==want,(want,got);routed.append(got)
  write(D/'CONTROLS.json',dict(status='PASS',seconds=time.monotonic()-start,real_cells=sorted(set(good)),packets=len(packets),faults=faults,labels=routed,cycle_witness=rr.get('closures') if isinstance(rr,dict) else p['row']['closures'],node_pins=bridge.call(kind='pins'),public_books=dict(path=str(BOOKPATH),sha256=sha(BOOKPATH)),half_test='seeded uniform subset; deterministic replay check, not a frequency ranking',source_canaries='Synthetic site and lag data only; no actual Eye coordinates entered a map-free generator'))
  checkpoint('controls_complete',seconds=time.monotonic()-start,faults=len(faults),packets=len(packets))
 finally:bridge.close()
if __name__=='__main__':run()
