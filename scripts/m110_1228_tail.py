"""Sequential miniature marathons until the fixed closeout boundary."""
from m110_1228_tail_models import *
import numpy as np
from m110_1228_readability import features
from m110_1228_repair_sources import source_packet,book
import ctypes as C
import m110_1228_tail_models as TM
import m110_1228_fast as NF
REFERENCE_KEYROOT=keyroot
@lru_cache(maxsize=1600)
def native_maps(index,name,k):
    return (C.c_int*(1027*83))(*(a for b,n in enumerate(L) for t in range(n) for a in tail_cellmap(name,k,b,t)[0]))
NF.allmaps=native_maps
def keyroot(d,key,ct,source_ties=True):
    assert source_ties;return NF.native_keyroot(d,key,ct)
TM.keyroot=keyroot
defs(ROOT/'scripts/m110_1228_root.py',{'root'},globals())
NAMS=NAMES;F=FORKS;E=EDGES
CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
AD=read(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json');TARGET=np.asarray(AD['targets']);ORDER=AD['features']
COPIES=[(a,ALIGN[a],b,ALIGN[b],34) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics'},globals())
defs(ROOT/'scripts/m110_1228_stage2.py',{'unary_witness','physical_witness'},globals())
def signature(d):
    h=hashlib.sha256()
    for b,n in enumerate(L):
        for t in range(n):
            h.update(bytes([int(t in boundaries(d,b))]+[context(d,b,t,s) for s in range(9)]))
            for k in range(16):h.update(bytes(atlas(d['atlas_index'],k,phase(d,b,t))[:81]))
    return h.hexdigest()
def counting(d,base):
    N=16*math.factorial(83);rows=[]
    for j in range(64):
        rng=random.Random(base+800+j);k,sig=draw(f'1228tailcount:{d["name"]}:{j}',d);s=0;death=None
        for t in range(49):
            s=before(d,0,t,s);poss={sig[emit(d,k,0,t,s,a)]:a for a in range(27)};assert len(poss)==27
            g=rng.randrange(83)
            if g not in poss:death=t+1;break
            s=advance(d,0,t,s,poss[g])
        rows.append(death)
    return dict(N=N,alias_class_upper_bound=N,mechanical_bits=4,naming_bits=math.log2(math.factorial(83)),
        reach=27,log10_E49=math.log10(N)+49*math.log10(27/83),log10_E1027_upper=math.log10(N)+1027*math.log10(27/83),
        horizons=rows,conditional_horizons=rows,passes=True,proof='The unchanged27rank injective stencil followed by a full permutation has constant27causal reach. Source ties lower it; N bounds aliases. No independent-key survival assumption.')
def freeze_all():
    setup();clock('stage5_freeze');pushed('EYE_CONTRAST1228')
    roots=read(R/'EYE_CONTRAST1228.json');unretained=[x['name'] for x in roots['rows'] if x['admitted'] and x['route']!='c' and x['name'] not in roots['retained']]
    dump('TAIL_FREEZE1228',dict(utc=utc(),unretained=unretained,legality_cap=1800,legality_parents=2,
        model=pin(ROOT/'scripts/m110_1228_tail_models.py'),runner=pin(Path(__file__)),solver=pin(ROOT/'scripts/m110_1228_solver.py'),native=pin(ROOT/'scripts/m110_1228_root_native.cpp'),native_adapter=pin(ROOT/'scripts/m110_1228_fast.py'),
        proposal_order='Cycle FIELD,BEATTY,ROW_STITCH,END_DISTANCE,LENGTH_REMAINDER,ROW_TURN;parameter=1+floor(index/6). No tuning from Eye scores.',
        source_seeds='1228500000+1000*index+[0..199EN,200..399FI,400..599root,600..602pilot,700..707gate,800..863count]. Keys have disjoint string-seed namespaces.',
        each_round='Push proposal before plants/Eye. Count64,admit200EN+200FI,unaryF,60s joint physical witness,200positive roots,then disclosed Eye+8parent roots. Failed admission cannot reach recovery. At most3retained overall per new cohort; one design per mini-round.',
        candidate_policy='Build exact controls before a pushed900sEN/FI/nullpilot; POWERED requires>=98%certifiedboth and nullUNSAT. Fresh4+4gate atmax(60,8*slowerpilot),all outputssealed beforeanswers;>=3/4success. One1800sEyeR after a pushedfinalfreeze only. Unfit calls become an unsubmittedREQUEST_DRAFT_1228, never a queued long job.',
        stop=TAIL_END.isoformat(),last_round='If too little time for a complete200+200round, use only fresh finite synthetic encoder/root consistency oracles until the closeout boundary; no extra Eye touch.',
        quota='All second-round parameters are extensions; none is added to the original new-idea count.',
        initial_disposition='All original unretained admitted designs require an exact1800slegality call with2parents. If the list is empty this obligation is empty.'))
    checkpoint('stage5 freeze global field length row and ending repairs')
def round_one(i,packets,signatures):
    d=proposal(i);base=1228500000+1000*i;sig=signature(d);name=f'TAIL_PROPOSAL1228_{i:03d}'
    dump(name,dict(utc=utc(),design=d,signature=sig,source_base=base,sources=pin(R/'SOURCES_REPAIR1228.json'),models=pin(ROOT/'scripts/m110_1228_tail_models.py'),runner=pin(Path(__file__)),
                   prior_death_basis=pin(R/'DEATH_CERTIFICATES1228.json'),Eye_bytes_this_design=0,plants_this_design=0))
    checkpoint('tail freeze '+d['name']);pushed(name)
    if sig in signatures:
        rec=dict(name=d['name'],duplicate_of=signatures[sig],new_coverage=0);dump(f'TAIL_RESULT1228_{i:03d}',rec);return rec
    signatures[sig]=d['name'];count=counting(d,base);langs={}
    for li,lang in enumerate(('EN','FI')):
        vals=[];mm=[]
        for j in range(200):
            if j%50==0:clock('tail_admission:'+d['name']);disk('tail_admission')
            seed=base+li*200+j;pt,_=source_packet(lang,seed,book=book(lang,'panel',j));k,ss=draw(f'1228tailkey:{i}:admission:{li}:{j}',d);ct=encode(d,k,ss,pt);assert ct==replay(d,k,ss,pt)
            vals.append(feats(ct));mm.append(mask(ct))
        a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1)
        p=G/f'outputs/tail_{i:03d}_admission_{lang}.json';write(p,dict(features=vals,masks=mm))
        langs[lang]=dict(n=200,joint_pass=int(np.sum(inside&mm)) if ok else 0,mask_pass=sum(mm),target_misses=[ORDER[z] for z in range(13) if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p))
    unary=unary_witness(d);physical=physical_witness(d,60)
    admitted=count['passes'] and unary['status']=='WITNESS' and physical['status']=='WITNESS' and all(x['joint_pass']>=10 for x in langs.values())
    ctr=[]
    for j in range(200):
        if j%20==0:clock('tail_root_positive:'+d['name']);disk('tail_root_positive')
        lang=('EN','FI')[j%2];pt,_=legal_source(d,lang,base+400+j,iid=True);k,ss=draw(f'1228tailkey:{i}:root:{j}',d);ct=encode(d,k,ss,pt)
        rr,dom=keyroot(d,k,ct);inverse={g:z for z,g in enumerate(ss)}
        if j<2:
            ref,rd=REFERENCE_KEYROOT(d,k,ct);assert ref['status']==rr['status'] and rd==dom
        assert rr['status']=='SURVIVES' and all((dom[g]>>inverse[g])&1 for g in dom)
        unknown=root(d,ct);assert unknown['status']=='SURVIVES';ctr.append(dict(case=j,unknown=unknown['status'],true_inverse_preserved=True))
    p=G/f'outputs/tail_{i:03d}_root_controls.json';write(p,ctr);rs=[]
    # Actual packet bytes are opened only in this design's disclosed Stage2,
    # after its proposal freeze and synthetic panels have completed.
    packets=__import__('m110_1228_root').load_packets()
    for packet,ct in packets:
        clock('tail_root:'+d['name']+':'+packet);disk('tail_root');rr=root(d,ct,all_keys=True);p1=G/f'outputs/tail_{i:03d}_root_{packet}.json';write(p1,rr)
        rs.append(dict(packet=packet,status=rr['status'],seconds=rr['seconds'],first_death=next((x for x in rr['rows'] if x.get('constraint')),None),artifact=pin(p1)))
    ey=rs[0]['status'];pc=collections.Counter(x['status'] for x in rs[1:]);contrast=(ey=='SURVIVES' and pc['REJECTS']>=6) or (ey=='REJECTS' and pc['SURVIVES']>=6)
    rec=dict(name=d['name'],index=i,counting=count,languages=langs,unary=unary,physical=physical,admitted=admitted,controls=200,control_artifact=pin(p),packets=rs,EYE_CONTRAST1228=contrast,Eye=ey,parents=dict(pc),
        pilots=0,gates=0,Eye_R_calls=0,stage4='No admission/retention; conditional recovery stage empty' if not admitted or ey=='REJECTS' else 'QUALIFIED_REQUIRES_CONTROLS')
    dump(f'TAIL_RESULT1228_{i:03d}',rec);print('TAIL',i,d['name'],'admitted',admitted,'Eye',ey,'parents',dict(pc),flush=True)
    checkpoint('tail admission and roots '+d['name'])
    return rec
def final_oracles(until):
    """Spend short remaining time on new synthetic cases, never target calls."""
    rows=[];j=0
    while dt.datetime.now(dt.timezone.utc)<until:
        d=proposal(1000+j);k,sig=draw(f'1228closeoutoracle:{j}',d);rng=random.Random(f'1228closeoutsource:{j}')
        pt=[[rng.randrange(27) for _ in range(n)] for n in L]
        for cl in s3()['classes']:
            b,t=cl[0];a=pt[b][t]
            for b,t in cl:pt[b][t]=a
        ct=encode(d,k,sig,pt);assert ct==replay(d,k,sig,pt);rr,dom=keyroot(d,k,ct);inv={g:z for z,g in enumerate(sig)};assert rr['status']=='SURVIVES' and all((dom[g]>>inv[g])&1 for g in dom)
        rows.append(dict(case=j,design=d['name'],true_key_root=rr['status'],replayed=1027));j+=1
        if j%20==0:clock('tail_final_oracles');disk('tail_final_oracles');write(G/'outputs/tail_final_oracles.json',rows)
    p=G/'outputs/tail_final_oracles.json';write(p,rows);dump('TAIL_FINAL_ORACLES1228',dict(n=j,characters=1027*j,artifact=pin(p),Eye_calls=0,source='Fresh iidS3legal synthetic puzzles; engineering controls, no admission/novelty/recovery credit.'))
def main():
    setup();clock('stage5_start');pushed('TAIL_FREEZE1228');pushed('TAIL_SOURCE_AMENDMENT1228');packets=None;rows=[];signatures={}
    assert not read(R/'TAIL_FREEZE1228.json')['unretained'],'RUN_REQUIRED_UNRETAINED_EXACT_LEGALITY_FIRST'
    for i in range(100):
        existing=R/f'TAIL_RESULT1228_{i:03d}.json'
        if existing.exists():
            rec=read(existing);rows.append(rec);d=proposal(i)
            if rec.get('Eye') in ('SURVIVES','REJECTS'):signatures[signature(d)]=d['name']
            continue
        left=(TAIL_END-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if left<220:break
        tail_cellmap.cache_clear();native_maps.cache_clear();rec=round_one(i,packets,signatures);rows.append(rec)
        dump('TAIL_PROGRESS1228',dict(utc=utc(),rows=[dict(name=x['name'],admitted=x.get('admitted'),Eye=x.get('Eye'),duplicate_of=x.get('duplicate_of'),stage4=x.get('stage4')) for x in rows]))
        if rec.get('admitted') and rec.get('Eye')!='REJECTS':
            # Recovery is a separate prospective stage; never silently start it
            # in the adaptive round. Concrete controls/pilots are handled next.
            dump('TAIL_QUALIFIER1228',dict(index=i,design=MODELS[rec['name']],result=pin(R/f'TAIL_RESULT1228_{i:03d}.json')))
            checkpoint('tail qualifier needs prospective exact controls and pilot')
            return
    final_oracles(TAIL_END)
    dump('TAIL1228',dict(utc=utc(),rounds=len(rows),distinct=sum('duplicate_of' not in x and x.get('Eye') in ('SURVIVES','REJECTS') for x in rows),admitted=sum(x.get('admitted',False) for x in rows),Eye_survivors=sum(x.get('Eye')=='SURVIVES' for x in rows),EYE_CONTRAST1228=any(x.get('EYE_CONTRAST1228',False) for x in rows),
        results=[pin(R/f'TAIL_RESULT1228_{i:03d}.json') for i in range(len(rows))],unretained_legality_calls=0,reason='Original admitted-unretained list empty.',tail_end=TAIL_END.isoformat()))
    checkpoint('stage5 complete second-round framing repairs through closeout boundary')
if __name__=='__main__':globals()[sys.argv[1]]()
