from frame950_native import *
from frame950_model import framed

def main():
 rng=random.Random(950090000);e=Engine();ind=Independent();rows=[];faults=[]
 for vi,v in enumerate(VARIANTS):
  if v.get('same'):continue
  for ri,rule in enumerate(RULES):
   clock('stage2_'+v['id']+'_'+rule);seed=950090000+vi*1000+ri*10;k=[rng.randrange(2)for _ in range(6)]+[7,11];pt=[[rng.randrange(27)for _ in range(n)]for n in lengths(v)];advance=choices(v)[-1]
   ct,_=ind.run(pt,k,rule,v,advance);brute,_=framed(pt,k,rule,v,advance);assert brute==ct
   labels=[[r,7,o]for r in range(720)for o in [11,12]];keys=[list(w)+[7,o]for w in itertools.product(range(2),repeat=6)for o in [11,12]]
   expected=[];decells=0
   for candidate in keys:
    aa=ind.alternatives(ct,candidate,rule,v)
    for h in aa:
     got,depth=framed(ct,candidate,rule,v,h['advance'],True);assert got==h['plaintext'];assert framed(got,candidate,rule,v,h['advance'])[0]==ct;decells+=sum(depth)
    # For independence prove zero/nonzero physical completions directly too.
    if v['offsets']!='independent':
     bb=[]
     for a in choices(v):
      got,depth=framed(ct,candidate,rule,v,a,True)
      if got is not None:bb.append(dict(key=candidate,advance=list(a),plaintext=got))
     assert signature(aa)==signature(bb)
    else:
     # Exhaustive 512 advances factor into nine independent binary group decodes.
     options=[]
     for b in range(9):
      local=dict(v,groups=[[b]])
      opts=[]
      for a in [0,1]:
       got,depth=framed(ct,candidate,rule,local,[a],True)
       if got is not None:opts.append((a,got[b]))
      options.append(opts)
     bb=[dict(key=candidate,advance=[x[0]for x in z],plaintext=[x[1]for x in z])for z in itertools.product(*options)];assert signature(aa)==signature(bb)
    expected+=aa
   found=e.search(ct,labels,rule,v,domain=2,cap=60);assert not found['stats']['capped'];assert signature(found['hits'])==signature(expected),(v['id'],rule)
   # The first-four bank census must retain every legal reduced key.
   filtered,ls=e.labels(ct,rule,v);fset=set(map(tuple,filtered))
   for h in expected:assert(ROUTES.index(tuple(sorted(range(6),key=lambda j:(h['key'][j],j)))),h['key'][6],h['key'][7])in fset
   row=dict(variant=v['id'],rule=rule,seed=seed,tuples=len(keys),legal_records=len(expected),reencrypted_characters=decells,label_count=len(filtered),sets_equal=True)
   rows.append(row);write(G/f'exactness/{v["id"]}_{rule}.json',dict(ciphertext=ct,plaintext=pt,key=k,advance=advance,expected=expected,engine=found))
   # Six distinct framing faults tested on each rule's legal witness, before any gate.
   mutant=dict(v)
   if v['id']=='K0':bad=[b[1:]for b in ct];mutant['keep0']=False;wrong=ind.run(bad,k,rule,mutant,advance,True)[0];caught=wrong!=[b[1:]for b in pt]
   elif v['id']in('CP','CE','PR'):mutant['groups']=[[b]for b in range(9)];wrong=ind.run(ct,k,rule,mutant,[0]*9,True)[0];caught=wrong!=pt
   else:wrong=ind.run(ct,k,rule,v,[0]*len(v['groups']),True)[0];caught=wrong!=pt
   assert caught,(v['id'],rule,'FAULT_NOT_CAUGHT');faults.append(dict(variant=v['id'],rule=rule,fault='drop_c0'if v['id']=='K0'else'reset_at_wrong_boundary'if v['id']in('CP','CE','PR')else'omit_nonzero_offset',caught=True))
   write(R/'EXACTNESS_PROGRESS.json',dict(completed=len(rows),total=36,last=row))
 write(R/'EXACTNESS.json',dict(label='PASS',rows=rows,tuples=sum(x['tuples']for x in rows),legal_records=sum(x['legal_records']for x in rows),faults=faults,caught=sum(x['caught']for x in faults),complete_key_offset_text_sets=True,scope='Binary word domain, two affine choices, every stable route; all six rules and six active framing domains. O9 binary advances fully factored. Independent949 literal positions and Python deck pulls. No universal engine proof.'))
if __name__=='__main__':stage('stage2_exactness',main)
