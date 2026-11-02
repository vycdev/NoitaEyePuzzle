from common871 import *
from law871 import generate,SETTINGS,structural_null,prefix
import census871 as CS
from pipeline871 import *
from decision871 import *
import copy
def run():
 clock('controls_before');bridge=Bridge('controls');packets=[];checks=[]
 try:
  for i in range(8):
   for law in ['C1','G3L']:
    s=generate(SETTINGS[law][i%12],seed('control-source-v2',i,law),i);a=CS.measure(s['pt']);b=CS.measure(s['pt'],True);assert a==b;checks.append('known_grammar_literal_map')
    if law=='C1':
     definitions={n['id']:n['rhs']for n in s['nodes']};active=set()
     def expand(name):
      assert name not in active;active.add(name);out=[]
      for item in definitions[name]:out+=item['terminal']if 'terminal'in item else expand(item['ref'])
      active.remove(name);return out
     assert[expand('body:'+str(j))for j in range(9)]==s['pt'];checks.append('separate_grammar_expander')
    null=structural_null(s,i);assert list(map(len,null['pt']))==L and 'atom_multiset_hash'in null;checks.append('structural_null_full_phrase_multiset')
    for machine in ['I_ARC','K0P']:
     k=key(bridge,seed('control-key',i),s['A'],machine);p=packet(s,k,law,machine,871900000+i,i,'control');recount_packet(p);packets.append(p);checks.append('source_key_codec_decoder_detector_recount')
     if i<2:
      n=null_packet(p,i);recount_packet(n);packets.append(n);checks.append('759_null_path')
      sp=packet(dict(s,pt=null['pt']),k,law+'_STRUCTURAL',machine,871900000+i,i,'control');recount_packet(sp);packets.append(sp);checks.append('structural_null_source_to_final_report')
   # Anchor rows in the same actual final-label fixture; source/key path is real.
   for machine in ['I_ARC','K0P']:
    s=generate(dict(id='PROSE',law='PROSE'),seed('control-prose',i),i);p=packet(s,key(bridge,seed('control-key',i),s['A'],machine),'SB3L',machine,871900000+i,i,'control');recount_packet(p);packets.append(p)
  # Explicit three-copy grammar with its literal map known before detection.
  from law871 import book_for,lex
  book=book_for(0);lookup={c:i for i,c in enumerate(book['alphabet'])};phrase=[lookup[c]for c in ''.join(lex(book)[180:190])][:32];assert len(phrase)==32
  rng=random.Random(seed('explicit-known-grammar'));pt=[[rng.randrange(83)for _ in range(n)]for n in L];pre=prefix(rng,83)
  for body in range(9):pt[body][:len(pre[body])]=pre[body]
  starts={0:40,1:45,2:50}
  for body,at in starts.items():pt[body][at:at+32]=phrase
  expect=sorted((i,j,starts[j]-starts[i],starts[i],starts[i]+32)for i,j in itertools.combinations(starts,2));assert sorted(CS.literal_windows(pt))==expect
  rotate=[(x+1)%83 for x in range(83)];knownkey=dict(deck=list(range(83)),read=list(range(83)),actions=[rotate for _ in range(83)],S=rotate,d=0,kind='K0',guard=False)
  kp=packet(dict(pt=pt,A=83,language='en',book=book['book']),knownkey,'KNOWN_GRAMMAR','K0P',871999998,98,'control');recount_packet(kp)
  for i,j,d,s,t in expect:assert any(h['i']==i and h['j']==j and h['d']==d and h['s']<=s and h['t']>=t for h in kp['H'])
  packets.append(kp);checks.append('explicit_known_map_source_to_final_report')
  selected={'C1':SETTINGS['C1'][0]['id'],'G3L':SETTINGS['G3L'][0]['id']};ce={a:dict(NO_TEXT=False,confirmation=dict(events=dict(MAPX=dict(rate=0))),map_part=False)for a in selected.values()}
  baseline=reduce_packets(packets,ce,selected,dict(complete=True,powered=True));assert baseline['label']=='GRAMMAR_CANNOT';report=render(baseline);assert 'SB3L__I_ARC'in report
  faults=[]
  def full(name,mutator,check=None):
   pp=copy.deepcopy(packets);mutator(pp);bad=False
   if check:
    try:check(pp)
    except(AssertionError,ValueError):bad=True
   z=reduce_packets(pp,ce,selected,dict(complete=True,powered=True,failed_control=bad))
   assert z['label']=='FAILED_CONTROL',(name,z['label']);assert render(z).startswith('Label: FAILED_CONTROL');faults.append(dict(name=name,label=z['label'],report_sha256=digest(render(z))))
  # A synthetic canary represents a forbidden position dependency. Actual Eye
  # coordinates never enter either real or planted generator.
  leaked=generate(SETTINGS['C1'][0],seed('forbidden-input-canary'),0);canary_position=35
  leaked['pt'][0][canary_position]=(leaked['pt'][0][canary_position]+1)%leaked['A'];leaked['generator_inputs']=['synthetic Eye-position canary']
  lp=packet(leaked,key(bridge,seed('canary-key'),leaked['A'],'I_ARC'),'C1','I_ARC',871999997,97,'control');recount_packet(lp)
  lz=reduce_packets(packets+[lp],ce,selected,dict(complete=True,powered=True));assert lz['label']=='FAILED_CONTROL';faults.append(dict(name='Eye_position_dependency_canary',label=lz['label'],report_sha256=digest(render(lz))))
  full('confinement_miscount',lambda p:p[0]['row'].update(confinement=.123),lambda p:recount_packet(p[0]))
  full('null_matched_wrong_law',lambda p:next(q['row']for q in p if q['row']['null_law']is not None).update(null_law='OTHER_LAW'))
  full('confirmation_selection',lambda p:None,lambda p:choose([dict(half='confirmation',setting='C1_2_4_0',MAPX=True,MF=True)]))
  # Exact raw-cycle observer challenge at >69 is built from a legal deck-pull
  # source path: six bodies share one contiguous synthetic public-book phrase.
  from law871 import book_for,lex
  b=book_for(0);text=''.join(lex(b)[100:110]);lookup={c:i for i,c in enumerate(b['alphabet'])};run=[lookup[c]for c in text][:45]
  pt=generate(dict(id='PROSE',law='PROSE'),seed('planted-closure'),0)['pt']
  for i in range(6):pt[i][40:85]=run
  # Identity actions give an independently charted substitution control; d0.
  k=dict(deck=list(range(83)),read=list(range(27)),S=list(range(83)),actions=[list(range(83))for _ in range(27)],d=0,kind='K0',guard=False)
  planted=packet(dict(pt=pt,A=27,language='en',book=b['book']),k,'PLANTED','K0P',871999999,99,'control')
  # Separate per-body output charts are a known-map observer control, retaining
  # the real encoder and separately checked inverse before this covariance.
  for i,row in enumerate(planted['S']):planted['S'][i]=[(x+7*i)%83 for x in row]
  rr,hh=M.measure(planted['S']);augment(planted['S'],rr,hh);planted['H']=hh;planted['row'].update(rr,packet_hash=digest(planted['S']));recount_packet(planted)
  assert planted['row']['closures']>69,planted['row']['closures']
  pp=copy.deepcopy(packets)+[planted];pp[-1]['row']['closures']=69
  try:recount_packet(pp[-1]);raise RuntimeError('capped counter escaped')
  except AssertionError:bad=True
  zz=reduce_packets(pp,ce,selected,dict(complete=True,powered=True,failed_control=bad));assert zz['label']=='FAILED_CONTROL';faults.append(dict(name='capped_raw_closure',true=planted['row']['closures'],mutated=69,label=zz['label'],report_sha256=digest(render(zz))))
  # Positive routing controls cover every scientific final label using the same
  # finalizer, and all input faults have traversed physical packets above.
  routed=[]
  for want in ['FAILED_CONTROL','INCOMPLETE','UNPOWERED','GRAMMAR_JOINS','MAP_ONLY','GRAMMAR_CANNOT','GRAMMAR_MIXED']:
   cc=copy.deepcopy(ce);mm={};state=dict(complete=True,powered=True)
   if want=='FAILED_CONTROL':state['failed_control']=True
   elif want=='INCOMPLETE':state['complete']=False
   elif want=='UNPOWERED':state['powered']=False
   elif want in ('GRAMMAR_JOINS','MAP_ONLY'):cc[selected['C1']]['map_part']=True;mm['C1__I_ARC']=dict(machine_part=want=='GRAMMAR_JOINS')
   elif want=='GRAMMAR_MIXED':cc[selected['C1']]['confirmation']['events']['MAPX']['rate']=.02
   got=verdict(cc,mm,selected,state);assert got==want;routed.append(got)
  write(D/'DEPENDENCY_PINS.json',dict(node=bridge.call(kind='pins'),public_books=dict(path=str(BOOKPATH),sha256=sha(BOOKPATH))))
  write(D/'CONTROLS.json',dict(status='PASS',checks=dict(collections.Counter(checks)),packets=len(packets),faults=faults,labels=routed,baseline_label=baseline['label'],known_map_raw_closures=planted['row']['closures'],canary='Synthetic forbidden-input canary only; no actual Eye coordinate enters a generator'))
  checkpoint('controls_complete',packets=len(packets),faults=len(faults));checkpoint('laws_complete',elapsed_laws_s=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds())
 finally:bridge.close()
if __name__=='__main__':run()
