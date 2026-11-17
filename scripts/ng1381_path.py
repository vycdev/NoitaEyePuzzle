#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-seal exact best-expanded-state diagnostic from observational key logs."""
from ng1381_run import *
beg=awake();assert (R/'STAGE2_SEALED.json').exists();p=parse_input(BR/'inputs/MAIN_EN_a.txt');ans=truth('EN_a')['key'];want=np.array([1<<((v+1)%29) for row in ans['T'] for v in row]+[1<<v for v in ans['q']],dtype=np.uint32);path=G/'outputs/DECODE_MAIN_EN_a.json.path.bin';length=4+4*len(want);powers=(np.uint32(1)<<np.arange(29,dtype=np.uint32));lookup={v:x for x,v in enumerate(p['readers'])};tabs=[np.load(LB/f'S_en_{i}.npy',mmap_mode='r') for i in range(1,6)];unknown_total=sum(x is None for row in p['crib'] for x in row)
def partial(dom):
 D=dom.reshape(28,29);inverse=((((D[:,:,None]>>np.arange(29,dtype=np.uint32))&1)*powers[None,:,None]).sum(axis=1,dtype=np.uint32));decided=0;score=0.
 def one(mask):
  m=int(mask);return m.bit_length()-1 if m.bit_count()==1 else None
 for ct,cr in zip(p['ciphertext'],p['crib']):
  pos={};upto={};body=[]
  for t,g in enumerate(ct):
   if g not in pos:
    v=one(inverse[27,g])
    if v is None:break
    pos[g]=v;upto[g]=0
   blocked=False
   while upto[g]<t:
    v=one(inverse[body[upto[g]],pos[g]])
    if v is None:blocked=True;break
    pos[g]=v;upto[g]+=1
   if blocked:break
   x=lookup.get(pos[g]);assert x is not None and (cr[t] is None or x==cr[t])
   if cr[t] is None:
    order=min(5,t+1);ix=0
    for z in body[-(order-1):] if order>1 else []:ix=27*ix+z
    score+=float(tabs[order-1][27*ix+x]);decided+=1
   body.append(x)
 return decided,(score/decided if decided else -3.5)+.35*decided/max(1,unknown_total)
best=None;ordinal=0;bydepth=collections.Counter()
with path.open('rb') as f:
 while True:
  rec=f.read(length)
  if not rec:break
  assert len(rec)==length;ordinal+=1;depth=struct.unpack('<I',rec[:4])[0];dom=np.frombuffer(rec[4:],dtype='<u4');count,priority=partial(dom);rank=(priority,count,depth,-ordinal);bydepth[depth]+=1
  if best is None or rank>best['rank']:best=dict(rank=rank,depth=depth,ordinal=ordinal,dom=dom.copy(),unknown_decoded=count,priority=priority)
assert ordinal==read(G/'outputs/DECODE_MAIN_EN_a.json')['nodes']
ancestry={};ordinal=0
with path.open('rb') as f:
 while ordinal<best['ordinal']:
  rec=f.read(length);ordinal+=1;depth=struct.unpack('<I',rec[:4])[0];dom=np.frombuffer(rec[4:],dtype='<u4')
  if depth<=best['depth'] and np.all((best['dom']&~dom)==0):
   assert depth not in ancestry,'NONUNIQUE_KEY_BRANCH_ANCESTOR';bad=np.flatnonzero((dom&want)==0);ancestry[depth]=dict(depth=depth,expansion=ordinal,truth_compatible=len(bad)==0,wrong_cells=[dict(letter=int(v)//29 if v<27*29 else 'Q',position=int(v)%29,allowed=int(dom[v])) for v in bad[:8]])
assert set(ancestry)==set(range(best['depth']+1)),(set(ancestry),best['depth'])
first=next((ancestry[d] for d in range(best['depth']+1) if not ancestry[d]['truth_compatible']),None)
result=dict(status='PASS',elapsed_seconds=awake()-beg,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,expansions=ordinal,best_expansion=best['ordinal'],best_depth=best['depth'],best_unknown_decoded=best['unknown_decoded'],best_priority=best['priority'],first_wrong_commitment=first,ancestry=[ancestry[d] for d in sorted(ancestry)],selection='Maximum frozen frontier priority, decided count, depth, then earliest expanded tie. Earliest expanded tie has the lowest serial among ties because serials increase monotonically. Only expanded states considered.',ancestry_proof='Binary branch alternatives impose disjoint key-cell domains. A logged earlier state contains the selected full key domain iff it is on that path; exactly one ancestor at every depth was checked.',sealed_before_truth=True)
# Keep expanded total separately from second-pass ordinal.
result['supersedes']='DIAGNOSTICS best_state_* fields only: this reconstruction includes the frozen depth tie-break. Nogood truth-compatibility audit in DIAGNOSTICS remains valid.'
result['total_expanded']=read(G/'outputs/DECODE_MAIN_EN_a.json')['nodes'];write(Path(sys.argv[1]),result)
