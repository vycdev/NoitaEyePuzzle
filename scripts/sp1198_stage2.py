"""Equal-time exposed pilot; ordering never supplies a proof."""
from sp1198_tree import *
from sp1198_controls import crib_for,grade,physical

def training():
 x=read(R/'LETTER_ORDER1198.json');text=' '.join((ROOT/b['normalized']['path']).read_text() for b in x['training']);counts=collections.Counter(re.findall('[a-z]+',text));words=[w+' ' for w,n in sorted(counts.items(),key=lambda v:(-v[1],v[0]))[:2000]];assert len(words)==2000
 out=dict(order=x['unigram_order'],bigram=[x['conditional_order'][str(a)] for a in range(27)],words=[[ABC.index(c) for c in w] for w in words]);write(R/'BRANCH_ORDER1198.json',dict(source=pin(R/'LETTER_ORDER1198.json'),words=2000,order=out['order'],word_order_sha256=hashlib.sha256(json.dumps(out['words']).encode()).hexdigest(),ranking='Training order only: unigram first, conditional bigram next; space/vowel/consonant class before letters; top2000 pooled training words then all27singleletterfallbacks. No target or planted answer used.'));write(G/'inputs/branch_order.json',out);return out

def certify(ct,o,remaining,tag):
 leaves=o.get('leaf_prefixes',[]) or (o.get('frontier',[]) if o.get('completed_depth')==12 else []);rows=[];start=time.monotonic()
 for z,p in enumerate(leaves):
  rem=remaining-(time.monotonic()-start)
  if rem<4:break
  r=call(dict(model=host('LP'),ct=ct,crib=prefix_crib(ct,p),engine='A'),min(35,rem-.5),f'{tag}_G12_{z}');rows.append(dict(prefix=p,result=r))
  if r['status']=='SAT':break
 return rows

def main():
 clock('stage2_start');order=training();budget=100;B=8
 write(R/'PILOT_FREEZE1198.json',dict(before_pilot=True,B=B,per_case_budget=budget,per_mode_cases=6,depth=12,modes=['letters','classes','words'],F_MAX='floor(per_case_budget / worst measured mean depth1 node cost among plants); must be at least maximum measured plant depth1 open count. Explicit language beam only when frontier exceeds that value; beam discards are never proofs.',order=pin(G/'inputs/branch_order.json'),tree_share=True,leaf_certifier='Unchanged pinned engine A with G12, within the same case budget. Reserve20percent for certification when depth12 endpoints exist.'))
 pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'];cases=[]
 for i,p in enumerate(pp[:2]):
  a=read(ROOT/p['packet']['answer']['path']);cases.append(dict(tag=f'plant{i}',kind='plant',ct=a['ciphertext'],true=a['plaintext'][0][:12]))
  cases.append(dict(tag=f'null{i}',kind='null',ct=read(ROOT/p['null']['path'])['ciphertext'],true=None));rng=random.Random(1198101000+i);cases.append(dict(tag=f'iid{i}',kind='iid',ct=[[rng.randrange(83) for _ in range(n)] for n in L],true=None))
 rows=[];decisions=[]
 for mode in range(3):
  # For chunks the complete depth1 profile is its required single-letter fallback.
  calibration=[]
  for c in cases:
   o=treecall(dict(model=host('LP'),ct=c['ct'],depth=1,B=B,mode=1 if mode==1 else 0,**order),15,f'pilot_m{mode}_{c["tag"]}_d1');calibration.append((c,o,profile(o,c['true'])))
  plants=[p for c,o,p in calibration if c['kind']=='plant'];cost=max(sum(l['seconds'] for l in p['levels'])/max(1,sum(l['nodes'] for l in p['levels'])) for p in plants);opens=max((p['levels'][0]['open'] if p['levels'] else 0) for p in plants);width=int(budget/max(cost,1e-6));eligible=width>=opens
  decision=dict(mode=mode,cost=cost,F_MAX=width,depth1_open_count=opens,status='ELIGIBLE' if eligible else 'UNPOWERED_BY_COST');decisions.append(decision)
  for c,o,p in calibration:
   cert=[];rem=max(0,budget-p['seconds']);full=None
   if eligible and rem>5:
    full=treecall(dict(model=host('LP'),ct=c['ct'],depth=12,B=B,mode=mode,F_MAX=width,**order),max(2,.8*rem),f'pilot_m{mode}_{c["tag"]}_tree');cert=certify(c['ct'],full,budget-p['seconds']-full['monitor']['seconds'],f'pilot_m{mode}_{c["tag"]}')
   prof=profile(full,c['true']) if full else p;true_kept=bool(c['true'] and any(v['prefix']==c['true'] for v in cert));win=c['kind']=='plant' and true_kept and any(v['result']['status']=='SAT' and v['prefix']==c['true'] for v in cert)
   rows.append(dict(mode=mode,tag=c['tag'],kind=c['kind'],calibration=p,profile=prof,certifications=cert,true_prefix_certified=true_kept,win=win));write(R/'PILOT_PROGRESS1198.json',dict(decisions=decisions,rows=rows))
 winners=[]
 for mode in range(3):
  rr=[r for r in rows if r['mode']==mode];wins=sum(r['win'] for r in rr);iid=all((r['profile']['levels'] and r['profile']['levels'][0]['open']==0 and r['profile']['completed_depth']>=1) or r['profile'].get('root_conflict',False) for r in rr if r['kind']=='iid');
  if wins>=1 and iid:winners.append(mode)
 status='POWERED' if winners else 'TREE_UNPOWERED';out=dict(status=status,rows=rows,decisions=decisions,powered_modes=winners,chosen_mode=winners[0] if winners else None,per_case_budget=budget,B=B,no_Eye_bytes=True)
 write(R/'PILOT1198.json',out);write(R/'OWNER_GATE1198.json',dict(status='PENDING' if winners else 'NOT_RUN_UNPOWERED',plants=0,nulls=0));clock('stage2_complete',status=status);checkpoint('stage2 equal-time letters classes words pilot F_MAX power decision')
if __name__=='__main__':main()
