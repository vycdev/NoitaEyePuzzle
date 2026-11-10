"""Fresh paired prose plants; known puzzle keys used only to check witnesses."""
from cr1257_sat import *
from cr1257_pairs import pair_prepass
from cr1257_encode import PlantEncoder
from cr1257_plants import source,key,encode,physical,edit,actual_maps,glyph_generator,exponent_of
from cr1257_exact import canonical,extends,commuting,power

def eligible(inst):
 uses=collections.defaultdict(list)
 for a,v in enumerate(inst.atoms):
  for c in (v['left'],v['right']):uses[tuple(c)].append(a)
 basecells={tuple(c)for ab in inst.base for c in ab}
 return [(c,aa[0])for c,aa in sorted(uses.items())if len(aa)==1 and c not in basecells]

def edited(z,deck,us,inst,k,seed):
 coder=PlantEncoder(deck,us);rng=random.Random(seed);choices=eligible(inst);rng.shuffle(choices);cur=[r[:]for r in z];chosen=[];atoms=[];attempts=0
 # Sequential closure-undetected substitutions; all different physical cells,
 # each affecting exactly one window equality, no immutable background edge.
 for cell,a in choices:
  if len(chosen)==k:break
  if a in atoms:continue
  values=[v for v in range(27)if v!=cur[cell[0]][cell[1]]];rng.shuffle(values)
  for value in values:
   zz=[r[:]for r in cur];zz[cell[0]][cell[1]]=value;ct=coder(zz);attempts+=1
   if inst.fastclose(ct):
    cur=zz;chosen.append(dict(cell=list(cell),atom=a,old=z[cell[0]][cell[1]],new=value));atoms.append(a);break
 assert len(chosen)==k,('EXCLUSIVE_UNDETECTED_MENU_EXHAUSTED',k,len(chosen),len(choices),attempts)
 return cur,chosen,atoms,attempts

def run():
 clock('stage2_before');assert read(R/'CORRECTNESS.json')['all_passed'];ws,contract=geometry();close=read(R/'EYE_CLOSE_FINAL.json');ks={r['tag']:r['result']['lower']for r in close['rows']if r['drops_allowed']}
 dump('PILOT_PLAN',dict(seed=1257260000,U_seed_offset=500000,U_pair_prepass_seconds=3,U_pair_lower_rule='Three-second shuffled whole-window pair scan, plus a certificate from vertex-disjoint negative pairs and individually impossible windows;4s optimisation seeded by this necessary lower bound. S3 pipeline unchanged. U development before this accelerator is excluded and uses new seeds.',cases_per_language_kind_layout=10,k=ks,source='1252 pinned A27 English/Finnish books; fresh offsets and puzzle keys; full S3/U equality projection and all 36 shared opening forks.',edit_law='Sequentially select closure-undetected substitutions from randomly ordered physical cells touching exactly one candidate window and no fixed background equality. Try all 26 alternate A27 letters in shuffled order, retain first closure-undetected change. No source/key redraw and no selection on squares/commuting price. Exactly k physical edits = k window-cell splits.',variants=['unit whole drops allowed','splits only'],optimiser='Incremental exact SAT cardinality with proof-supported lazy closure/square/extension cuts; 4 seconds per arm and 1 second per b/c call. Caps are lower bounds. Supplied physical commuting witnesses separately certify upper bounds at planted edits, never change fitted output.',threshold_rule='After pilot, choose smallest nonnegative integer T with >=8/10 free delta lower bounds >T and >=8/10 of EACH commuting kind delta upper bounds <=T, separately in BOTH languages, at edited level. One T per layout/variant; freeze before Eye commutation measurements. Missing/capped intervals do not count unless their certified bound suffices. If no T, unpowered.'))
 rows=read(G/'pilot_rows.json')if (G/'pilot_rows.json').exists()else[];resumed=len(rows);chars=1027*len(rows);start=time.monotonic()
 for tag,lang,case in itertools.product(('S3','U'),('en','fi'),range(10)):
  ww=ws[:18 if tag=='S3'else 29];base=contract[tag]['background'];seed=1257260000+500000*(tag=='U')+10000*(lang=='fi')+case
  z,meta=source(ww,base,lang,seed)
  for kind in ('free','abelian','cyclic'):
   if (G/'STOP_PILOT').exists():raise SystemExit('Own cooperative pilot stop; preserve completed checkpoints.')
   if any((r['tag'],r['lang'],r['case'],r['kind'])==(tag,lang,case,kind)for r in rows):continue
   deck,us,h,ee=key(kind,seed+1000000*(1+['free','abelian','cyclic'].index(kind)));ct,states=encode(z,deck,us);inst=Instance(ct,ww,base)
   assert inst.oracle(mode=0)['close'];zz,changes,atoms,attempts=edited(z,deck,us,inst,ks[tag],seed+4000000)
   for noise,text,removed in (('literal',z,[]),('edited',zz,atoms)):
    ct,states=encode(text,deck,us);assert ct==physical(text,deck,us);chars+=sum(map(len,ct));inst=Instance(ct,ww,base);assert inst.oracle(mode=0)['close'];cclose=0
    row=dict(tag=tag,lang=lang,case=case,kind=kind,noise=noise,seed=seed,k=len(removed),source=meta,changes=changes if noise=='edited'else[],edit_attempts=attempts if noise=='edited'else 0,arms=[])
    write(G/f'packet_{tag}_{lang}_{case}_{kind}_{noise}.json',dict(text=text,ciphertext=ct,deck=deck,moves=us,H=h,planted_removals=removed))
    pre=pair_prepass(inst,seed+(noise=='edited')*9000000,cap=3)if tag=='U'else dict(window_conflicts=[],lower=0,matching=[],forced_windows=[],seconds=0)
    write(G/f'prepass_{tag}_{lang}_{case}_{kind}_{noise}.json',pre)
    row['pair_prepass']={k:v for k,v in pre.items()if k not in ('window_conflicts','law')}
    prior=[]
    for drops in (True,False):
     result=inst.solve('comm',drops,cap=4,extension_cap=1,initial=prior,known_upper=None,verbose=False,window_conflicts=pre['window_conflicts'],minimum=pre['lower']);prior=result['cut_supports'];write(G/f'fit_{tag}_{lang}_{case}_{kind}_{noise}_{drops}.json',result)
     # Freeze fitted output before answer-side feasibility checking.
     upper=result.get('upper');witness=None
     if kind!='free':
      repair=inst.oracle(set(removed),mode=2);assert repair['close']and not repair['cores'];closed=dict(classes=repair['maps']);ps=actual_maps(closed,states);assert commuting(ps);fs=canonical(repair['maps']);perms=[next(p for p in ps if all(p[x]==y for x,y in f.items()))for f in fs];assert extends(perms,fs,83)
      price=len({inst.atoms[a]['window']for a in removed})if drops else len(removed)
      assert result['lower']<=price,('WRONG_OPTIMUM',tag,lang,case,kind,noise,drops,compact(result),price)
      upper=min(price,upper)if upper is not None else price
      if kind=='cyclic':
       hh=glyph_generator(deck,h);exps=[exponent_of(hh,p)for p in perms];assert extends([power(hh,e)for e in exps],fs,83)
      witness=dict(cost=price,removed=removed,commuting_maps_checked=len(ps),cyclic_H_checked=kind=='cyclic')
     if result.get('upper')is not None:assert result['upper']>=result['lower']
     row['arms'].append(dict(drops_allowed=drops,c_close=0,c_comm_lower=result['lower'],c_comm_upper=upper,delta_lower=result['lower'],delta_upper=upper,fitted=compact(result),infinite=result.get('infinite',False),planted_feasibility=witness))
    rows.append(row);write(G/'pilot_rows.json',rows)
   clock('stage2_kind_checkpoint',tag=tag,lang=lang,case=case,kind=kind,rows=len(rows),physical_characters=chars)
   print('pilot',tag,lang,case,kind,[(r['noise'],[(a['drops_allowed'],a['c_comm_lower'],a['c_comm_upper'])for a in r['arms']])for r in rows[-2:]],flush=True)

 for tag,lang in itertools.product(('S3','U'),('en','fi')):dump(f'PILOT_{tag}_{lang}',dict(rows=[r for r in rows if (r['tag'],r['lang'])==(tag,lang)]))
 dump('PILOT',dict(packets=len(rows),row_receipts=[f'PILOT_{tag}_{lang}.json'for tag,lang in itertools.product(('S3','U'),('en','fi'))],physical_characters=chars,resumed_packets=resumed,seconds_this_invocation=time.monotonic()-start));summarize(rows);clock('stage2_complete',packets=len(rows),physical_characters=chars)

def summarize(rows):
 groups=[];power=[]
 for tag,drops in itertools.product(('S3','U'),(True,False)):
  selected=[dict(r,arm=next(a for a in r['arms']if a['drops_allowed']==drops))for r in rows if r['tag']==tag]
  for lang,kind,noise in itertools.product(('en','fi'),('free','abelian','cyclic'),('literal','edited')):
   cc=[r['arm']for r in selected if (r['lang'],r['kind'],r['noise'])==(lang,kind,noise)]
   groups.append(dict(tag=tag,drops_allowed=drops,lang=lang,kind=kind,noise=noise,n=len(cc),lower=[r['delta_lower']for r in cc],upper=[r['delta_upper']for r in cc],infinite=[r.get('infinite',False)for r in cc]))
  candidates=[]
  for threshold in range(64):
   counts=[]
   for lang in ('en','fi'):
    free=sum(r['arm']['delta_lower']>threshold for r in selected if (r['lang'],r['kind'],r['noise'])==(lang,'free','edited'))
    accepts={kind:sum(r['arm']['delta_upper']is not None and r['arm']['delta_upper']<=threshold for r in selected if (r['lang'],r['kind'],r['noise'])==(lang,kind,'edited'))for kind in ('abelian','cyclic')}
    counts.append(dict(lang=lang,free_separated=free,commuting_accepted=accepts))
   if all(r['free_separated']>=8 and min(r['commuting_accepted'].values())>=8 for r in counts):candidates.append(dict(threshold=threshold,counts=counts))
  power.append(dict(tag=tag,drops_allowed=drops,powered=bool(candidates),frozen_threshold=candidates[0]if candidates else None))
 dump('PILOT_POWER',dict(distributions=groups,admission=power,threshold_frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),scope='Fresh prior-conditioned structural-price pilot, not a recovered-key gate or independent Eye significance test. Supplied plant witnesses certify upper bounds separately from sealed fitted solver outputs.'))
if __name__=='__main__':run()
