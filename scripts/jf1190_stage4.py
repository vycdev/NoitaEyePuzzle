"""Pushed FREEZE then one authenticated Eye import; exact legality only if ungated."""
from jf1190_stage2 import *

def random_packet(seed,conditioned=False):
 rng=random.Random(seed)
 if not conditioned:return [[rng.randrange(83)for _ in range(n)]for n in L]
 cc,neq=union_geometry(copies=[]);neigh=collections.defaultdict(set)
 for a,b in neq:neigh[a].add(b);neigh[b].add(a)
 vals={}
 for row in cc:
  for root in row:
   if root not in vals:
    banned={vals[x]for x in neigh[root]if x in vals};vals[root]=rng.choice([x for x in range(83)if x not in banned])
 return [[vals[x]for x in row]for row in cc]

def interval(o):
 if o['status']=='SAT':return [1028,1028]
 return [o.get('solved_horizon',0)+1,o.get('first_death_cell',1028)]
def scorefull(o,tag):
 if o['status']!='SAT':return dict(readable=False,full_SAT=False)
 from jf1190_readability import score
 a=score(o['plaintext']);decoy=[row.copy()for row in o['plaintext']];rng=random.Random(1190898000+sum(map(ord,tag)))
 for row in decoy:rng.shuffle(row)
 b=score(decoy);write(R/f'READABILITY_{tag}1190.json',dict(actual=a,matched_unigram_decoy=b,rule=RULE,report_only=True));readable=a['accepted_v3']
 if tag.endswith('_Eye')and readable:
  write(R/'ALERT1190.json',dict(status='READABLE_EYE_LEGAL_SAT_STOP_FOR_VERIFICATION',output=o['output'],score=a));print('ALERT: readable legal Eye candidate; stopping further fits for independent verification',flush=True)
 return dict(readable=readable,full_SAT=True)

def freeze():
 clock('stage4_freeze_start');sel=read(R/'SELECTION1190.json');gate=read(R/'OWNER_GATE1190.json');controls=[]
 for i in range(6):
  for cond in (False,True):
   tag=('opening'if cond else'iid')+str(i);seed=1190800000+(1000 if cond else 0)+i;p=G/f'inputs/comparison_{tag}.json';write(p,dict(ct=random_packet(seed,cond)));controls.append(dict(tag=tag,seed=seed,input=pin(p)))
 old=read(ROOT/'results/coldecay_1186_20261108/EYE_ACCESS1186.json');cache=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/old['cache']['path'];assert cache.is_file(),'Authentic cached public packet missing on lane3'
 write(R/'FREEZE1190.json',dict(Eye_import_path=str(cache),packet_sha256=SHA,framed_packet='933/959',selected=sel['selected'],third=sel['third'],controls=controls,code=[pin(p)for p in sorted((ROOT/'scripts').glob('jf1190_*'))],binary=pin(G/'jf1190_solver'),configs={n:config(n)for n in sel['selected']},gate=pin(R/'OWNER_GATE1190.json'),readability_pins=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py'),pin(G/'books/TRAIN11.txt'),pin(G/'books/TRAIN84.txt'),pin(G/'lm27.npy')],Eye_route='one600sfullrecoveryonlyifRgatePASS; always exact legality/firstdeath under selected models',comparison='Each model first iid0at240s. Exactdeath or fullSAT resolves. Otherwise Eye plus iid1,iid2,opening0,opening1 at600s, equalcaps. If resolved: all12controls plus Eye at240s, pilot reused.',rank='Ascending first-death interval with ties; unresolved capped intervals retained. Positive excess requires Eye lower at least25above everycontrolupper; no calibrated p-value.',readability=dict(rule=RULE,matched_decoy=True,ALERT='Stop fits for verification if legal full EyeSAT passesA27v3; prefixSATisnotrecoveredplaintext.'),prior='All9bodies publicly exposed; task uses mask,fullopeninggeometry,K50and12profilevalues before import. No held-out Eye prediction or new independent cipher SIGNAL.',source='Same1186books and segmentation, fresh seeds. Joint miss means selected models diagnostic.'))
 checkpoint('FREEZE1190 before one Eye import')
 f=read(R/'FREEZE1190.json');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
 for p in f['code']+[f['binary'],f['gate']]+f['readability_pins']+[x['input']for x in f['controls']]:assert pin(ROOT/p['path'])==p,('freeze drift',p['path'])
 for name in f['selected']:assert json.dumps(config(name),sort_keys=True)==json.dumps(f['configs'][name],sort_keys=True)
 raw=cache.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;local=G/'inputs/eye_cached.json';assert not local.exists();local.write_bytes(raw);z=json.loads(raw);ct=z.get('ct',z.get('ciphertext'));assert list(map(len,ct))==L and all(isinstance(g,int)and 0<=g<83 for row in ct for g in row);write(R/'EYE_ACCESS1190.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,one_authenticated_import=True,packet=pin(local),source_metadata_only_until_freeze=True));return f,ct

def main():
 f,eye=freeze();gate=read(R/'OWNER_GATE1190.json');allrows=[]
 if gate['status']=='PASS'and gate['Lstar']=='R':
  name=gate['name'];o=call(dict(config=config(name),ct=eye),600,f'recovery_{name}_Eye');check(o,config(name),eye);sr=scorefull(o,f'recovery_{name}_Eye');write(R/'EYE_RECOVERY1190.json',dict(name=name,status=o['status'],**sr,output=o.get('output')))
  if sr['readable']:return
 for name in f['selected']:
  cfg=config(name);pilot=call(dict(config=cfg,ct=random_packet(1190800000),first_death=True),240,f'death_{name}_pilot_iid0');check(pilot,cfg,random_packet(1190800000));resolved=pilot['status']=='SAT'or pilot.get('first_death_cell')is not None
  if resolved:labels=[f'iid{i}'for i in range(1,6)]+[f'opening{i}'for i in range(6)]+['Eye'];cap=240;rows=[dict(label='iid0',status=pilot['status'],interval=interval(pilot),output=pilot.get('output'),**scorefull(pilot,f'{name}_iid0'))]
  else:labels=['iid1','iid2','opening0','opening1','Eye'];cap=600;rows=[]
  write(R/f'COMPARISON_ROUTE_{name}1190.json',dict(pilot_status=pilot['status'],pilot_interval=interval(pilot),resolved=resolved,cap_each=cap,labels=labels,pilot_not_ranked_if_unresolved=True))
  jobs=[];data=[]
  for tag in labels:
   ct=eye if tag=='Eye'else read(G/f'inputs/comparison_{tag}.json')['ct'];data.append(ct);jobs.append((dict(config=cfg,ct=ct,first_death=True),cap,f'death_{name}_{tag}'))
  outs=batch(jobs,f'COMPARISON_SEAL_{name}1190.json')
  for tag,ct,o in zip(labels,data,outs):
   check(o,cfg,ct);sr=scorefull(o,f'{name}_{tag}');rows.append(dict(label=tag,status=o['status'],interval=interval(o),output=o.get('output'),**sr))
  er=next(r for r in rows if r['label']=='Eye');controls=[r for r in rows if r['label']!='Eye'];lo,hi=er['interval'];rank=[1+sum(r['interval'][1]<lo for r in controls),1+sum(r['interval'][0]<=hi for r in controls)];exact=all(r['status']!='CAPPED'and r['interval'][0]==r['interval'][1]for r in rows);label='EXCESS_LEGALITY'if lo>=25+max(r['interval'][1]for r in controls)else'NO_EXCESS'if exact else'UNKNOWN_CAPPED';allrows.append(dict(name=name,Eye_interval=er['interval'],rank_interval=rank,denominator=len(rows),label=label,exact=exact,readable_Eye=er['readable'],readable_controls=sum(bool(r['readable'])for r in controls),rows=rows,cap_each=cap));write(R/'EYE_VERDICT1190.json',dict(rows=allrows,claim='Exact legal-puzzle witnesses only; caps are UNKNOWN, not evidence of exclusion. JOINT_MISS selections are diagnostics.'))
  if er['readable']:return
 clock('stage4_complete');checkpoint('stage4 one Eye import and frozen legality comparison')
if __name__=='__main__':main()
