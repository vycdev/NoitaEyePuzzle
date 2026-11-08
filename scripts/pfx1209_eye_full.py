"""One pushed-freeze Eye call per design, with equal-cap structural parents."""
from pfx1209_campaign import *
from pfx1209_parent import parent_null
from pfx1209_readability import score
def freeze_eye(names,mode):
 clock('Eye_freeze_'+mode);auxiliary()
 if mode=='GATED_R':
  assert len(names)==1 and read(R/('GATE1209_'+names[0]+'.json'))['status']=='PASS'
 f=dict(target_controller=pin(Path(__file__)),boundary_method='No additional prefix fitting pass: bracket from a physical certified prefix and full-packet SAT/UNSAT/CAPPED status.',mode=mode,designs=names,models=[CFGS[n]for n in names],rung='R'if mode=='GATED_R'else'legality only',cap=3600 if mode=='GATED_R'else 1800,null_count=4 if mode=='GATED_R'else 2,null_cap_equal=True,parent_seeds={n:[1209600000+100*NAMES.index(n)+i for i in range(4 if mode=='GATED_R'else 2)]for n in names},Eye_call_count_per_design=1,packet_source_candidates=['generated/rg1199/inputs/Eye_cached.json','generated/m106_1204/inputs/Eye_cached.json'],expected_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_lengths=L,packet_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],framing='A27, free shared83glyph naming, independent body resets, AF/Prouhet host; pre49common charts, post49body charts and inherited alignments; emit using prior state, advance after emit; states from cells0..23 frozen afterward.',null_law='1204strengthened1199; first49allbodies/openings/detectedisomorphs/borders/histograms/doublebound locked, >=30changes, no outcome filtering',prior_exposure='Published all-nine openings/mask/copied spans/12features, replacement admissions, old1204legality cap; no held-out Eye claim.',unexamined='Full legal existence under each frozen design; exact full rejection if enumeration finishes, otherwise unresolved cap. No semantic claim from feature admission.',readability='Frozen A27v3 report-only plus literal inspection; stop immediately on readable Eye text and report exactly.',Eye_bytes_read=False)
 title='FREEZE1209_'+names[0]if mode=='GATED_R'else'FREEZE1209L'
 if mode=='GATED_R':
  index=read(R/'FREEZE1209.json')if(R/'FREEZE1209.json').exists()else dict(utc=utc(),per_design={})
  index['per_design'][names[0]]=dict(freeze_file=title+'.json',protocol=f);dump('FREEZE1209',index)
 freeze(title,f);return title
def eye(title,continue_after_inspection=False):
 clock('Eye_access_after_pushed_freeze');f=verify(title);assert pin(Path(__file__))==f['target_controller'];ep=G/'inputs/Eye_cached.json'
 if not ep.exists():
  source=next((ROOT/p for p in f['packet_source_candidates']if(ROOT/p).exists()),None);assert source is not None,'EXTERNAL_DATA_BLOCKER: known published Eye cache absent'
  raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==f['expected_packet_sha256'];ep.write_bytes(raw);dump('EYE_ACCESS1209',dict(utc=utc(),source=str(source.relative_to(ROOT)),packet=pin(ep),freeze=pin(R/(title+'.json')),freeze_pushed_before_access=True,one_import=True))
 packet=read(ep);ct=packet.get('ct',packet.get('ciphertext'));assert list(map(len,ct))==L;entries=[];packets={}
 for name in f['designs']:
  tag='Eye_'+name;packets[tag]=ct;entries.append((tag,dict(config=CFGS[name],ct=ct,frontier=0),f['cap']))
  for i,seed in enumerate(f['parent_seeds'][name][:f['null_count']]):
   p=parent_null(ct,seed);assert p['status']=='PASS';tag=f'Eye_{name}_parent{i}';packets[tag]=p['ciphertext'];write(G/f'inputs/{tag}_parent.json',p);entries.append((tag,dict(config=CFGS[name],ct=p['ciphertext'],frontier=0),f['cap']));dump('PARENT_CERT_'+tag,dict(seed=seed,artifact=pin(G/f'inputs/{tag}_parent.json'),certificate=p['certificate']))
 dump('EYE_INPUT_SEAL_'+f['mode']+'_'+'_'.join(f['designs']),dict(utc=utc(),freeze=pin(R/(title+'.json')),entries=[dict(tag=e[0],cap=e[2],input_sha256=hashlib.sha256(json.dumps(e[1],sort_keys=True).encode()).hexdigest())for e in entries],all_before_search=True))
 rows=[];receipt=('EYE1209_'+f['designs'][0])if f['mode']=='GATED_R'else'EYE_LEGALITY1209'
 # The actual Eye is inspected before any subsequent solver wave. Parent
 # controls can then run two per wave. This permits immediate readable stop.
 groups=[]
 for name in f['designs']:
  ee=[e for e in entries if e[0]=='Eye_'+name or e[0].startswith('Eye_'+name+'_parent')];groups.append(ee[:1]);groups.extend([ee[j:j+2]for j in range(1,len(ee),2)])
 for group in groups:
  if remaining()<max(e[2]for e in group)+1200:
   rows.extend(dict(tag=e[0],status='NOT_RUN_TIME_LIMIT',reason='Full frozen cap plus20minute reserve cannot fit')for e in group);continue
  if not any((R/f'SEAL_{e[0]}.json').exists()for e in group):outs=calls(group,'Eye_'+f['mode'])
  else:
   outs=[]
   for e in group:
    seal=R/f'SEAL_{e[0]}.json'
    if seal.exists():
     ss=read(seal);assert ss['output']and pin(ROOT/ss['output']['path'])==ss['output'];outs.append(read(ROOT/ss['output']['path']))
    else:outs.extend(calls([e],'Eye_'+f['mode']))
  for e,o in zip(group,outs):
   tag,spec,cap=e;cfg=spec['config'];depth=replay_prefix(o,cfg,spec['ct']);
   if depth==0:
    # Free shared naming gives a legal one-cell BOS witness independently
    # of the result of the full-packet search. Export and physically replay it.
    k,sig=draw(1209000199,cfg);pt=[[0]];old=encode(cfg,k,sig,pt)[0][0];g=spec['ct'][0][0];i,j=sig.index(old),sig.index(g);sig[i],sig[j]=sig[j],sig[i];assert replay(cfg,k,sig,pt)==[[g]];write(G/f'outputs/{tag}_BOS_witness.json',dict(key=k,sigma=sig,plaintext=pt,ciphertext=[[g]]));depth=1
   row=dict(tag=tag,name=cfg['name'],status=o['status'],seconds=o['seconds'],global_settings=o.get('global_settings'),certified_prefix=depth,first_death_bracket=[depth+1,1027 if o['status']=='UNSAT'else 1028],first_death_cell=o.get('first_death_cell'),complete=o.get('complete',False),readable=False)
   if o.get('first_death_cell')is not None:row['first_death_bracket']=[o['first_death_cell']]*2
   if o['status']=='SAT':
    valid(o,cfg,spec['ct']);row['first_death_bracket']=[1028,1028];row['physical_reencryption']=True;row['readability']=score(o['plaintext']);row['readable']=row['readability']['accepted_v3'];row['plaintext']=[''.join(ABC[a]for a in r)for r in o['plaintext']];write(G/f'outputs/{tag}_selected.json',o)
   rows.append(row);dump(receipt,dict(utc=utc(),mode=f['mode'],rows=rows,readable_Eye=any(r.get('readable')and'_parent'not in r['tag']for r in rows),legality_only_no_recovery_credit=f['mode']!='GATED_R'))
   if o['status']=='SAT'and'_parent'not in tag and(row['readable']or not continue_after_inspection):
    checkpoint('Eye full SAT for immediate literal inspection '+cfg['name']);print(json.dumps(dict(STOP_FOR_LITERAL_INSPECTION=row)),flush=True);return 'INSPECT'
  checkpoint('frozen '+f['mode']+' sealed comparison wave')
 clock('Eye_stage_complete');return 'COMPLETE'
if __name__=='__main__':
 if sys.argv[1]=='freeze':print(freeze_eye(sys.argv[3:],sys.argv[2]))
 elif sys.argv[1]=='run':eye(sys.argv[2],'--continue-after-inspection'in sys.argv)
