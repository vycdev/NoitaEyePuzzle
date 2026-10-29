"""Step101 lane2 synthetic-only corner-first mechanism marathon."""
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[name]='1'
import collections,datetime as dt,hashlib,json,math,random,re,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated';MAIN=Path('/Users/vycdev/code/NoitaEyePuzzle')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=GEN
import finite_m_redteam_20261029 as F
import verify as V
from scipy.stats import beta,binom,fisher_exact,mannwhitneyu,spearmanr
IDS=['MB','SS','PV','WP','RC','OA','HF','PR','SR','MP','TI','UR']
EYE_B=110.9041095890411;CORNER_B=110.904109589;EYE_C6=32.5091324

def save(n,x):
    p=OUT/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(x) for x in Path(p).open()]
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return {'path':str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def clock(s):return C.checkpoint(s)
def balanced(base,n):
    en=[];fi=[]
    while len(en)<n//2 or len(fi)<n//2:
        target=en if base%9<3 else fi
        if len(target)<n//2:target.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def verify_pins():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for x in read('PROTOCOL.json')['pins']:assert pin(x['path'])==x,x['path']
def runnode(mode,src,dst):
    remain=10800-clock(mode+' before worker')-600;assert remain>0
    env=C.env();env['NOITA_DATA_ROOT']=str(MAIN)
    with (GEN/(dst.name+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remain)],env=env,cwd=ROOT,stdout=log,stderr=log,check=True,timeout=remain)
def generate(stage,base,ids,n,detect=True):
    jobs=[{'stage':stage,'id':id,'trial':t,'detect':detect} for t in balanced(base,n) for id in ids]
    src=GEN/(stage+'_jobs.json');src.write_text(json.dumps(jobs)+'\n');dst=GEN/(stage+'_packets.jsonl')
    runnode('validate' if stage=='validation' else 'batch',src,dst);return rows(dst)
def count(k,n):return {'k':k,'n':n,'rate':k/n,'CP95':[0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]}
def dist(xs,eye=None):
    lo,hi=C.quantile(xs,.025),C.quantile(xs,.975)
    z={'n':len(xs),'median':statistics.median(xs),'central95':[lo,hi],'ranks':[math.ceil(.025*len(xs)),math.ceil(.975*len(xs))]}
    if eye is not None:z.update(eye=eye,inside=lo<=eye<=hi,ge=count(sum(x>=eye for x in xs),len(xs)),le=count(sum(x<=eye for x in xs),len(xs)))
    return z

def ideas():
    specs=[
    ('MB','Packet-traffic modeller','non-iid','Markov burst sizes',True,'After output, update with legal m4 or m28 action; a shared seeded two-state Markov schedule has transition probabilities q/4 and (1-q)/4, stationary high probability q=(d16-d4)/(d28-d4), initial state sampled at q. Decoder knows the schedule. This creates long quiet and burst intervals without switching to an unrelated table.','Quiet stretches retain cross-message frequency alignment while bursts decorrelate individual returns.','RG table toggle is distinct; step94 N1/N2 sizes depend only on current letter.','4,28; stationary probability deduced from saved-key displacement'),
    ('SS','Packet-traffic modeller','non-iid','SPACE-switched size',True,'One common D,S,reader bank and coupled m8/m24 action factories; after SPACE toggle the action size regime, initially m8. The current letter uses the preceding regime. All state resets per message.','Whole-word runs can separate mixing after forks from frequency reinforcement.','Marathon9 RG uses two independent m16 tables; here only size changes in the coupled factory.','8,24'),
    ('PV','Packet-traffic modeller','non-iid','Previous-letter size',True,'A keyed fair bit for each preceding plaintext letter selects m8 or m24 for the current letter, starting from index0. The base D,S,readers are identical across both unchanged factories.','Context-dependent action activity can amplify divergence while preserving typical common-word counts.','IM6 M08 chart and step94 frequency rank are acknowledged; neither selects coupled sparse action size from the previous plaintext symbol.','8,24'),
    ('WP','Packet-traffic modeller','non-iid','Word-position size',True,'Alternate m8/m24 by parity of the number of non-SPACE characters since the previous SPACE; start at zero, emit then update count. Shared D,S,readers and unchanged factories.','Word boundaries interrupt accumulated fork damage while common frequency effects survive.','IM6 M05 word charts are not alternating sparse-action sizes; static N1/N2 not repeated.','8,24'),
    ('RC','Industrial servo engineer','non-iid','Recycled inverse action',True,'Each letter uses its m16 action on its first, third and later odd occurrences, and that same permutation inverse on even occurrences. Counts are per letter and message. Before reading, the deterministic safety guard swaps the last label out of the read bank if needed.','Action cancellation can preserve frequency coherence without identical aligned states, changing the b/S2 coupling.','Old commutators and fixed inverse shuffles are not per-letter occurrence alternation; inverse action is recycled, not a k-cycle shape trial.','16 only'),
    ('OA','Database replication engineer','non-iid','Previous-output size autokey',True,'Use m8 when the previous output label is even or absent and m24 when it is odd. Emit using shared readers, then apply current-letter action of that size; state and previous label reset per message.','A fork changes subsequent size selection immediately, while label-frequency bias remains under the common initial key.','Historical additive ciphertext autokey does not select sparse-deck action size; RG is plaintext table toggle.','8,24'),
    ('HF','Statistical-mechanics modeller','covariance','Fixed homophone leakage layer',False,'At t divisible by4 emit from disjoint keyed two-label pools, one pool per plaintext symbol, alternating its occurrence counter and skipping the last label. Other ticks use the m20 deck. Always update the deck with the current m20 letter action and apply the read-bank safety guard at normal ticks.','A quarter of outputs leak shared plaintext frequencies through fixed pools, reinforcing C6 without requiring shared post-fork continuation; the mixed layer may retain near-flatness.','Extension of IM7 N01/N02 disjoint pools and sparse-deck hybrids; no new abstract mechanism claim.','fraction1/4,m20'),
    ('PR','Industrial servo engineer','covariance','Periodic partial servo resync',True,'Use m16 and, after every8 characters, restore physical sites0..7 to the labels in the common initial deck using ordered exact swaps. Before each read apply the universal last-label guard. Restore operations are causal and known to the supplied-key decoder.','Weak anchoring can reinforce marginal counts while leaving most of the state different after a fork.','Earlier generic anchor-site actions in family catalogue choose one target per letter, not periodic exact multi-site restoration.','8 sites,period8'),
    ('SR','Industrial servo engineer','covariance','Continuous partial servo resync',True,'Use m16 and after every action restore sites0..7 to their initial labels in increasing site order. Read bank safety guard is applied before emission. No full reset or new key is introduced.','A fixed small face reservoir supplies common count biases while unanchored cards continue to diverge.','Extension of generic anchor-site family at abstract level; exact simultaneous8-site restoration with guard is a new scoped law.','8 sites,m16'),
    ('MP','Database replication engineer','covariance','Small message-key perturbations',True,'Use a common m12 key until after zero-based tick24. Before tick25 apply four keyed random physical-site transpositions specific to each message exactly once, then resume the same m12 actions and safety guard. The framing25 is fixed independently of outcomes and preserves every required opening.','Small differing starting states may suppress rejoining more strongly than they erase common label-frequency alignment.','C6-cause independent full keys/resets destroy common alignment; this is a bounded four-swap perturbation.','4 swaps,m12; fixed activation25'),
    ('TI','Database replication engineer','covariance','Shared/private two-deck interleave',True,'Alternate two m12 decks by tick parity, updating only the selected deck. Both start from the common key; before tick25 replace only the odd-tick deck with a recorded independent per-message uniform deck. A last-label guard handles boundaries between decks.','The shared half can retain C6 while the private half suppresses aligned returns.','Earlier faro/pile interleaves concern one permutation; C6 independent-key arm is not a shared/private alternating pair.','m12,one-half private; fixed activation25'),
    ('UR','Statistical-mechanics modeller','covariance','Quenched weighted output bank',False,'No carried deck: 41 keyed favorite labels have weight exp(.22), others exp(-.22). Each causal32-bit plaintext phase seeds an exponential-race weighted permutation; remove the previous label and assign its first A labels to plaintext indices. Update phase=1664525*phase+a+1013904223 modulo2^32. Decoder recreates the bank.','Shared mild label preferences can raise b and C6 even when dynamic phase divergence prevents rejoining.','Extension of IM7 priority/rank banks and existing non-deck bank laws; fixed marginal weights are a new corner test, no novelty credit.','.22 log weight,41 favorites')]
    out=[]
    for id,persona,block,name,new,spec,why,overlap,prior in specs:out.append(dict(id=id,persona=persona,block=block,name=name,new_scoped=new,spec=spec,corner_reason=why,overlap=overlap,frozen_prior=prior,status='KEEP'))
    discarded=[('X01','k-cycle perturbations','KILL scope: running in lane3 step100; no test'),('X02','Displaced copied sources','KILL scope: running in lane1 step99; no test'),('X03','Copies without continuation','KILL scope: running in lane1 step99; no test'),('X04','Shared book windows','KILL scope: running in lane1 step99; no test'),('X05','RG same-size table toggle','KILL duplicate: marathon9 RG; no test'),('X06','Output-dependent arbitrary action without guard','KILL design: can emit adjacent doubles; no test'),('X07','Independent per-message key from tick0','KILL design: violates exact opening relationships; no test'),('X08','Unmasked fixed substitution','KILL design: cannot offer near-flat83-label coverage and doubles-free emission; no test')]
    for id,name,why in discarded:out.append(dict(id=id,name=name,status='KILL preflight',reason=why,new_scoped=False))
    return out

def action_bits():
    stir=[0]*84;stir[0]=1
    for n in range(1,84):
        nxt=[0]*84
        for k in range(1,n+1):nxt[k]=stir[k-1]+(n-1)*stir[k]
        stir=nxt
    N={m:sum(stir[83-d] for d in range(m+1) if (m-d)%2==0) for m in [4,8,12,16,20,24,28]}
    fact=lambda n:math.lgamma(n+1)/math.log(2)
    data={}
    for id in IDS:
        sizes=[4,28] if id=='MB' else [8,24] if id in ['SS','PV','WP','OA'] else [20 if id=='HF' else 12 if id in ['MP','TI'] else 16]
        cells={}
        for A in [27,30]:
            reader=math.log2(83/(83-A))+fact(83-A)-fact(A)-fact(83-2*A)+fact(A)
            base=fact(83)+fact(82)+reader
            extra=136 if id=='MB' else A if id=='PV' else fact(83) if id=='HF' else 36*math.log2(math.comb(83,2)) if id=='MP' else 9*fact(83) if id=='TI' else 0
            mechanical=base+A*sum(math.log2(N[m]) for m in sizes)+extra
            bits=math.log2(N[max(sizes)])+(1 if id=='RC' else 0)
            if id=='UR':mechanical=math.log2(math.comb(83,41))+32;bits=fact(83) # entire weighted bank order upper bound
            cells[str(A)]={'mechanical_parameter_upper_bits':mechanical,'per_letter_action_alphabet_upper_bits':bits,'recovered_restrictions_bits':0}
        data[id]={'sizes':sizes,'cells':cells}
    return {'formula':'N_m=sum unsigned Stirling(83,83-d), d<=m and d=m mod2: exact number of permutations obtainable with m transpositions before legality. Coupled factory/action guards lower or transform support. Mechanical base=log2(83!82!*ordered independent read banks), plus A sum log2(N_m) and used extras. Bounds are not PRNG entropy or distinct cipher counts. Per-letter scoreboard convention=log2 number possible perturbation actions with fixed common shuffle; unions nested for even m, RC inverse adds at most1bit. UR bank orders bounded83!. No key deductions or recovered bits.','N_m':{str(m):{'integer':str(n),'log2':math.log2(n),'sequence_upper_12m':12*m} for m,n in N.items()},'encoders':data}

def freeze():
    clock('Stage1 before catalog freeze');assert not (OUT/'PROTOCOL.json').exists()
    catalog=ideas();save('IDEAS.json',{'personas':list(dict.fromkeys(x['persona'] for x in catalog if 'persona'in x)),'ideas':catalog,'kept':12,'new_kept':10,'preflight_kills':8,'novelty':'Scoped against exact notes/IDEAS and map entries, not worldwide novelty. Four persona occupations absent from reviewed marathons1-9.'})
    save('KEY_BITS.json',action_bits())
    cal=json.loads((GEN/'calibration.json').read_text());save('CALIBRATION.json',{'saved_key_cohort':'all512 step94 main m12/m16 metadata; keys exactly recreated, all matching same-law key hashes. No reference ciphertext redraw.','displaced_points':cal,'m8_m24_half_mean':(cal['8']['mean']+cal['24']['mean'])/2,'m16_target':cal['16']['mean'],'MB_stationary_high':(cal['16']['mean']-cal['4']['mean'])/(cal['28']['mean']-cal['4']['mean']),'other_matching':'m8/m24 equal regimes are4.02% below m16 support; contextual occupancy reported, not retuned. Resync/guard/fixed-layer models deliberately alter effective displacement and are not claimed matched.'})
    p92=json.loads((ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json').read_text())
    code=[ROOT/x['path'] for x in p92['pins'] if x['path'].endswith(('.cjs','.py')) and not Path(x['path']).is_absolute()]
    code += [OUT/'worker.cjs',OUT/'run.py',OUT/'verify.py',ROOT/'scripts/finite_m_redteam_20261029.py',MAIN/'scripts/b_decomposition_20261029.cjs',OUT/'IDEAS.json',OUT/'KEY_BITS.json',OUT/'CALIBRATION.json']
    code += [ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/finite_m_redteam_20261029/SAVED_BASELINES.json',ROOT/'results/finite_m_redteam_20261029/CELLS.json']
    for folder in ['finite_m_card_s2_20261029','finite_m_refine_20261029']:
        man=ROOT/'results'/folder/'GENERATED_MANIFEST.json';code.append(man);meta=json.loads(man.read_text())['files']
        for name in ['main_packets.jsonl','main_scores.jsonl']:
            f=ROOT/'results'/folder/'generated'/name;x=next(x for x in meta if x['path'].endswith('/'+name));assert pin(f)['sha256']==x['sha256'];code.append(f)
    for b in p92['source']['books']:
        f=MAIN/b['path'];assert pin(f)['sha256']==b['sha256'];code.append(f)
    assert pin(ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')['sha256']=='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb'
    p={'task':'step101 lane2 Marathon10 corner-first','start_utc':read('CLOCK_BASE.json')['start_utc'],'freeze_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'cap_seconds':10800,'synthetic_only':True,
    'namespaces':{'validation_and_pilot':101010000,'screen':101100000,'confirm':101200000,'validation_selector':101290001},
    'allocation':'balanced(base,n) interleaves halfEN trial%9<3 and halfFI trial%9>=3, all9books. Validation first8 per encoder; pilot starts base+1000 to avoid reuse. Screen128 and confirm256 paired source trial IDs across encoders; no replacement or source change. Keys use trial as before; extras SHA256([101000000,stream,id/trial/...]) first32bits little endian into unchanged Mulberry32.',
    'source':'Unchanged imported Q.source(trial,A), step90/92 armA totalEye(trial,.6), only9 pinned public books in lane1. No source modification, displaced copy or shared-book-window study.',
    'key_factory':'Unchanged K.makeKey(m,A,trial). Multiple sizes use same key trial, verify identical D,S,read. New state laws wrap actions only. New source plants do not occur until this protocol SHA is saved.',
    'scoring':'Unchanged imported scripts/marathon8b_card_20261029.py, iteration58 detector scripts/marathon8b_detector_20261029.cjs, S2 Q.measure in s2_robust_null_20261029.cjs, C6 imported unedited from lane1 scripts/b_decomposition_20261029.cjs measure(S,{open},[C6]). Scalar masks and detector unchanged.',
    'Eye':{'b':EYE_B,'corner_b':CORNER_B,'C6':EYE_C6,'S2':66,'opportunities':1152,'drop48':48,'drop_opportunities':1120,'scope':'Stored card-v2 scalars plus these supplied constants only; no raw/cached Eye arrays or new Eye computation.'},
    'framing':p92['framing'],'open':C.OPEN,'encoders':catalog,
    'common_guard':'Before normal deck emission, if last output occupies any read site, exchange that site with smallest non-read site. This restores injective no-double bank. Given same prefix state it is identical at fork; distinct letters emit distinct labels. HF disjoint2-face pools skip last; UR excludes last. Full opening tree is validated, including message-specific changes starting25 after all forks.',
    'bits':'KEY_BITS.json exact Stirling counts for unconditioned perturbation permutations, parameter support upper bounds. Decoder-known state adds no free actions; guards transform supports. No recovered-key deductions.',
    'validation':'Each12 encoder8 packets exact supplied-key roundtrip,0..82,zero doubles,Eye lengths,all36 opening LCPs. Any failure kills encoder. Controls supplied-key verified unchanged. Independent Python physical scatter decoder16 random packets per confirmed encoder; independent b/C6/S2 on>=32 random packets maxerror<1e-9; all pins unchanged.',
    'pilot':'64 each unchanged m8/m20/full. S2 m8>m20 and b full<m8, one-sided asymptotic tie/continuity-corrected MannWhitney eachp<.01 else STOP pipeline too weak.',
    'power':{'n':128,'corner_count_threshold':6,'P_ge6_at_p02':float(binom.sf(5,128,.02)),'P_ge6_at_p10':float(binom.sf(5,128,.10)),'interpretation':'Binomial calculation only; about.05 at2% and.99 at10%, no independent-menu family claim.'},
    'screen':{'n':128,'scalar_ranks':[4,125],'statistics':'six scalars,S2,drop48,C6,b/S2Spearman,perlanguage; detector for scalar masks, structure counts only promoted','promote':'triple>=4/128 OR corner>=6/128 and no doubles; else CUT. Report threshold miss direction.','selection_at_most3':'descending triple count,then corner count,then frozen IDS order; promoted surplus recorded unconfirmed, not NONE.'},
    'confirm':{'n':256,'scalar_ranks':[7,250],'structure_hits_required':26,'CORNER LEAD':'corner>=13 AND triple>=5 AND all cardv2+S2 JOINT pass; S2=66 inside ranks7/250; zero doubles.','NONE':'corner<=5','WEAK':'otherwise','drop48':'descriptive only','overall':'CORNER LEAD if any confirm lead; NONE if none promoted or every confirmed NONE; WEAK otherwise. Incomplete required stages UNKNOWN rather than invented failure.'},
    'count_intervals':'Every reported probability count two-sided ClopperPearson95 inclusive; counts are per-packet descriptive. Fisher two-sided versus savedstep94/98 m16/m20 corner counts; no new baseline draws.',
    'LOBO':'Nine leave-one-book-out b tails and central95 computed with ceil(.025n)/ceil(.975n). Flip=containment of stored b differs from full256 b containment; counts and language splits descriptive, no rescue or new tuning.',
    'opposite_direction':'Report median b and S2 changes versus each saved step94 armA m12/m16. Opposite iff product of nonzero deltas<0; give desired b-up/S2-down flag separately. Compact table yes if opposite relative to both; no otherwise.',
    'threads':'OnePython controller plus one awaited single-thread Node at most; BLAS/OMP/UV1,V8single-threaded pool1. No detached workers.',
    'clock':'max UTC elapsed and monotonic+setup from12:01:26UTC; stage checks and after checkpoints; cap10800 includingdelivery,600reserve. No sleep/event audit.',
    'owned':['results/marathon10_20261029/','notes/MARATHON10_20261029.md','notes/pending/step101_IDEAS_ROWS.md'],
    'safety':'No Eye raw/hash/fit,private fixture,scratch search,historical plaintext answer,game,saves,login,download,installation,contact,externalpost,otherprocess intervention,settings,powerlogs. Lane1 read-only. No sharedledger/map/README/AGENTS/otherpending edits. 98%+proven equivalence gate unchanged,zero recovery credit.',
    'pins':[pin(x) for x in sorted(set(code))]}
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage1 sealed checkpoint')

def score(stage,ps,full=False):
    out=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for i,p in enumerate(ps):
            s=C.score(p)[0] if full else C.scalars(p['S'],p['H'])[0]
            s.update({k:p[k] for k in ['id','trial','key_hash','source_hash','book','language']});s.update(S2=p['values']['S2'],drop48=p['values']['drop_E1W1'],C6=p['values']['C6']);out.append(s);f.write(json.dumps(s)+'\n')
            if (i+1)%128==0:clock(stage+' scoring checkpoint '+str(i+1))
    return out

def cell(ss):
    n=len(ss);z={'n':n,'scalars':{k:dist([r[k] for r in ss],v) for k,v in C.SCALARS.items()},'S2':dist([r['S2'] for r in ss],66),'drop48':dist([r['drop48'] for r in ss],48),'C6':dist([r['C6'] for r in ss],EYE_C6),'doubles':sum(r['doubles'] for r in ss)}
    z['b_tail']=count(sum(r['b']>=EYE_B for r in ss),n);z['corner']=count(sum(r['b']>=CORNER_B and r['S2']<=66 for r in ss),n);z['triple']=count(sum(r['b']>=CORNER_B and r['S2']<=66 and r['C6']>=EYE_C6 for r in ss),n)
    rr=spearmanr([r['b'] for r in ss],[r['S2'] for r in ss]);z['Spearman_b_S2']={'rho':float(rr.statistic),'p':float(rr.pvalue)}
    z['language']={lang:{'n':len(a),'b':dist([r['b'] for r in a],EYE_B),'S2':dist([r['S2'] for r in a],66),'C6':dist([r['C6'] for r in a],EYE_C6),'corner':count(sum(r['b']>=CORNER_B and r['S2']<=66 for r in a),len(a)),'triple':count(sum(r['b']>=CORNER_B and r['S2']<=66 and r['C6']>=EYE_C6 for r in a),len(a))} for lang in ['en','fi'] if (a:=[r for r in ss if r['language']==lang])}
    z['miss_direction']={'b':'high threshold rare' if z['b_tail']['k']<math.ceil(.05*n) else 'high tail present','S2':'too high' if z['S2']['central95'][0]>66 else 'too low' if z['S2']['central95'][1]<66 else 'contains66','C6':'too low' if z['C6']['central95'][1]<EYE_C6 else 'contains32.5091324'}
    return z

def validate():
    verify_pins();clock('Stage2 validation before');ps=generate('validation',101010000,IDS,8,False);kills={id:[p['KILL'] for p in ps if p['id']==id and 'KILL'in p] for id in IDS};survive=[id for id in IDS if not kills[id]]
    save('VALIDATION.json',{'n':len(ps),'pass_packets':sum('KILL'not in p for p in ps),'kills':{k:v for k,v in kills.items() if v},'surviving':survive,'checks':'Every survivor8 exact roundtrip1027,range0..82,no doubles,all36opening lengths,exact9body lengths,1152/1120 opportunities. No outcome-selected source replacement.'});clock('Stage2 validation checkpoint')

def pilot():
    verify_pins();clock('Stage2 pilot before');ps=generate('pilot',101011000,['m8','m20','full'],64);ss=score('pilot',ps)
    group={id:[r for r in ss if r['id']==id] for id in ['m8','m20','full']}
    a=mannwhitneyu([r['S2'] for r in group['m8']],[r['S2'] for r in group['m20']],alternative='greater',method='asymptotic');b=mannwhitneyu([r['b'] for r in group['full']],[r['b'] for r in group['m8']],alternative='less',method='asymptotic')
    save('PILOT.json',{'pass':bool(a.pvalue<.01 and b.pvalue<.01),'S2_m8_gt_m20':{'U':float(a.statistic),'p':float(a.pvalue)},'b_full_lt_m8':{'U':float(b.statistic),'p':float(b.pvalue)},'cells':{id:cell(x) for id,x in group.items()},'power':read('PROTOCOL.json')['power']});clock('Stage2 pilot checkpoint')

def saved():
    out={}
    for folder,step in [('finite_m_card_s2_20261029',92),('finite_m_refine_20261029',94)]:
        pp=rows(ROOT/'results'/folder/'generated/main_packets.jsonl');ss=rows(ROOT/'results'/folder/'generated/main_scores.jsonl');by={(r['law'],r['trial']):r for r in ss}
        for law in ['m12','m16','m20']:
            a=[{'b':by[r['law'],r['trial']]['b'],'S2':r['values']['S2'],'trial':r['trial'],'key_hash':r['key_hash']} for r in pp if r['law']==law]
            if a:out[f'step{step}_{law}']={'b_median':statistics.median(r['b'] for r in a),'S2_median':statistics.median(r['S2'] for r in a),'corner':count(sum(r['b']>=CORNER_B and r['S2']<=66 for r in a),len(a))}
    for law,z in json.loads((ROOT/'results/finite_m_redteam_20261029/CELLS.json').read_text()).items():
        if law in ['m16','m20']:out['step98_'+law]={'corner':z['corner']}
    return out

def screen():
    verify_pins();assert read('PILOT.json')['pass'];clock('Stage3 screen before');ps=generate('screen',101100000,read('VALIDATION.json')['surviving'],128);ss=score('screen',ps);refs=saved();save('SAVED_REFERENCE.json',refs);cells={}
    for id in read('VALIDATION.json')['surviving']:
        z=cell([r for r in ss if r['id']==id]);z['PROMOTE']=bool((z['triple']['k']>=4 or z['corner']['k']>=6) and z['doubles']==0);z['reading']='PROMOTE' if z['PROMOTE'] else 'CUT'
        opposite={}
        for law in ['m12','m16']:
            ref=refs['step94_'+law];db=z['scalars']['b']['median']-ref['b_median'];ds=z['S2']['median']-ref['S2_median'];opposite[law]={'delta_b':db,'delta_S2':ds,'opposite':db*ds<0,'desired_b_up_S2_down':db>0 and ds<0}
        z['opposite_direction']=opposite;z['opposite_both']=all(x['opposite'] for x in opposite.values());cells[id]=z
    promoted=[id for id,z in cells.items() if z['PROMOTE']];selected=sorted(promoted,key=lambda id:(-cells[id]['triple']['k'],-cells[id]['corner']['k'],IDS.index(id)))[:3]
    save('SCREEN.json',{'cells':cells,'promoted':promoted,'selected_confirm':selected,'surplus_unconfirmed':[id for id in promoted if id not in selected],'structure':'Not computed for unpromoted encoders; full structure on fresh confirm only.'});clock('Stage3 screen checkpoint')

def confirm():
    verify_pins();clock('Stage4 confirm before');ids=read('SCREEN.json')['selected_confirm'];cells={};lobos={}
    if ids:
        ps=generate('confirm',101200000,ids,256);ss=score('confirm',ps,True)
        for id in ids:
            rr=[r for r in ss if r['id']==id];z=cell(rr);card=C.summarize(rr);card['count_intervals']={k:count(v['hits'][0],256) for k,v in card['structure'].items()};card['joint_interval']=count(card['joint'][0],256);z['card']=card;z['JOINT']=bool(card['pass'] and z['S2']['inside']);z['reading']='CORNER LEAD' if z['corner']['k']>=13 and z['triple']['k']>=5 and z['JOINT'] else 'NONE' if z['corner']['k']<=5 else 'WEAK'
            refs=read('SAVED_REFERENCE.json');z['Fisher_descriptive']={k:{'reference':v['corner'],'two_sided_p':float(fisher_exact([[z['corner']['k'],256-z['corner']['k']],[v['corner']['k'],v['corner']['n']-v['corner']['k']]]).pvalue)} for k,v in refs.items() if ('m16'in k or'm20'in k)}
            lo={};base=z['scalars']['b']['inside']
            for book in sorted({r['book'] for r in rr}):
                a=[r for r in rr if r['book']!=book];d=dist([r['b'] for r in a],EYE_B);lo[str(book)]={'excluded':book,'n':len(a),'b':d,'flip':d['inside']!=base,'corner':count(sum(r['b']>=CORNER_B and r['S2']<=66 for r in a),len(a))}
            lobos[id]={'full_b_inside':base,'splits':lo,'flips':sum(x['flip'] for x in lo.values())};cells[id]=z
    reading='CORNER LEAD' if any(z['reading']=='CORNER LEAD' for z in cells.values()) else 'NONE' if not read('SCREEN.json')['promoted'] or (cells and all(z['reading']=='NONE' for z in cells.values())) else 'WEAK'
    save('CONFIRM.json',{'cells':cells,'overall_reading':reading,'n_per_confirm':256,'rule':read('PROTOCOL.json')['confirm']});save('LOBO.json',lobos);clock('Stage4 confirm checkpoint')

def audit():
    verify_pins();clock('Stage5 independent validation before');rng=random.Random(101290001);physical=[];characters=0
    cps=rows(GEN/'confirm_packets.jsonl') if (GEN/'confirm_packets.jsonl').exists() else []
    for id in read('SCREEN.json')['selected_confirm']:
        chosen=rng.sample([p for p in cps if p['id']==id],16)
        for p in chosen:
            for i in range(9):characters+=V.independent_decode(p,i)
            physical.append({'id':id,'trial':p['trial'],'physical_decoder_exact':True})
    pools=cps if len(cps)>=32 else rows(GEN/'screen_packets.jsonl');samples=rng.sample(pools,32);checks=[];error=0
    for p in samples:
        fresh=F.scalar_scores(p['S']);ret=F.returns(p['S']);cc=V.c6(p['S']);e=max(abs(fresh['b']-p['values']['b']),abs(cc-p['values']['C6']),abs(ret['S2']-p['values']['S2']));error=max(e,error)
        assert ret['S2']==p['values']['S2'] and ret['drop']==p['values']['drop_E1W1'] and ret['opportunities']==1152 and ret['drop_opportunities']==1120
        checks.append({'id':p['id'],'trial':p['trial'],'b_error':fresh['b']-p['values']['b'],'C6_error':cc-p['values']['C6'],'S2_exact':True})
    assert error<1e-9
    cohort={}
    for stage in ['validation','pilot','screen','confirm']:
        f=GEN/(stage+'_packets.jsonl')
        if not f.exists():continue
        ps=[p for p in rows(f) if 'KILL'not in p];group={}
        for id in sorted({p['id'] for p in ps}):
            a=[p for p in ps if p['id']==id];group[id]={'n':len(a),'languages':dict(collections.Counter(p['language'] for p in a)),'books':dict(collections.Counter(p['book'] for p in a)),'unique_key_hashes':len({p['key_hash'] for p in a}),'guard_repairs':sum(sum(p.get('repairs',[])) for p in a)}
            assert len({p['book'] for p in a})==9 or stage=='validation';assert len({p['key_hash'] for p in a})==len(a)
        for trial in {p['trial'] for p in ps}:assert len({p['source_hash'] for p in ps if p['trial']==trial})==1
        cohort[stage]=group
    verify_pins();save('CHECKS.json',{'pass':True,'physical_packets':len(physical),'physical_characters':characters,'physical':physical,'independent_rescore_packets':32,'max_abs_error':error,'rescores':checks,'cohorts':cohort,'all_frozen_pins_unchanged':True,'Eye_reads_or_hashes':0,'recovery_gate_credit':0});clock('Stage5 independent validation checkpoint')

def manifest():
    verify_pins();save('GENERATED_MANIFEST.json',{'files':[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]});clock('Manifest checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
