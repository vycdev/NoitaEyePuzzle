"""Fresh synthetic controls with independently proved finite premises."""
from m1r1210_xrun import *
def decode_literal(cfg,k,sig,ct,alphabet):
 # A separate deterministic enumerator: a complete key and previous decoded
 # letter fix an injective27-site map, so at most one letter is possible.
 rows=[]
 for b,rr in enumerate(ct):
  out=[]
  for t,g in enumerate(rr):
   h=((t if t<49 else t-ALIGN[b]+k['offsets'][b])+(k['tau'][out[-1]]if t else 0))%k['period']+k['period']*k['rank'];options=[]
   for a in alphabet:
    x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;sc=score('PROUHET13',h,x);r=sum(score('PROUHET13',h,y)<sc for y in range(83))
    if t>=49 and b:
     e=2*b+1
     while math.gcd(e,82)!=1:e+=1
     r=(pow((r+3*b)%83,e,83)+b*b)%83
    if sig[r]==g:options.append(a)
   if len(options)!=1:return None
   out.append(options[0])
  rows.append(out)
 return rows
def signature(o):
 k=key(o);return (k['multiplier'],k['shift'],k['tau'][0],k['tau'][26],tuple(map(tuple,o['plaintext'])))
def main():
 clock('stage2_controls');cfg=config();r=random.Random(1210200000);reduced=[];reflection=None
 for i in range(12):
  crossing=i>=6;lengths=[55,57,0,0,0,0,0,0,0]if crossing else[2+i,3+i,0,0,0,0,0,0,0]
  k=dict(period=13,rank=0,multiplier=17,power=1,shift=8,offsets=[0]*9,tau=[0]*27);k['tau'][0]=r.randrange(3);k['tau'][26]=r.randrange(3);sig=r.sample(range(83),83);pt=[[r.choice([0,26])for _ in range(n)]for n in lengths];ct=encrypt(cfg,k,sig,pt)
  expected=set();actual=set();calls=[]
  for reflected in [False,True]:
   u,c=(66,(8+28*17)%83)if reflected else(17,8);kk=k|dict(multiplier=u,shift=c);small=fixed(cfg,kk)
   for a,b in itertools.product(range(3),repeat=2):
    tt=[0]*27;tt[0]=a;tt[26]=b;candidate=kk|dict(tau=tt);dec=decode_literal(small,candidate,sig,ct,[0,26])
    if dec is not None:expected.add((u,c,a,b,tuple(map(tuple,dec))))
   tf=[0]*27;tf[0]=tf[26]=-1;o=call(small,ct,10,f'control_reduced_{i}_{int(reflected)}',enumerate=True,alphabet=[0,26],sigma=sig,tau=tf);assert o['status']in('SAT','UNSAT'),'Reachable reduced control capped'
   for q in o.get('solutions',[]):
    actual.add(signature(q))
    if q['plaintext']==[[26-a for a in rr]for rr in pt]and q['key']['multiplier']==66:reflection=dict(case=i,key=q['key'],tau=q['tau'],all_cells_reencrypted=True,source_reflected=True)
   calls.append(dict(status=o['status'],seconds=o['seconds'],solutions=len(o.get('solutions',[]))))
  assert actual==expected,('FAILED_CONTROL',i,len(expected),len(actual));reduced.append(dict(case=i,crosses49=crossing,keys=len(actual),expected_keys=len(expected),equal=True,calls=calls,seed=1210200000))
 dump('CONTROLS1210',dict(status='RUNNING',reduced=reduced))
 full=[];mutants=[]
 for i in range(3):
  k,sig=draw(1210210000+i,cfg);pt=[[r.randrange(27)for _ in range(n)]for n in L];ct=encrypt(cfg,k,sig,pt);small=fixed(cfg,k);o=call(small,ct,20,f'control_full_{i}',sigma=sig,tau=k['tau']);assert o['status']=='SAT'and o['solutions'][0]['plaintext']==pt,('FAILED_CONTROL','full',i,o['status']);full.append(dict(case=i,correct=1027,total=1027,seconds=o['seconds'],reencrypted=True))
  write(G/f'inputs/control_plant_{i}.json',dict(config=cfg,key=k,sigma=sig,plaintext=pt,ciphertext=ct))
  # A full supplied key has only27 possible BOS glyphs. Every mutant places a
  # glyph outside that exact set in a named body's first cell.
  poss={encrypt(small,k,sig,[[a]]+[[]for _ in range(8)])[0][0]for a in range(27)};bad=next(g for g in range(83)if g not in poss)
  for j in range(4):
   cc=[rr.copy()for rr in ct];cc[j][0]=bad;mu=call(small,cc,10,f'control_mutant_{i}_{j}',sigma=sig,tau=k['tau']);assert mu['status']=='UNSAT',('FAILED_CONTROL','mutant',i,j,mu['status']);mutants.append(dict(plant=i,body=j,status='UNSAT',seconds=mu['seconds'],premise='Supplied key fixes BOS map; mutant glyph outside its27-element image',excluded_glyph=bad))
 faults=[]
 for n in [1,2,3]:
  k=dict(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*27);small=fixed(cfg,k);ct=[[b]if b<n+1 else[]for b in range(9)];o=call(small,ct,10,f'control_fault_{n}',alphabet=list(range(n)))
  assert o['status']=='UNSAT',('FAILED_CONTROL','fault',n,o['status']);faults.append(dict(alphabet_size=n,distinct_BOS=n+1,status='UNSAT',seconds=o['seconds'],premise='Identical BOS clock and shared bijection admit at most alphabet_size distinct glyphs'))
 assert reflection
 dump('CONTROLS1210',dict(status='PASS',utc=utc(),reduced=reduced,reduced_comparisons=12,crossing49=6,total_equal_keys=sum(q['keys']for q in reduced),full=full,supplied_full_keys=3,supplied_full_cells=3081,faults=faults,proved_UNSAT_faults=3,mutants=mutants,mutants_rejected=12,exact_power1_reflection=reflection,Eye_bytes_opened=0,independent_enumerator=pin(Path(__file__)),engine=pin(ENGINE),scope='Reduced complete named keys fix sigma, AF pair and inactive tau; they do not prove global uniqueness. Full-size controls supply full keys.'))
 print('CONTROLS PASS12 reduced/6cross49;3full/3081cells;3UNSATfaults;12mutants;reflection',flush=True);checkpoint('stage2 independent inverse-glyph controls PASS')
if __name__=='__main__':main()
