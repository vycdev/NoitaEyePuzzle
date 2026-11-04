"""Physical equations and exhaustive-set controls; no Eye access."""
from a30fn993_common import *
from a30fn993_models import *
from a30fn993_physical import encrypt,decode
from a30fn993_search import call,hits
from a30fn993_source import packet,provenance

def keyset(hh):return {(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))for h in hh}
def oracle(model,ct,crib,dom,fixed):
 labels=[y for y in range(83)if fixed[y]<0];sites=sorted(set(range(83))-set(fixed));answer=set()
 for w in itertools.product(*dom):
  for tail in itertools.permutations(sites):
   q=fixed[:]
   for y,p in zip(labels,tail):q[y]=p
   pt=decode(model,w,q,ct)
   if pt is not None and all(b[:len(c)]==c for b,c in zip(pt,crib)):answer.add((tuple(w),tuple(q),tuple(map(tuple,pt))))
 return answer

def a27(model,j):
 # Re-execute only the historical public generator definitions in a read-only
 # namespace. No historical runtime/common module or answer file is imported.
 ns=globals().copy()
 code=(ROOT/'scripts/fpm991_models.py').read_text().replace('from fpm991_common import *','')
 exec(code,ns)
 original=ns['encode'];spec=next(s for s in catalog(27)if s['id']==model);rng=random.Random(991000000+j)
 source_ns=globals().copy();source_ns['G']=ROOT/'results/free_prior_menu_991_20261104/generated';source_ns['ABC']='abcdefghijklmnopqrstuvwxyz '
 exec((ROOT/'scripts/fpm991_source.py').read_text().replace('from fpm991_common import *',''),source_ns)
 books=read(ROOT/'results/free_prior_menu_991_20261104/FRESHNESS991.json')['ladder_books']
 chars=0;h=hashlib.sha256()
 for i in range(1002):
  w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
  if i<2:pt=source_ns['packet']('A27',books[i]['book'],991001000+100*j+i)['plaintext']
  else:pt=[[rng.randrange(27)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
  expected=original(model,w,q,pt);actual=encode(model,w,q,pt,27)
  assert actual==expected,('A27 BYTE MISMATCH',i)
  h.update(canon(actual).encode());chars+=sum(map(len,pt))
 return dict(triples=1002,random_triples=1000,full_plants=2,characters=chars,concatenated_output_sha256=h.hexdigest(),control_seed='991000000+j; original991controlstream')

def a27cl():
 ns=globals().copy();exec((ROOT/'scripts/lfn981_model.py').read_text().replace('from lfn981_common import *',''),ns)
 rng=random.Random(993000002);h=hashlib.sha256();chars=0
 for i in range(1002):
  w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q)
  pt=[[rng.randrange(27)for _ in range(n)]for n in L]if i<2 else[[rng.randrange(27)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
  actual=encode('CL',w,q,pt,27);assert actual==ns['encode'](w,q,pt)
  h.update(canon(actual).encode());chars+=sum(map(len,pt))
 return dict(triples=1002,characters=chars,concatenated_output_sha256=h.hexdigest(),reference='unchanged981CLgenerator',seed=993000002)

def main():
 clock('stage1_controls_before');out=[]
 for j,model in enumerate(ORDER):
  row=dict(model=model,status='FAILED_CONTROL')
  try:
   row['A27']=a27(model,j)if model!='CL'else a27cl()
   rng=random.Random(993000000+j);spec=next(s for s in CATALOG if s['id']==model);chars=0
   for i in range(1002):
    w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
    if i<2:
     src=packet('A30',read(R/'FRESHNESS993.json')['ladder_books'][i]['book'],993001000+100*j+i);provenance(src);pt=src['plaintext']
    else:pt=[[rng.randrange(30)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
    expected=encode(model,w,q,pt);actual=encrypt(model,w,q,pt)
    assert expected==actual,('PHYSICAL_DISAGREEMENT',i)
    assert all(a!=b for body in actual for a,b in zip(body,body[1:])),('ADJACENT_EQUAL',i)
    chars+=sum(map(len,pt))
   row['physical']=dict(fresh_full_plants=2,random_triples=1000,characters=chars,seed=993000000+j)
   tiny=[]
   for i in range(12):
    rng=random.Random(993010000+100*j+i);q=list(range(83));rng.shuffle(q);fixed=q[:]
    for y in rng.sample(range(83),3):fixed[y]=-1
    dom=[[0,1],[0,1],[0],[0]]if model!='CL'else[[0,1]for _ in range(4)]
    w=[rng.choice(d)for d in dom];pt=[[rng.randrange(30)for _ in range(5+b)]for b in range(3)];ct=encrypt(model,w,q,pt);crib=[b[:i%4]for b in pt]
    truth=oracle(model,ct,crib,dom,fixed)
    s=call(f'control_set_{model}_{i}',model,ct,crib,cap=30,fixedq=fixed,domains=dom,mode=1,limit=10000)
    hh=hits(s['name']);assert s['exhaustive']and keyset(hh)==truth,('EXHAUSTIVE_SET_MISMATCH',i,len(truth),len(hh))
    tiny.append(dict(case=i,alphabet=30,N=83,unknown_names=3,nominal_keys=math.prod(map(len,dom))*6,legal=len(truth),set_sha256=hashlib.sha256(repr(sorted(truth)).encode()).hexdigest(),sets_equal=True))
   row['reduced_exhaustive']=tiny
   dom=[[0]for _ in range(4)];ct=[[0],[1]];crib=[[0],[0]]
   baseline=call(f'control_collision_{model}',model,ct,crib,cap=5,domains=dom)
   mutant=call(f'fault_collision_{model}',model,ct,crib,cap=5,domains=dom,fault=1,verify=False)
   caught=baseline['exhaustive']and baseline['hits']==0 and any(sorted(h['q'])!=list(range(83))for h in hits(mutant['name']))
   assert caught,'NAMING_FAULT_NOT_CAUGHT'
   q=list(range(83));w=[1,1,0,0]if model!='CL'else[1]*4;pt=[[0,1,2,3,4,29,28,27,0,1]];ct=encrypt(model,w,q,pt)
   dom=[[0,1],[0,1],[0],[0]]if model!='CL'else[[0,1]for _ in range(4)]
   s=call(f'control_drop_{model}',model,ct,pt,cap=5,fixedq=q,domains=dom,mode=1)
   skip=((w[0]*30+w[1])*30+w[2])*30+w[3]
   m=call(f'fault_drop_{model}',model,ct,pt,cap=5,fixedq=q,domains=dom,mode=1,fault=2,skip=skip)
   dropped=keyset(hits(s['name']))!=keyset(hits(m['name']))and m['words']==s['words']-1;assert dropped,'DROP_FAULT_NOT_CAUGHT'
   src=packet('A30',read(R/'FRESHNESS993.json')['ladder_books'][0]['book'],993020000+j);bad=[b[:]for b in src['plaintext']];bad[0][28]=(bad[0][28]+1)%30
   broken=not all(bad[b][s:s+n]==bad[c][t:t+n]for b,s,c,t,n in src['pairs']);assert broken,'PASSAGE_FAULT_NOT_CAUGHT'
   row.update(status='PASS',faults=dict(nonbijective_naming=caught,dropped_keyword=dropped,broken_passage=broken))
  except Exception as e:
   row['failure']=repr(e)
  out.append(row);write(R/'ADAPTER_CONTROLS993.json',dict(rows=out,repair_rule='Failed priors drop; no repair to match'));clock('stage1_prior_control_checkpoint',model=model,status=row['status'])
 write(R/'ADAPTER_CONTROLS993.json',dict(rows=out,repair_rule='Failed priors drop; no repair to match'))
 clock('stage1_checkpoint',passed=[r['model']for r in out if r['status']=='PASS'])
if __name__=='__main__':main()
