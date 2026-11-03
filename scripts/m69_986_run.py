"""Frozen gate and one-pass Eye protocol controller for Marathon69 puzzle tables."""
from m69_986_common import *
from m69_986_native import Native
import m69_986_reference as V
import m69_986_source as S
from m69_986_screen import ranges
from m69_986_nulls import null904
from m69_986_nullcert import certificate

def freeze():
 clock('stage3_before');assert read(R/'PREFIX_FILTER_CONTROLS.json')['label']=='PASS'
 qs=read(R/'PROPOSALS986.json')['proposals'];pil={x['proposal']:x for x in read(R/'PILOT.json')['rows']};screen=read(R/'SCREEN.json')['rows'];selected=[];forecasts=[]
 # Reserve the new full letter-action proposal, then admit cheapest short rules.
 for j in [5,11,7,6]:
  if pil.get(j,{}).get('label')!='PILOT_PASS':continue
  ns=max(screen[j]['nanoseconds_per_seed'],pil[j]['seconds']/pil[j]['covered_seeds']*1e9);whole=ns*1e-9*qs[j]['seed_count'];gate=ns*1e-9*12*2**24;null=ns*1e-9*4*2**24
  proposed=forecasts+[dict(proposal=j,nanoseconds_per_seed=ns,whole_seconds=whole,gate_seconds=gate,eye_null_seconds=null)]
  if used()+1.2*sum(r['whole_seconds']+r['gate_seconds']+r['eye_null_seconds']for r in proposed)+600<=12000:
   selected.append(j);forecasts=proposed
 selected.sort(key=lambda j:next(x['whole_seconds']for x in forecasts if x['proposal']==j))
 assert 5 in selected,'New random-action machine must fit, or defer without substituting an unrelated sweep.'
 pins={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m69_986_*'))}
 protocol=dict(selected=selected,ids=[qs[j]['id']for j in selected],window_size=2**24,forecasts=forecasts,code_hashes=pins,binaries={n:sha(G/n)for n in ['sweep.dylib','null.dylib']},books=read(R/'SOURCES.json')['gate_books'],source_sha256=sha(R/'SOURCES.json'),pilot_sha256=sha(R/'PILOT.json'),proposal_sha256=sha(R/'PROPOSALS986.json'),gate_seeds=dict(source='986200000+100*j+i',key='986210000+100*j+i',offset='986220000+100*j+i',null='986230000+100*j+2*i+k'),eye_null_seeds='986900000+4*selected_order_index+i',full_seed_domains={qs[j]['id']:[qs[j]['seed_begin'],qs[j]['seed_end']]for j in selected},success_rule='>=3/4 exact unique complete plaintext recoveries (unique full keys make equivalence trivial), every surviving key exactly re-encrypts all9messages, no surviving wrong seed in any plant, all8matched structural null windows empty; capped outputs count failure; all12outputs sealed before each proposal grading.',same_per_seed_path='sweep986, including exact initial-deal reader rejection; no crib or language scoring; tables986/codec986 are replay only.',gate_cap_seconds_per_proposal=900,eye_sweep_rule='One whole half-open domain per gated proposal in selected order, identity naming only;4certified parent nulls on seededWwindows first; no new sweep after12000awake seconds. A checkpoint cap is EYE_PARTIAL with exact covered and remaining ranges.',labels=['EYE_EMPTY','EYE_PARTIAL','EYE_LOOSE','EYE_CANDIDATE'],eye_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',raw_adapter_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',frozen_before_gate_plants_and_eye=True)
 write(R/'FREEZE986.json',protocol)
 (R/'GATE986.md').write_text('# Marathon69 owner recovery gate\n\nThis protocol and FREEZE986.json must be committed and pushed before any gate plant exists. Selected proposals in order: '+', '.join(protocol['ids'])+'. All use A27 a-z then SPACE,9reset bodies, original c1 onward, and no crib or language rule. The sole key is the complete stated integer seed. All windows have W=16,777,216 seeds, circular at the frozen domain boundary.\n\nFour fresh sources per proposal are Gutenberg '+', '.join(map(str,protocol['books']))+'; exact IDs and normalized/space-collapsed hashes are disjoint from the committed958–985 inventory available at freeze, with forbidden long-job IDs inherited from982 metadata. Key/source/offset/null namespaces are fixed in FREEZE986.json. Seeds are uniform over the full domain and hidden at uniform offsets. The solver sees only proposal ID, ciphertext and window. This is procedural separation within one executor, not OS or human blinding.\n\nEvery plant must pass36/36 opening forks and18/18 shifted copies before solving. All4plant and8structural-null outputs are SHA-sealed before answers are read. At least3/4 must recover the exact1027-letter plaintext and seed, every surviving key must re-encrypt every message, no wrong seed may survive, and all nulls must be empty. Exact uniqueness makes residual equivalence trivial. Caps fail recovery credit. Each proposal has900seconds; no model/source/scorer tuning after reveal.\n\nThe per-seed native code, independent physical reference, source and null helpers and binaries are pinned in FREEZE986.json. Gate inputs use the same sweep986 path as the eventual Eye run.\n')
 (R/'EYE_RUN986.md').write_text('# Marathon69 single whole-domain Eye run\n\nPushed freeze and passing owner gate are prerequisites per proposal. Read the933 framed packet only after the pushed freeze; if its local cache is absent, use the exact933 adapter on the raw public messages once, authenticate raw b91075cf and framed92163ee3, drop c0, check9lengths/83labels/no-doubles/36forks. No other framing is permitted.\n\nBefore each parent sweep construct and independently certify4Eye-parent nulls at seeds986900000+4j+i, where j is the selected-order index; preserve per-body histograms, opening/fork values, no adjacent doubles, rich shifted isomorphs and their borders. Sweep each on aWwindow chosen uniformly by its seed. A null survivor is EYE_LOOSE and blocks that parent.\n\nFor every passing proposal in FREEZE986 order, sweep the entire paid half-open integer domain and identity naming exactly once. Key legality alone accepts complete1027-letter9reset texts; no crib, source, scorer or repair. Seal outputs, then independently decode and re-encrypt every survivor and print the full text. EYE_EMPTY means the complete domain yielded zero; EYE_PARTIAL gives exact covered ranges and draft remainder; EYE_LOOSE means a null/extra survivor; a sole valid survivor is EYE_CANDIDATE requiring Tier2. No new parent sweep starts after3h20; stop at an exact native checkpoint if awake/machine closeout reserves require it. No retry or changed convention is authorized.\n')
 write(R/'REQUEST_DRAFT_986.json',dict(submitted=False,slot='Only after joint_long_964; no request made',rows=[dict(id=q['id'],proposal=j,status=pil.get(j,{}).get('label','UNPILOTED'),seed_range=[q['seed_begin'],q['seed_end']],naming_menu=1,nanoseconds_per_seed=screen[j]['nanoseconds_per_seed'],full_domain_machine_hours=screen[j]['full_domain_seconds']/3600,required_next='Complete deferred pilot and frozen owner gate before any Eye sweep'if pil.get(j,{}).get('label')!='PILOT_PASS'else'Fresh frozen owner gate before one Eye sweep')for j,q in enumerate(qs)if j not in selected]))
 clock('stage3_checkpoint',selected=protocol['ids'],projected_machine_seconds=used()+sum(x['whole_seconds']+x['gate_seconds']+x['eye_null_seconds']for x in forecasts))

def verify_freeze():
 fr=read(R/'FREEZE986.json');push=read(R/'PUSHED_FREEZE.json');assert subprocess.check_output(['git','show',push['commit']+':results/marathon69_986_20261103/FREEZE986.json'])==(R/'FREEZE986.json').read_bytes()
 for p,h in fr['code_hashes'].items():assert sha(ROOT/p)==h,('FROZEN_CODE_MISMATCH',p)
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 assert sha(R/'SOURCES.json')==fr['source_sha256']
 for b in read(R/'SOURCES.json')['rows']:
  if 'normalized_sha256'in b:assert sha(G/'books'/f"A27_{b['book']}.txt")==b['normalized_sha256']
 return fr

def gate():
 fr=verify_freeze();clock('stage4_before');eng=Native();qs=read(R/'PROPOSALS986.json')['proposals'];results=[];allcerts=[]
 for j in fr['selected']:
  clock('gate_proposal_before',proposal=j+1);t=time.monotonic();assert not(G/'inputs'/f'gate_{j:02d}_0.json').exists(),'NO_GATE_RETRY';inputs=[]
  for i,bid in enumerate(fr['books']):
   src=S.packet('A27',bid,986200000+100*j+i);s=random.Random(986210000+100*j+i).randrange(qs[j]['seed_begin'],qs[j]['seed_end']);ct=V.codec(j,s,src['plaintext']);facts=V.facts(ct,src);assert facts['shifted_copies']==18;assert V.provenance(src)==1027
   rr=ranges(qs[j],s,fr['window_size'],random.Random(986220000+100*j+i).randrange(fr['window_size']));name=f'gate_{j:02d}_{i}';write(G/'answers'/f'{name}.json',dict(seed=s,source=src));write(G/'inputs'/f'{name}.json',dict(proposal=j,ciphertext=ct,ranges=rr,facts=facts));inputs.append(name)
   for k in range(2):
    null,cert=null904(ct,986230000+100*j+2*i+k,src['pairs']);assert null is not None;ind=certificate(ct,null,cert['permutation'],extra_pairs=src['pairs']);assert ind['label']=='NULL_CERTIFIED';name=f'gate_{j:02d}_{i}_null{k}';write(G/'inputs'/f'{name}.json',dict(proposal=j,ciphertext=null,ranges=rr));inputs.append(name);allcerts.append(dict(name=name,plant=f'gate_{j:02d}_{i}',production=cert,independent=ind,pairs=src['pairs']))
  outputs=[]
  for name in inputs:
   inp=read(G/'inputs'/f'{name}.json');remaining=900-(time.monotonic()-t)
   if remaining>0:out=eng.run(j,inp['ciphertext'],inp['ranges'],G/'outputs'/f'{name}.json',seconds=remaining)
   else:
    out=dict(rows=[],hits=[],complete=False,seconds=0,ranges=inp['ranges'],input_sha256=digest(inp['ciphertext']),proposal=j+1);write(G/'outputs'/f'{name}.json',out)
   outputs.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json'),complete=out['complete']))
  seal=R/f'GATE_SEAL_{j:02d}.json';write(seal,dict(rows=outputs,sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_answers_read=True))
  grades=[];wrong=False;null_ok=True
  for name in inputs:
   inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json')
   if 'null'in name:null_ok &= out['complete']and not out['hits'];continue
   ans=read(G/'answers'/f'{name}.json');checks=[]
   for s in out['hits']:
    pt=V.codec(j,s,inp['ciphertext'],True);assert pt is not None and V.codec(j,s,pt)==inp['ciphertext'];checks.append(dict(seed=s,correct=sum(x==y for x,y in zip(flatten(pt),flatten(ans['source']['plaintext']))),reencrypts_exactly=True));wrong |= s!=ans['seed']
   ok=out['complete']and out['hits']==[ans['seed']]and checks[0]['correct']==1027
   grades.append(dict(name=name,seed=ans['seed'],hits=out['hits'],exact_unique=ok,correct=1027 if ok else max([x['correct']for x in checks],default=0),candidate_checks=checks,facts=inp['facts']))
  passed=sum(g['exact_unique']for g in grades)>=3 and null_ok and not wrong;result=dict(proposal=j,id=qs[j]['id'],label='OWNER_GATE_PASS'if passed else'OWNER_GATE_FAIL',exact_unique=sum(g['exact_unique']for g in grades),grades=grades,nulls_empty=null_ok,wrong_seed_survived=wrong,seconds=time.monotonic()-t,seal_sha256=sha(seal));results.append(result);write(R/'GATE_RESULTS.json',dict(rows=results));write(R/'GATE_NULL_CERTIFICATES.json',dict(rows=allcerts));clock('gate_proposal_checkpoint',proposal=j+1,label=result['label'],exact=result['exact_unique'])
 clock('stage4_checkpoint',passes=sum(r['label']=='OWNER_GATE_PASS'for r in results))

def eye():
 fr=verify_freeze();clock('stage5_before');t=time.monotonic();initial_machine=used();gates={r['proposal']:r for r in read(R/'GATE_RESULTS.json')['rows']};qs=read(R/'PROPOSALS986.json')['proposals'];eng=Native();results=[]
 if not any(g['label']=='OWNER_GATE_PASS'for g in gates.values()):
  write(R/'EYE_RESULTS.json',dict(rows=[],reason='No owner gate passed; no packet read'));return
 assert not(R/'EYE_READ_STARTED.json').exists(),'NO_SECOND_EYE_READ';write(R/'EYE_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),adapter='Pinned933exactsameframing',freeze_commit=read(R/'PUSHED_FREEZE.json')['commit']))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['raw_adapter_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];validate_framing(ct);assert all(x!=y for row in ct for x,y in zip(row,row[1:]));assert set(flatten(ct))==set(range(83));assert all(type(x)is int and 0<=x<=82 for x in flatten(ct));write(G/'EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'EYE_INPUT.json')==fr['eye_packet_sha256'];write(R/'EYE_INPUT_RECEIPT.json',dict(raw_reads=1,cache_regenerated=True,packet_sha256=sha(G/'EYE_INPUT.json'),raw_sha256=fr['raw_adapter_sha256'],opening_forks=36,labels=83,characters=1027))
 def budget():return min(14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-600,12000-initial_machine-(time.monotonic()-t)-600)
 for order,j in enumerate(fr['selected']):
  if gates[j]['label']!='OWNER_GATE_PASS':continue
  if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=12000 or budget()<=0:
   results.append(dict(proposal=j,id=qs[j]['id'],label='EYE_PARTIAL',nulls_empty=False,null_seed_counts=[],hits=[],covered_ranges=[],covered_seeds=0,domain=[qs[j]['seed_begin'],qs[j]['seed_end']],seconds=0,reason='No new Eye sweep after cutoff or reserved machine budget'));write(R/'EYE_RESULTS.json',dict(rows=results));draft=read(R/'REQUEST_DRAFT_986.json');draft['rows'].append(dict(id=qs[j]['id'],proposal=j,status='EYE_PARTIAL',remaining_seed_range=[qs[j]['seed_begin'],qs[j]['seed_end']]));write(R/'REQUEST_DRAFT_986.json',draft);continue
  clock('eye_proposal_before',proposal=j+1);nulls=[];certs=[]
  for i in range(4):
   ns=986900000+4*order+i;null,cert=null904(ct,ns);assert null is not None;ind=certificate(ct,null,cert['permutation']);assert ind['label']=='NULL_CERTIFIED';rr=ranges(qs[j],random.Random(ns).randrange(qs[j]['seed_begin'],qs[j]['seed_end']),fr['window_size'],0);name=f'eye_{j:02d}_null{i}';write(G/'inputs'/f'{name}.json',dict(proposal=j,ciphertext=null,ranges=rr));nulls.append(name);certs.append(dict(name=name,seed=ns,production=cert,independent=ind))
  write(R/f'EYE_NULL_CERTIFICATES_{j:02d}.json',dict(rows=certs,before_any_null_sweep=True));nullout=[]
  for name in nulls:
   inp=read(G/'inputs'/f'{name}.json');z=eng.run(j,inp['ciphertext'],inp['ranges'],G/'outputs'/f'{name}.json',seconds=max(.001,min(900,budget())));nullout.append(z)
  if any(z['hits']for z in nullout):label='EYE_LOOSE';z=None
  elif not all(z['complete']for z in nullout):label='EYE_PARTIAL';z=None
  elif (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=12000 or budget()<=0:label='EYE_PARTIAL';z=None
  else:
   start=R/f'EYE_SWEEP_STARTED_{j:02d}.json';assert not start.exists(),'ONE_EYE_SWEEP_ONLY';write(start,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),domain=[qs[j]['seed_begin'],qs[j]['seed_end']],proposal=j));path=G/'outputs'/f'eye_{j:02d}.json';z=eng.run(j,ct,[[qs[j]['seed_begin'],qs[j]['seed_end']]],path,seconds=budget());write(R/f'EYE_SEAL_{j:02d}.json',dict(path=str(path.relative_to(ROOT)),sha256=sha(path),before_decode=True));label='EYE_PARTIAL'if not z['complete']else'EYE_EMPTY'if not z['hits']else'EYE_CANDIDATE'if len(z['hits'])==1 else'EYE_LOOSE'
   for seed in z['hits']:
    pt=V.codec(j,seed,ct,True);assert pt is not None and V.codec(j,seed,pt)==ct;text=[''.join(ABC[a]for a in row)for row in pt];write(R/f'EYE_SURVIVOR_{j:02d}_{seed}.json',dict(seed=seed,proposal=qs[j],text=text,reencrypts_exactly=True));print('EYE SURVIVOR '+str(seed)+'\n'+'\n'.join(text),flush=True)
  row=dict(proposal=j,id=qs[j]['id'],label=label,nulls_empty=all(o['complete']and not o['hits']for o in nullout),null_seed_counts=[sum(r['seed_count']for r in o['rows'])for o in nullout],hits=z['hits']if z else[],covered_ranges=[[r['begin'],r['end']]for r in z['rows']]if z else[],covered_seeds=sum(r['seed_count']for r in z['rows'])if z else 0,domain=[qs[j]['seed_begin'],qs[j]['seed_end']],seconds=z['seconds']if z else 0);results.append(row);write(R/'EYE_RESULTS.json',dict(rows=results));clock('eye_proposal_checkpoint',proposal=j+1,label=label,covered_seeds=row['covered_seeds'])
  if label=='EYE_PARTIAL':
   draft=read(R/'REQUEST_DRAFT_986.json');last=row['covered_ranges'][-1][1]if row['covered_ranges']else qs[j]['seed_begin'];draft['rows'].append(dict(id=qs[j]['id'],proposal=j,status='EYE_PARTIAL',remaining_seed_range=[last,qs[j]['seed_end']],nanoseconds_per_seed=next(x['nanoseconds_per_seed']for x in fr['forecasts']if x['proposal']==j)));write(R/'REQUEST_DRAFT_986.json',draft)
 clock('stage5_checkpoint',results=[r['label']for r in results])
if __name__=='__main__':stage(sys.argv[1],{'freeze':freeze,'gate':gate,'eye':eye}[sys.argv[1]])
