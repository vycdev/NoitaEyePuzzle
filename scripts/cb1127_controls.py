"""Exhaustive physical puzzle controls and historical sealed-output replay."""
from cb1127_runner import *
def exhaustive(m,ct,crib):
 out=set()
 for deck in itertools.permutations(range(m['n'])):
  for h in itertools.product(range(m['K']),repeat=m['A']):
   pt=decode(m,ct,deck,h)
   if pt is not None and all(all(a<0 or a==p for a,p in zip(c,row)) for c,row in zip(crib,pt)):out.add((tuple(inverse(deck)),h))
 return out

def controls():
 clock('stage1_controls_before');build();write(R/'CONTROL_FREEZE1127.json',dict(soundness=pin(R/'SOUNDNESS1127.md'),source=pin(ROOT/'scripts/cb1127_native.cpp'),binary=pin(G/'batch'),controller=pin(Path(__file__)),Eye_reads=0))
 old=read(ROOT/'results/cribshare_1122_20261106/CONTROLS1122.json');blocks=[];expected={};caseinfo=[]
 for row in old['reduced']:
  i=row['case'];m=row['model'];ct=row['packet'];base=row['crib'];jobs=[]
  cribs=[base,[[] for r in ct]]
  wrong=copy.deepcopy(base)
  if wrong and wrong[0]:wrong[0][0]=(wrong[0][0]+1)%m['A']
  cribs.append(wrong)
  for j,crib in enumerate(cribs):
   label=f'tiny{i}_{j}';expected[label]=exhaustive(m,ct,crib);jobs.append(dict(label=label,crib=crib,seconds=30,cap=1000000))
  order=jobs[:];random.Random(11271000+i).shuffle(order);blocks.append((m,ct,jobs+[dict(j,label=j['label']+'_again') for j in order]));caseinfo.append(dict(case=i,model=m,packet=ct,cribs=cribs,expected_counts=[len(expected[j['label']]) for j in jobs]))
 rows,receipt=run_blocks(blocks,'controls_reduced');index={r['label']:r for r in rows}
 for m,ct,jobs in blocks:
  for j in jobs:
   r=index[j['label']];assert r['status']!='CAPPED';actual=expand(m,ct,r);assert actual==expected[j['label'].removesuffix('_again')],('EXHAUSTIVE',j['label'])
  for j in jobs[:3]:assert canonical(m,ct,index[j['label']]['keys'])==canonical(m,ct,index[j['label']+'_again']['keys']),('LEAK',j['label'])
 faults=read(ROOT/'results/cribshare_1122_20261106/FAULT_PREMISES1122.json')['faults'];proved=[];fb=[]
 for i,f in enumerate(faults):
  crib=f.get('crib') or [[] for r in f['packet']];assert not exhaustive(f['model'],f['packet'],crib);proved.append(dict(case=i,model=f['model'],packet=f['packet'],crib=crib,kind=f.get('kind')));fb.append((f['model'],f['packet'],[dict(label=f'fault{i}',crib=crib)]))
 write(R/'FAULT_PREMISES1127.json',dict(independently_enumerated_before_calls=True,faults=proved));fr,frec=run_blocks(fb,'faults');assert all(r['status']=='EMPTY' for r in fr)
 sb=[];supplied=[]
 for i,row in enumerate(old['supplied_key']):
  a=read(ROOT/row['fixture']['path']);assert encrypt(a['model'],a['plaintext'],a['naming'],a['h'])==a['ciphertext'];sb.append((a['model'],a['ciphertext'],[dict(label=f'supplied{i}',crib=[r[:n] for r,n in zip(a['plaintext'],SHAPE)],naming=inverse(a['naming']),h=a['h'],seconds=60)]));supplied.append(dict(case=i,fixture=row['fixture'],characters=sum(map(len,a['plaintext']))))
 sr,srec=run_blocks(sb,'supplied');assert all(r['status']=='COMPLETE' and r['complete_key_count']==1 for r in sr)
 write(R/'CONTROLS1127.json',dict(status='PASS',reduced_packets=12,exhaustive_calls=36,shuffled_repeats=36,supplied_key_exact=4,faults_rejected=4,failed_controls=0,reduced=caseinfo,receipts=[receipt,frec,srec],supplied=supplied));clock('stage1_controls_complete',reduced=12,exhaustive=36,shuffled=36,supplied=4,faults=4)

def replay():
 clock('stage1_1122_synthetic_replay_before');pr=sealed1122('PILOT_OUTPUT_SEAL1122.json');comp=read(ROOT/'results/cribshare_1122_20261106/COMPLETION_OUTPUT_SEAL1122.json');print('completion fields',comp.keys(),flush=True)
 if 'output' in comp and 'rows' not in comp:comp=read(ROOT/comp['output']['path'])
 # Completion supplement contains the originally unstarted shorter-rung calls.
 pilot=pr['rows']+comp.get('rows',[])
 gate=sealed1122('GATE_OUTPUT_SEAL1122.json')['rows'];selected=[r for r in pilot if r['rung']==151 or r['result']['status'] in ['COMPLETE','EMPTY']]+gate
 members={r['uid']:r['model'] for r in read(R/'MEMBERS1127.json')};groups=collections.OrderedDict();meta={}
 for i,row in enumerate(selected):
  old=read(ROOT/row['result']['output']['path']);assert sha(ROOT/row['result']['output']['path'])==row['result']['output']['sha256']
  inp=Path(ROOT/row['result']['input']['path']);assert sha(inp)==row['result']['input']['sha256'];lines=inp.read_text().splitlines();header=list(map(float,lines[0].split()));ne=int(header[4]);b=int(header[5]);start=2+ne;ct=[];crib=[]
  # Frozen text adapter has edge count lines, then nb, then ciphertext and dense crib rows.
  assert int(lines[1+ne])==b
  for line in lines[start:start+b]:v=list(map(int,line.split()));assert v[0]==len(v)-1;ct.append(v[1:])
  for line in lines[start+b:start+2*b]:crib.append(list(map(int,line.split())))
  assert len(crib)==b and all(len(r)==len(c) for r,c in zip(crib,ct))
  m=members[row['uid']];key=(row['uid'],tuple(map(tuple,ct)));label=f'replay{i}';groups.setdefault(key,(m,ct,[]))[2].append(dict(label=label,crib=crib,seconds=60 if row['kind']=='true' else 10));meta[label]=(row,old)
 rows,receipt=run_blocks(list(groups.values()),'replay1122_synthetic');counts=collections.Counter()
 for r in rows:
  ref,old=meta[r['label']];m=members[ref['uid']];ct=next(ct for mm,ct,jobs in groups.values() if any(j['label']==r['label'] for j in jobs))
  ok=(r['status']==old['status'] and r['complete_key_count']==ref['result']['complete_key_count'] and canonical(m,ct,r['keys'])==canonical(m,ct,old['keys']))
  if not ok:
   write(R/'FAILED_CONTROL1127.json',dict(status='FAILED_CONTROL',first_differing_call=ref,batch_result=r,historical_output=old));raise AssertionError(('1122/1127_DISAGREEMENT',r['label']))
  counts[str(ref['rung'])]+=1
 write(R/'REPLAY1127.json',dict(status='PASS',calls=len(rows),by_rung=dict(counts),canonical_key_sets_equal=True,verdicts_equal=True,timing_fields_excluded=True,receipt=receipt));clock('stage1_1122_synthetic_replay_complete',calls=len(rows),by_rung=dict(counts))
 checkpoint('stage1 independent batch exhaustive state-leak faults and sealed synthetic replay')
if __name__=='__main__':
 try:dict(controls=controls,replay=replay)[sys.argv[1]]()
 except Exception as ex:
  if not (R/'FAILED_CONTROL1127.json').exists():write(R/'FAILED_CONTROL1127.json',dict(status='FAILED_CONTROL',error=repr(ex)))
  raise
