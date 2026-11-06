"""Opening-tree existence proofs and independently checked small puzzles."""
from ck1144_models import *
def classifications():
 rows=[]
 for host in HOSTS:
  for v in VARIANTS:
   name=v['id'];status='COMPATIBLE';reason='An explicit complete1027cell A27 witness has all36exactforks and the49mask; the independent card-push implementation agrees.'
   if name=='LENGTH_CUT':
    status='REFUTED_BY_OPENINGS';reason='Even the common first glyph is impossible. Intersect all nine first-reader sets shifted by previous body length. For the dial host the common dial is a translation and cancels; for RX all82 legal multipliers are exhausted. Every intersection is empty.'
   elif host==HOSTS[1] and name=='ROTATE_LENGTH':
    status='REFUTED_BY_OPENINGS';reason='Cumulative length cuts put the first readers at B+sum(previous lengths) mod83. Their nine-way intersection is empty; any shared affine naming is injective and cannot repair it.'
   elif host==HOSTS[1] and name=='CT_REPLAY_ONE':
    status='REFUTED_BY_OPENINGS';reason='For every possible replay rank, U[a](B) is disjoint from B by the reserve wrapper. Body0 and body1 cannot share their first glyph under any common affine naming.'
   elif host==HOSTS[0] and name in ['FINAL_STATE','TRIPLE_FINAL','DELAY49_FINAL']:
    status='DEGENERATE_TO_RESET';reason='The paid dial vector is read-only: every final vector equals the common initial key. Carrying or installing it, including at49 or at triple boundaries, leaves every output identical to the already tested DENSITY_QUAD reset host. Local clocks reset by definition; no cursor is carried in this variant.'
   elif name=='RESET':status='RESET_CONTROL';reason='Pinned reset host, independently replayed; not counted as a new carry pair.'
   if status=='COMPATIBLE':
    if name in ['CT_LAST','CT_TAIL4','CT_SUM','PT_LAST','PT_TAIL4','PT_SUM']:reason+=' The certificate closes each body with primer residue0, a sufficient source/key condition rather than a condition inferred from ciphertext equality.'
    elif host==HOSTS[1] and name in ['FINAL_STATE','TRIPLE_FINAL','PT_REPLAY']:reason+=' Positive identity words close every full body at the identity deck; equal endings are sufficient, not forced by equal openings. RX identity loops have lengths4,30and57.'
    elif name in ['ROTATE_LENGTH','PT_REPLAY','CT_REPLAY_ONE']:reason+=' Equal paid dials make phase rotations invisible in this existence witness; the whole variant is not thereby equivalent to reset.'
    elif name.startswith('DELAY49'):reason+=' Carry starts after49, beyond every asserted opening fork and the full mask, so any reset opening witness extends.'
    elif name=='CT_FIRST':reason+=' The common first emitted glyph is0, so all downstream first-glyph primers vanish.'
   rows.append(dict(host=host,variant=name,source=v['source'],status=status,reason=reason))
 return rows

def freeze():
 clock('stage1_catalogue_before');rows=classifications()
 write(R/'CHAINS1144.json',dict(status='FROZEN_BEFORE_COMPLETE_PROOF_CHECKS',hosts=[dict(id=HOSTS[0],key='49 independent83ary dials; original DENSITY_QUAD bank/phase/body charts',committed_encrypter=pin(ROOT/'scripts/m96_1141_models.py'),exact_solver='Original per-dial domain intersections; chaining adapters add deterministic or constrained cuts.'),dict(id=HOSTS[1],key='RX K0 common affine naming u in1..82,v in0..82; no free initial deck',committed_encrypter=pin(ROOT/'scripts/m93_1126_models.py'),exact_solver='Exhaust all6806 affine keys; inverse at every cell is deterministic. K0 is a named slice of the previously tested four-setting host.')],variants=VARIANTS,pairs=rows,order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],opening_prior=pin(R/'OPENINGTREE1144.json'),quantifiers='All keys and all A27 plaintexts for refutations. COMPATIBLE means existential exact tree/mask compatibility, not natural-language plausibility or probable starts. The converse equal-ciphertext=>equal-plaintext/state is never assumed.',primer_convention='Ciphertext/ plaintext modular primers are additive output-key cuts using a stated reduction. PT_REPLAY and CT_REPLAY_ONE replay host actions. Previous bodies are complete and in placement order. Original dropped c0 is neither read nor used; CT_FIRST is first retained cell. No unspecified carry mechanism is claimed excluded.',scripts=[pin(ROOT/'scripts/ck1144_models.py')],synthetic_only=True))
 checkpoint('stage1 freeze sixteen-rule two-host chain catalogue')

def prove():
 clock('stage1_proof_before');frozen(R/'CHAINS1144.json');rows=classifications();certs=[]
 for row in rows:
  host,v=row['host'],row['variant'];d=descriptor(host)
  if row['status'] in ['COMPATIBLE','DEGENERATE_TO_RESET','RESET_CONTROL']:
   obj=witness(d,v);p=G/f'controls/witness_{host}_{v}.json';write(p,obj);row['witness']=pin(p);row['literal_verified_cells']=1027
   if row['status']=='DEGENERATE_TO_RESET':assert obj['ciphertext']==encode(d,'RESET',obj['key'],obj['plaintext']);row['reset_alias']='DENSITY_QUAD'
  else:
   B=M96['bank'](0) if host==HOSTS[0] else range(27)
   if v=='LENGTH_CUT':
    offsets=[0,*[l%83 for l in L[:-1]]];multipliers=[1] if host==HOSTS[0] else range(1,83)
    inter=[dict(multiplier=u,intersection=sorted(set.intersection(*[{(u*a+o)%83 for a in B} for o in offsets]))) for u in multipliers]
    assert all(not x['intersection'] for x in inter);row['first_cell_certificate']=dict(offsets=offsets,all_multiplier_intersections=inter)
   elif v=='ROTATE_LENGTH':
    offsets=[sum(L[:b])%83 for b in range(9)];inter=set.intersection(*[{(a+o)%83 for a in B} for o in offsets]);assert not inter;row['first_cell_certificate']=dict(offsets=offsets,intersection=[])
   else:
    U=M93['actions']('READER_EXCHANGE',0);assert all(not(set(u[:27])&set(range(27))) for u in U);row['first_cell_certificate']=dict(actions=27,empty_bank_intersections=27)
  certs.append(row);print('PROOF',host,v,row['status'],flush=True)
 write(R/'OPENING_PROOFS1144.json',dict(status='PASS',rows=certs,counts=dict(collections.Counter(r['status'] for r in certs)),synthetic_only=True,scope='Opening compatibility only; no claim of reset equivalence from the special closing witness.'))

if __name__=='__main__':globals()[sys.argv[1]]()
