"""Authenticate the explicitly authorized step632 closure; freeze before groups."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import datetime as dt, hashlib, json, math, pathlib, shutil
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; OLD=ROOT/'results/action_strength_dose_v2_20261030'
def save(n,q):
    p=D/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    pins={}
    for q in json.loads((OLD/'AUTHENTICATION_621.json').read_text())['files']:
        if q['destination'].startswith(str(OLD.relative_to(ROOT))+'/reused611/'):
            pins[q['destination']]=q
    for q in json.loads((OLD/'FREEZE.json').read_text())['files']:pins[q['path']]=q
    copies=[]
    for rel,q in sorted(pins.items()):
        p=ROOT/rel;b=p.read_bytes();assert sha(b)==q['sha256'],rel
        dest=D/'vendor632'/p.relative_to(OLD);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
        copies.append(dict(source=rel,destination=str(dest.relative_to(ROOT)),bytes=len(b),sha256=sha(b)))
    books=[]
    for q in json.loads((OLD/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files'][:9]:
        rel=(ROOT/q['destination']).relative_to(OLD/'generated/public')
        candidates=[ROOT/q['destination'],ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/q['destination'],pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel]
        source=next((p for p in candidates if p.is_file()),None)
        if source is None:raise FileNotFoundError(str(rel))
        b=source.read_bytes();assert sha(b)==q['sha256'],str(source)
        dest=D/'generated/public'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
        books.append(dict(source=str(source),destination=str(dest.relative_to(ROOT)),bytes=len(b),sha256=sha(b)))
    save('INPUTS.json',dict(status='PASS',code=copies,books=books,prior_results_used=False,public_fixture_regenerated=True))
    ref=(OLD/'worker621.cjs').read_text().replace("__dirname+'/reused611/vendor'","__dirname+'/vendor632/reused611/vendor'").replace("'./reused611/","'./vendor632/reused611/").replace('[632000000,','[650000000,').replace('outside632 closure','outside650 closure')
    (D/'reference650.cjs').write_text(ref)
    for folder in ('tmp','cache'):(D/'generated'/folder).mkdir(exist_ok=True)
    rows=[]
    def add(id,persona,rule,new,nearest,reason,mask=False,conc=False,nondeck=False,priority=100):
        rows.append(dict(id=id,persona=persona,rule=rule,new_scoped=new,nearest_prior=nearest,novelty_reason=reason,mask_route=mask,concentration_route=conc,nondeck=nondeck,priority=priority,parameters='N83,m41,A27 EN/A30 FI,B4,phase0 at reset; toy N7,N8,N9,A2',mechanical_bits=0 if nondeck else math.lgamma(84)/math.log(2),static_label_naming_bits=math.lgamma(84)/math.log(2),deduced_bits=0,covariance='Same batch phase: pending input flushes within4 common letters; scalar group difference or relative deck is thereafter fixed. Different phases: no claim; exhaustive check scheduled.',mask_probability='Selected three non-deck routes: probability1 on two aligned aggregate-equal, pointwise-unequal four-letter forks separated by a common block, followed by13 common letters. Constructed reachability, not pinned-source rate.' if mask else None,high_return_property='Pair-level rate of equal batch signatures, plus resumed source agreement and common phase; no pair identity is encoded.' if conc else None))
    p='Double-entry bookkeeper closing batches'
    add('D_BATCH_SUM',p,'Emit D[2a+(t mod2)]. After each4th input apply T_sum(batch) on the right, a fixed keyed permutation separately inside both41-site parity banks; site82 fixed. No other update.',True,'IM13-PD; IM23-DB8; IM31-WB','Aggregate-indexed batch permutation, not ordered delayed letter actions.',True,True,False,3)
    add('R_BATCH_SUM',p,'Emit L[2*((a+q) mod41)+(t mod2)]. On each4th input q<-q+sum(batch) mod41. q0=0; no persistent permutation.',True,'IM13-SC; IM13-PD; IM30-LOCK_RESERVOIR','A four-tick accounting close acts on a scalar translation, not a generic register-size census.',True,True,True,0)
    add('D_BATCH_NET',p,'D_BATCH_SUM, but select T by sum((-1)^j*(a_j+1)) mod41, j0..3.',True,'IM31-PIPE_ALT; IM13-PD','Signed net balance closes once per batch; it is not a sliding queue.',True,True)
    add('R_BATCH_COUNTS',p,'R_BATCH_SUM, but q adds the count of batch letters whose public rank is even.',False,'IM19-GC4; IM13-SC','Class count plus old phase-register principle; conservative extension.',True,True,True)
    p='Music engraver of da capo and first/second endings'
    add('R_BATCH_XOR',p,'Emit L[2*P_q(a)+(t mod2)], where P1 swaps neighboring reader addresses, fixes the last if odd, and P0=I. At each4th input q<-q XOR XOR_j(a_j mod2). q0=0.',True,'IM19-BP4; IM13-PD; IM19-CY4','A committed four-note parity controls an involutive ending; no sliding register.',True,True,True,1)
    add('D_BATCH_REPEAT',p,'D_BATCH_SUM, but T is selected by the six within-batch equality bits in lexicographic pair order, interpreted mod41.',True,'IM23-EQ8; IM22-EF4','Whole-batch equality signature commits once per bar.',True,True)
    add('R_BATCH_ENDING',p,'R_BATCH_XOR, but toggle iff first and fourth batch letters agree.',False,'IM19-CY4; IM13-PD','Endpoint equality automaton plus batch gate, conservative extension.',True,True,True)
    add('D_BATCH_REPRISE',p,'D_BATCH_SUM, but T is selected by (a0+a3-a1-a2) mod41.',False,'IM31-PIPE_ENDPOINT; IM31-PIPE_ALT','Endpoint checksum is an extension.',True,True)
    p='Synchromesh gearbox fitter'
    add('D_BATCH_MESH',p,'D_BATCH_SUM, but T is selected by sum(a_j*a_(j+1 mod4)) mod41.',True,'IM23-CW8; IM13-PD','A cyclic adjacent-product aggregate has distinct kernel from ordered products.',True,True)
    add('D_BATCH_RATIO',p,'D_BATCH_SUM, but T is selected by product(a_j+1) mod41.',False,'IM23-LQ8; IM13-PD','Multiplicative checksum extension.',True,True)
    add('R_BATCH_NEUTRAL',p,'R_BATCH_SUM, but q adds0 when batch sum mod41=0, otherwise1.',False,'IM14-EB; IM13-SC','Old activation-gate principle under a batch close.',True,True,True)
    add('D_BATCH_LATCH',p,'D_BATCH_SUM, but hold T=I when the batch has fewer than3 distinct letters, otherwise use T_sum.',False,'IM14-EB; IM31-DARK_DRY','Content activation-gate extension.',True,True)
    p='Tide-predicting machine operator'
    add('R_BATCH_MOMENT',p,'Emit L[2*((a+q) mod41)+(t mod2)]. At each4th input q<-q+a0+2a1+2a2+a3 mod41; q0=0.',True,'IM13-CS; IM31-PIPE_ALT; IM13-PD','Symmetric four-tick quadrature commits a scalar moment, rather than leaking or sliding.',True,True,True,2)
    add('D_BATCH_AREA',p,'D_BATCH_SUM, but T is selected by a0*a2-a1*a3 mod41.',True,'IM23-CW8; IM13-PD','Bilinear signed area of a completed batch has a different cancellation kernel.',True,True)
    add('R_BATCH_CURVATURE',p,'R_BATCH_SUM, but q adds a0-3a1+3a2-a3 mod41.',False,'IM31-PIPE_ALT; IM13-CS','Higher signed checksum, conservative extension.',True,True,True)
    add('D_BATCH_RANGE',p,'D_BATCH_SUM, but T is selected by max(batch)-min(batch).',False,'IM31-SORT_WINDOW; IM13-PD','Batch order-statistic extension.',True,True)
    save('MENU.json',dict(size=len(rows),new=sum(r['new_scoped'] for r in rows),personas=4,rows=rows,selected=[r['id'] for r in sorted(rows,key=lambda r:r['priority'])[:4]],scope='Concrete mechanism novelty only, not a new abstract cipher family. No unselected arms are executed.'))
    arms=[r['id'] for r in sorted(rows,key=lambda r:r['priority'])[:4]]
    order=[v for a in ['K0','QT_TC6_3','R_6_3']+arms for v in (a,a+'_NULL')]
    save('PROTOCOL.json',dict(step=650,namespace=650000000,arms=arms,row_order=order,source='632 unchanged TB3/A+BE3, nine authenticated public books; EDIT_NAMESPACE650000000',stages_minutes=[60,45,40],cap_seconds=14400,reserve_seconds=1200,one_worker=True,repair_budget=dict(logic_numerical=1,formatting_only=3,second_logic='FAILED_CONTROL'),toy=dict(N=[7,8,9],A=2,words='all binary words lengths0..9',phases=[0,1,2,3],covariance='all binary common words length9, all phase pairs, all scalar-state pairs; ignore first4 outputs; count mapping or inverse-map contradictions. For deck enumerate all two-letter prefixes and all phases with seeded key. Also recurrent periodic witness search.'),arm_rule='Frozen priority R_BATCH_SUM,R_BATCH_XOR,R_BATCH_MOMENT,D_BATCH_SUM; admit phase-conditional covariance to Eye check; drop any arm with same-phase violation. Cross-phase violations are findings, not repairable controls. If none remain, NO_COVARIANT_ARM.',eye=dict(statistic='max residue count / number of canonical passages; also report all four residues and every passage pair/starts. Residue is (other_start-start) mod4.',K0_n=64,K0_base=650100000,reference='Fresh EN32/FI32 groups, balanced books, canonical detector; central95 order-statistic interval [sorted index1,index62], freeze before Eye read.',keep='Strict batch arms require Eye concentration strictly greater than K0 central95 upper AND residue0 uniquely modal; otherwise drop all strict batch arms. Even a pass is conditional evidence, not proof all detected maps are guaranteed.',access='One raw messages.json read after all Stage2 controls; no hash, key, plaintext, output labels or arrows saved. Only canonical count/starts/residues; require18 maps.'),pilot=dict(n=64,base=650200000,en=32,fi=32,instrument='Exact two-sided paired sign-flip K0-null noncommutation p<=.05; first16 predeclared pairs give the exact instrument; full64 selection scores excluded from main.',concentration_power='Exact whole concentration route rule at n512, arm tail probability.10, K0.004, own-null.004; count>=ceil(.05*n), paired p<=.01 vsK0 and arm count>own-null; >=.80 required.',kills='Any double; joints0/64 with K0>=8/64',select='At most2; descending natural exact mask rate, descending concentration-tail rate, descending corners, descending joints, frozen priority; retain best mask/concentration route; retain one non-deck if surviving.'),main=dict(n=512,fallback_n=256,base=650300000,threshold='7n/64',whole_power='exact shared-arm conditional paired corner power at arm9/64,K02/128,null1/128 times independent joint gate with each joint probability51/128; >=.80',fallback='If doubled runtime forces256 and whole power<.80, complete cohort DESCRIPTIVE_ONLY and no verdict above NONE.',validation='All corners plus first8EN/8FI per arm reencrypt/decode independently;16balanced blocks slow recount; null no-double/protected-block check; empty rebuild canonical JSON.'),floors=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25),corner=dict(S2=[45,95],occupancy_1_4_max=6/144,occupancy_5_8_min=8/144,zero_triangle_conflicts=True),mask='Equality positions0..48 exactly24 equal,4 unequal,4 equal,4 unequal,13 equal; do not constrain remainder.',concentration='Within lag1..32 postfork per-pair returns; fixed pair(0,1)+(6,8); selected two largest pair counts; tail share>=29/66, S2>0; whole groups unit.',verdict_order=['FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','NULL_REACHES if arm corners>=1 and null>=arm','CANDIDATE','PARTIAL','FLOOR_TRADEOFF','NONE'],weights=dict(CANDIDATE='host+3,Heavy-2,next-largest-other-1',PARTIAL='host+1,Heavy-1',NONE='Heavy+1,Unknown-1',others='none'),host=dict(D_BATCH_SUM='Context',R_BATCH_SUM='Unknown',R_BATCH_XOR='Unknown',R_BATCH_MOMENT='Unknown'),excluded='No632 rail grid fitted/retuned; R_6_3 reference only. No642 results,548/523/475/504/511/599 arms as experimental candidates, no LF repair,589 register-size census or source-law changes.',input_safety='No forbidden step results, scratch/private fixture, game, other-process or system settings access.'))
    save('STAGE1_CHECKPOINT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='FROZEN_BEFORE_GROUPS',menu_size=16,new_count=8,arms=arms))
if __name__=='__main__':main()
