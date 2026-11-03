"""No raw reader invoked before exact release commit is on origin/main."""
from naming951_native import *
from naming951_parents import structural

def freeze():
 gates=read(R/'GATE_RESULTS.json');power=read(R/'POWER_PILOT.json');cells=[]
 for c in sorted(gates['cells'],key=lambda c:(FAMILIES.index(c['family']),RULES.index(c['rule']))):
  if c['label']!='GATE_PASSES':continue
  cfg=read(R/f'GATE_CONFIG951_{c["cell"]}.json');fi=FAMILIES.index(c['family']);ri=RULES.index(c['rule']);cells.append(dict(cell=c['cell'],rule=c['rule'],family=c['family'],cap_seconds=cfg['case_cap_seconds'],null_seeds=[951800000+fi*30000+ri*1000+j*100 for j in range(4)]))
 nf=[dict(rule=r['rule'],null_seeds=[951900000+RULES.index(r['rule'])*1000+j*100 for j in range(4)],cap_seconds=2,nodes=200000)for r in power['rows']if r['label']=='DISCRIMINATING']
 files={str(p.relative_to(ROOT)):sha(p)for p in (ROOT/'scripts').glob('naming951_*')if p.is_file()};files.update({str((R/n).relative_to(ROOT)):sha(R/n)for n in ['MENU_FREEZE.json','NAMING_SPEC.md','GATE_FREEZE.json','GATE_RESULTS.json','POWER_PILOT.json','INVARIANTS.json','FREE_EXACTNESS.json','EXACTNESS.json','COST.json','PINS.json']})
 cfg=dict(cells=cells,naming_free=nf,scientific_files=files,raw_path='data/derived/messages.json',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],framing='933: values[1:], independent reset body/history/delay, all nine in interleaved order',seeds=[951000000,951999999],numerical_cap_seconds=8400,depth_scope='Observed achieved body prefixes at executed joint legality nodes, after fixed-h first-four bank filter; lower bounds on individual full-domain maxima because another body can prune. Zero means no reached trace, not zero individual legal depth.',prediction='Do any non-affine naming cells yield a complete legal unknown key after all fresh matched controls, and do naming-free necessary conditions reject? Exposed lengths/openings/no-double/map equality metadata informed design; no held-out statistical claim.',raw_reads=1)
 write(R/'EYE_FREEZE.json',cfg)
 (R/'EYE_RUN951.md').write_text('''# EYE_RUN951 — frozen release

This document, EYE_FREEZE.json and every scientific file pinned therein must be committed and pushed before the first raw read. Base933 framing only. Exact source authentication, body names/order, arrays and caps are in EYE_FREEZE.json. If no cell is certified, do not read the raw file.

For each discriminating naming-free rule, construct/certify four new Eye-parent nulls before their searches. Any legal null key or capped null blocks that rule. Only four proved-empty nulls authorize its one arbitrary-bijection test. Full DFS EMPTY proves NAMING_FREE_EMPTY; a complete independently replayed witness proves NAMING_FREE_LEGAL; a cap remains unresolved and earns no EMPTY. No blanket rule exclusion follows from a menu run.

For each gate pass, construct and certify four new Eye-parent nulls with950's pinned942/904/759 kernel, preserving per-body histograms, known opening/fork labels, detected equality-isomorph blocks/borders and no adjacent doubles. Nulls are searched first with the identical whole-key naming menu and cap. Any null legal key (even B2-v3-rejected) or cap blocks that cell. Only four empty nulls authorize the one Eye run. Enumerate the whole frozen map menu and all six rule-word values, m=1/o=0 after exact inverse naming; no supplied symbol, language-guided pruning, extra affine map or framing variant. B2 retains946v3.

Any accepted Eye key is EYE_CANDIDATE: stop all further Eye searches immediately; write its exact key, map and full plaintext to the report. Every returned key independently re-encrypts every body. Frozen rank and prefix-depth conventions are unchanged. Capped searches are INCOMPLETE, never empty. One serial numerical worker; aggregate140machine minutes and3.5hours awake. No forbidden live paths, private fixture or historical Eye answer is read.\n''')

def released(cfg):
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 assert all(sha(ROOT/p)==v for p,v in cfg['scientific_files'].items()),'FROZEN_SOURCE_CHANGED'
 for p in [R/'EYE_RUN951.md',R/'EYE_FREEZE.json']+[ROOT/p for p in cfg['scientific_files']]:
  rel=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show',commit+':'+rel])==p.read_bytes(),('RELEASE_CHANGED',rel)
 subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True);return commit

def run():
 cfg=read(R/'EYE_FREEZE.json');commit=released(cfg)
 if not cfg['cells']and not cfg['naming_free']:
  write(R/'EYE_RESULTS.json',dict(results=[],naming_free=[],raw_reads=0,reason='No cell passed its required control/gate; no Eye input authorized',release_commit=commit));write(R/'DEPTH.json',dict(rows=[],scope=cfg['depth_scope']));return
 assert not(R/'RAW_READ_STARTED.json').exists(),'NO_SECOND_RAW_READ';write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release_commit=commit,freeze_sha256=sha(R/'EYE_FREEZE.json')))
 raw=(ROOT/cfg['raw_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==cfg['raw_sha256'];data=json.loads(raw)['messages'];base=[data[n]['values'][1:]for n in cfg['names']];assert list(map(len,base))==L and all(type(x)is int and 0<=x<83 for b in base for x in b)
 assert all(x!=y for b in base for x,y in zip(b,b[1:]));assert len(set(sum(base,[])))==83
 write(G/'eye/BASE.json',dict(ciphertext=base));write(R/'INPUT_RECEIPT.json',dict(raw_reads=1,release_commit=commit,source_sha256=cfg['raw_sha256'],lengths=L,packet_sha256=sha(G/'eye/BASE.json'),ciphertext_digest=digest(base),adapter='933'))
 e=Engine();ind=Independent();free=Free();start=time.monotonic();results=[];depths=[];nfr=[]
 for c in cfg['naming_free']:
  rule=c['rule'];nulls=[]
  for j,seed in enumerate(c['null_seeds']):
   ct,cert=structural(base,seed,{});write(G/f'eye/{rule}_FREE_NULL{j}_INPUT.json',dict(ciphertext=ct,parent_digest=digest(base),certificate=cert));out=free.run(ct,rule,cap=c['cap_seconds'],nodes=c['nodes']);write(G/f'eye/{rule}_FREE_NULL{j}.json',out);nulls.append(out)
  if not all(x['status']=='EMPTY'for x in nulls):nfr.append(dict(rule=rule,label='NAMING_FREE_TOO_LOOSE',null_statuses=[x['status']for x in nulls],eye_run=False));continue
  out=free.run(base,rule,cap=c['cap_seconds'],nodes=c['nodes']);write(G/f'eye/{rule}_FREE_EYE.json',out)
  if out['status']=='LEGAL':
   h=naming_from_q(out['word'],out['q']);assert ind.encrypt(out['plaintext'],out['word'],h,rule)==base
  nfr.append(dict(rule=rule,label='NAMING_FREE_EMPTY'if out['status']=='EMPTY'else'NAMING_FREE_LEGAL'if out['status']=='LEGAL'else'NAMING_FREE_TOO_LOOSE',status=out['status'],count=out['leaves'],count_scope='first witness only, not exhaustive count',body_depths=out['body_depths'],remaining_naming_constraints='all unobserved labels extend the injection by perfect matching',eye_run=True))
 for c in cfg['cells']:
  ident=c['cell'];rule=c['rule'];family=c['family'];nullinputs=[];seals=[];blocked=False
  for j,seed in enumerate(c['null_seeds']):
   ct,cert=structural(base,seed,{});p=G/f'eye/inputs/{ident}_NULL{j}.json';write(p,dict(ciphertext=ct,certificate=cert));nullinputs.append(ct)
  for kind,j in [('NULL',j)for j in range(4)]+[('EYE',0)]:
   if kind=='EYE'and blocked:break
   name=ident+('_EYE'if kind=='EYE'else f'_NULL{j}');clock('stage4_'+name)
   if used()+time.monotonic()-start+c['cap_seconds']+120>=8400:blocked=True;break
   ct=base if kind=='EYE'else nullinputs[j];out=e.search(ct,rule,family,cap=c['cap_seconds']);accepted=[]
   for h in out['hits']:
    assert ind.encrypt(h['plaintext'],h['word'],h['map'],rule)==ct
    if rule=='B2':
     from naming951_v3 import accepted as v3
     h['accepted_v3']=v3(h['plaintext'])
    if h.get('accepted_v3',True):accepted.append(h)
   op=G/f'eye/outputs/{name}.json';write(op,out);sr=dict(name=name,kind=kind,index=j,path=str(op.relative_to(R)),sha256=sha(op),keys=len(out['hits']),accepted_keys=len(accepted),capped=out['capped'],seconds=out['seconds'],labels=out['labels']);seals.append(sr);depths.append(dict(cell=ident,kind=kind,index=j,body_depths=out['body_depths'],labels=out['labels'],scope=cfg['depth_scope']))
   if kind=='NULL'and(out['hits']or out['capped']):blocked=True
   if kind=='EYE':
    label='EYE_CANDIDATE'if accepted else'INCOMPLETE'if out['capped']else'EYE_EMPTY';row=dict(cell=ident,rule=rule,family=family,label=label,outputs=seals,legal_keys=len(out['hits']),accepted_keys=len(accepted),body_depths=out['body_depths']);results.append(row);write(R/f'EYE951_{ident}.json',row)
    if accepted:
     candidates=[dict(word=h['word'],parameter=h['parameter'],map=h['map'],text=[''.join(ABC[x]for x in b)for b in h['plaintext']])for h in sorted(accepted,key=lambda x:(x['parameter'],x['word']))];write(R/'CANDIDATES.json',candidates);write(R/'EYE_RESULTS.json',dict(results=results,naming_free=nfr,raw_reads=1,stopped_on_candidate=True));write(R/'DEPTH.json',dict(rows=depths,scope=cfg['depth_scope']));return
  if blocked:results.append(dict(cell=ident,rule=rule,family=family,label='NULL_ACCEPTS'if any(x['keys']for x in seals)else'INCOMPLETE',outputs=seals,eye_run=False))
 write(R/'EYE_RESULTS.json',dict(results=results,naming_free=nfr,raw_reads=1,stopped_on_candidate=False));write(R/'DEPTH.json',dict(rows=depths,scope=cfg['depth_scope']))
if __name__=='__main__':stage('stage4_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
