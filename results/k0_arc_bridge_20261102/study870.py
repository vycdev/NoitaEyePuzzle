"""Real 782 sources and 759 nulls; 788 measurement path; K0 eight-swap action."""
from adapter870 import *
import common870 as C870
C870.START='2026-11-02T01:15:49+00:00'
from law870 import drawframe,keybatch,audit,geometry,codec
from decoder870 import decode
from decision870 import *
def textarm(t):return 'IRREG_SB3L' if t=='SB3L' else 'K0_'+t
def source870(t,i,kind):return B782.source782(t,i,textarm(kind))
def packet870(s,k,a,stage):
 S=[];guards=0
 for body in s['pt']:
  c,g=codec(k,body);S.append(c);guards+=g
 support,delay,reader,text=factors(a)
 p=dict(trial=s['trial'],index=s['index'],id=a,machine=k['id'],w=s['w'],stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=S,key=k,key_hash=digest(k),source_hash=s['source_hash'],plan_hash=s['plan_hash'],mode=s['mode'],text_kind=text,settling=3 if text=='SB3L' else 0,slip_q=None,support=support,delay=delay,reader=reader,guards=guards)
 p.update({f:s[f] for f in ['back','back_short','source_tag','back_variant','site_scope','text_tag']})
 p['packet_hash']=digest([p['trial'],a,stage,p['key_hash'],p['source_hash'],S]);return p
def measure870(p):
 r=A788.measure(p)
 import ctypes as ct
 wins=T.H.hits(p['S']);v=[x for h in wins for x in [h['i'],h['j'],h['offset'],h['start'],h['end']]]
 lib=ct.CDLL(str(G/'codec870.dylib'));fn=lib.closures870;fn.argtypes=[ct.c_void_p,ct.c_int];fn.restype=ct.c_uint64
 r['closures']=int(fn((ct.c_int*len(v))(*v),len(wins)));r['closure_status']='EXACT'
 r.update({f:p[f] for f in ['support','delay','reader']})
 return r
def null870(p):
 # The reused null channel verifies ancestry by physically undoing its
 # occurrence transport; use the separate decoder for active K0 guards.
 original=T.W.codec
 def inverse(k,body,physical=False):return decode(body,k)[0] if physical else codec(k,body)[0]
 T.W.codec=inverse
 try:z=A788.null(p)
 finally:T.W.codec=original
 z.update({f:p[f] for f in ['support','delay','reader']});return z
def recount(p,r):
 z=IN.graph(p['S'])|IN.returns(p['S']);ff=FLOOR.floors(p['S'])
 if not z['component_sizes']:z['largest']=0
 for f in ['S2','E8','bins','R','J','M','largest','n5','component_sizes','passages','Omega','gap_counts','gaps64','gaps_total64','doubles']:assert z[f]==r[f],(p['id'],p['trial'],f,z[f],r[f])
 ff['closures']=independent_closures(p['S'])
 for f in ['extras','noncommuting','triangle_agreements','triangle_failures','closures','closures_m','MF']:assert ff[f]==r[f],(p['id'],p['trial'],f,ff[f],r[f])
 return True
def independent_closures(S):
 hs,n=IN.detect(S)
 return FLOOR.cycles([(h.i,h.j,h.d,h.s,h.t) for h in list(hs[:n])],None)
def run(slot,stage,n):
 checkpoint(stage+f'_before_part{slot}',n=n);tic=time.monotonic()
 if stage!='rehearsal':assert read(D/'CONTROLS.json')['passed']
 if stage=='main':assert read(D/'POWER.json')['pass']
 folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists()
 base={'rehearsal':870030000,'pilot':870110000,'main':870200000}[stage]
 arms=PRIMARY;counts=Counter();timing=Counter();dropped=[];accepted=attempted=0;cap=[]
 nullarms=PRIMARY if stage=='rehearsal' else SIDE if stage=='pilot' else []
 nn=8 if stage=='rehearsal' else 64 if stage=='pilot' else 0
 with(folder/'rows.jsonl').open('x') as rf,(folder/'packets.jsonl').open('x') as pf,(folder/'sources.jsonl').open('x') as sf,(folder/'geometry.jsonl').open('x') as gf:
  while accepted<n//2:
   assert C870.elapsed()<13200,'time limit'
   batch=[]
   while len(batch)<min(8,n//2-accepted):
    i=2*attempted+slot;t=base+i;ss={};start=time.monotonic()
    for text in TEXT:ss[text]=source870(t,i,text)
    timing['source']+=time.monotonic()-start;attempted+=1
    bad={text:T.no24(s['pt']) for text,s in ss.items() if T.no24(s['pt']) is not None}
    if bad:dropped.append(dict(trial=t,reasons=bad));continue
    batch.append((t,i,ss))
   start=time.monotonic();jobs=[dict(trial=t,index=i,A=ss['F1L']['A'],frame=drawframe(ss['F1L']['A'],t)) for t,i,ss in batch]
   kk={q['trial']:q['keys'] for q in keybatch(jobs,folder/f'keys{accepted}')};timing['key']+=time.monotonic()-start
   for t,i,ss in batch:
    bases=kk[t];made={}
    for a in arms:
     support,delay,reader,text=factors(a)
     if a=='I_ARC':k=A788.P787.makekey('I_ARC',bases['base'],t)
     else:
      k=copy.deepcopy(bases[support+'_'+reader]);k['d']=delay
      if k.get('not_built'):cap.append(dict(trial=t,id=a,key=k));write(D/f'{stage.upper()}_CAP_PART{slot}.json',cap);raise RuntimeError('capped cell is not zero')
      audit(k)
     start=time.monotonic();p=packet870(ss[text],k,a,stage);r=measure870(p);timing['encode_measure']+=time.monotonic()-start
     assert r['doubles']==0;rowcheck(r,stage,read(D/'PLANS.json'))
     if stage=='rehearsal':
      for b,c in zip(p['pt'],p['S']):assert decode(c,k)[0]==b
      recount(p,r)
     pf.write(canonical(p)+'\n');rf.write(canonical(r)+'\n');counts[a]+=1
     if support=='K0Q' and delay==0 and reader=='FIXED' and text=='F1L':gf.write(canonical(dict(trial=t,language=p['language'],**geometry(k)))+'\n')
     if a in nullarms and accepted<nn//2:
      start=time.monotonic();pn=null870(p);rn=measure870(pn);timing['null']+=time.monotonic()-start
      rowcheck(rn,stage,read(D/'PLANS.json'))
      if stage=='rehearsal':recount(pn,rn)
      pf.write(canonical(pn)+'\n');rf.write(canonical(rn)+'\n');counts[a+'_NULL']+=1
    for s in ss.values():sf.write(canonical(s)+'\n')
    accepted+=1
   for f in [rf,pf,sf,gf]:f.flush()
   write(D/f'{stage.upper()}_PROGRESS_PART{slot}.json',dict(accepted=accepted,n=n//2,counts=dict(counts),seconds=time.monotonic()-tic,timing=dict(timing)))
   print('870_PROGRESS',stage,slot,accepted,round(time.monotonic()-tic,2),flush=True)
 expected={a:n//2 for a in arms};expected.update({a+'_NULL':nn//2 for a in nullarms})
 rs=list(map(json.loads,(folder/'rows.jsonl').open()));validate(rs,expected,stage,read(D/'PLANS.json'))
 write(D/f'{stage.upper()}_COUNTS_PART{slot}.json',dict(expected=expected,actual=dict(counts),seconds=time.monotonic()-tic,timing=dict(timing),dropped=dropped,cap_hits=0))
 checkpoint(stage+f'_complete_part{slot}',counts=dict(counts),seconds=time.monotonic()-tic)
def prepare():
 plans={text:digest(B782.plan782(textarm(text))) for text in TEXT};write(D/'PLANS.json',plans)
 write(D/'PROTOCOL.json',dict(utc=utc(),cells=PRIMARY,stage_n=dict(rehearsal=8,pilot=128,main=1024,nulls_selected=512),K0_side=SIDE,selection='CMm5 then LATE5 then F1L then listed order; best other excludes both K0-side own-text candidates',labels=LABELS,ratio_test='Conservative simultaneous one-sided Clopper-Pearson bounds; alpha .002 split equally; paired exact sign tails for superiority',root='literal site 0; stop its single S-cycle prefix at the 14th F site; reject cycles with fewer14 F sites; no restart',reader='IRREG includes independent no-neighbour bank and S=+1, as740; rotating naming uses sum(pending+1), exactly740. Regions uniform F superset of new bank; same original K0 guard retained.',acceptance='Fixed: unchanged U_a(R) excludes read[a]. IRREG: all U_a(R) disjoint R; S(R) disjoint R already. FIFO3 uses original guard, active when needed; no additional guard.',posthoc='Bridge designed after866; all Eye-derived map/sites and thresholds exposed. Root convention, toy scaling, ratio test and best-other tie convention fixed before main.'))
 checkpoint('bridge_defined',cells=len(PRIMARY),plans=plans)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
