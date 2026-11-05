"""Paired sealed P1 pass-through-mark pilot; two numerical workers at most."""
from ss1062_prun import *
import ss1062_marksource as source
from ss1062_facts import detect,arr
import ctypes as C
from concurrent.futures import ThreadPoolExecutor,as_completed

ARMS=['baseline24','marks24','marks0']
SHAPE=[24,24,0,0,0,0,0,0,0]
def cribs(plain,sites,arm):
    out=[[-1]*len(row) for row in plain]
    if arm!='marks0':
        for b,n in enumerate(SHAPE):out[b][:n]=plain[b][:n]
    if arm!='baseline24':
        for b,ps in enumerate(sites):
            for p in ps:out[b][p]=26
    return out

def insert_marks(cipher,sites,seed):
    rng=random.Random(seed);classes=[83]*7+[84]*7;rng.shuffle(classes);at=0;out=[];where=[]
    for row,ps in zip(cipher,sites):
        ans=[];positions=[]
        for p,y in enumerate(row):
            if p in ps:positions.append(len(ans));ans.append(classes[at]);at+=1
            ans.append(y)
        out.append(ans);where.append(positions)
    assert at==14 and list(map(len,out))==L
    assert [[y for y in row if y<83] for row in out]==cipher
    return out,where

def null(parent,seed,sites):
    lengths=list(map(len,parent));offsets=[sum(lengths[:i]) for i in range(9)];size=sum(lengths)
    hits=detect(parent);mask=[0]*size;fixed=[0]*size
    for b,n in enumerate([24,24,24,5,9,5,20,20,20]):fixed[offsets[b]:offsets[b]+n+1]=[1]*(n+1)
    for b in [0,1]:fixed[offsets[b]:offsets[b]+49]=[1]*49
    for b,ps in enumerate(sites):
        for p in ps:fixed[offsets[b]+p]=1
    spans=[(h['i'],h['s'],h['j'],h['u'],h['n']) for h in hits]
    for i,s,j,t,n in source.COPIES:
        if source.pattern(parent[i][s:s+n])==source.pattern(parent[j][t:t+n]):spans.append((i,s,j,t,n))
    for i,s,j,t,n in spans:
        for b,p in [(i,s),(j,t)]:
            mask[offsets[b]+p:offsets[b]+p+n]=[1]*n
            for q in [p-1,p+n]:
                if 0<=q<lengths[b]:fixed[offsets[b]+q]=1
    lib=C.CDLL(str(G/'pnull.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    out=arr([0]*size);perm=arr([0]*83);info=arr([0]*11);flat=sum(parent,[])
    rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(offsets),arr(lengths),seed,out,perm,info);assert rc==0,('NULL_BUILD_CAP',rc)
    child=[list(out[o:o+n]) for o,n in zip(offsets,lengths)];cf=sum(child,[]);pf=list(perm)
    free=[p for p in range(size) if not mask[p] and not fixed[p]]
    checks=dict(lengths=list(map(len,child))==lengths,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),
      no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),fixed=all(not f or x==y for f,x,y in zip(fixed,flat,cf)),
      forks=all(source.lcp(parent[i],parent[j])==source.lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2)),
      common_permutation=sorted(pf)==list(range(83)) and all(not m or q==pf[p] for m,p,q in zip(mask,flat,cf)),
      isomorphs=all(source.pattern(child[i][s:s+n])==source.pattern(child[j][t:t+n]) for i,s,j,t,n in spans),
      changed=sum(a!=b for a,b in zip(flat,cf))>=30,changed_free=sum(flat[p]!=cf[p] for p in free)>=max(1,len(free)//10))
    assert all(checks.values()),checks
    return child,dict(seed=seed,checks=checks,changed=sum(a!=b for a,b in zip(flat,cf)),detected=len(hits),protected=len(spans),mark_after_sites_fixed=True,law='Unchanged759 histogram/common-isomorph permutation kernel with dynamic lengths; exact mark-after cipher sites fixed,opening forks,first49 E1/W1,no doubles. Feasibility-conditioned,no exchangeability claim.')

def freeze():
    clock('stage2_pilot_freeze');assert read(R/'P1_CONTROLS1062.json')['status']=='PASS';assert read(R/'FACTS1062.json')['remove_verdict']!='DOUBLE_CONFLICT'
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),'-o',str(G/'pnull.dylib')],check=True)
    write(R/'P1_PILOT_FREEZE1062.json',dict(before_plants=True,books=[35414,49621],gate_books=[47634,75017],owner_released_pool=True,arms=ARMS,shape=SHAPE,
       code=[pin(ROOT/'scripts'/n) for n in ['ss1062_pcommon.py','ss1062_pengine.cpp','ss1062_prun.py','ss1062_pactions.py','ss1062_pphysical.py','ss1062_marksource.py','ss1062_pcampaign.py','ss1062_facts.py']],
       binary=pin(G/'pengine'),model=pin(G/'models/A27_order5.bin'),table=pin(G/'A27_N83.actions'),null_binary=pin(G/'pnull.dylib'),controls=pin(R/'P1_CONTROLS1062.json'),sources=pin(R/'SOURCE_PREFLIGHT1062.json'),
       seed_law='1062300000+i source;1062310000+i key;1062320000+i null;1062330000+i markclass;1062500000+i search shared across arms',
       positive_count=4,null_count=4,per_call_seconds=300,portfolio='P1 exactly ANNEAL60then unseeded LDS240; all729 A4 pairs,numeric order,free83-label naming,first legal witness,limit1. Sparse crib holes have no constraint.',workers=2,
       source_law='1027-cell Eye lengths.14pass-through marks(7of each)inserted at exact public punctuation/clause boundaries outside18planted34-character copy spans and beyond openings. Underlying ordinary stream1013cells,per-body lengthsL-[1,1,0,1,2,5,1,2,1]. Public normalized windows,seams disclosed. Boundaries selected before key,never source/key redraw.36forks/18source copies,no49mask conditioning.',
       paired_baseline='All arms decode identical stripped ordinary stream. baseline24 has only24letters in E1/W1. marks24 additionally knows14literalSPACE positions after removed marks. marks0 has only those14SPACE cribs. Baseline means no mark information; it does not treat mark glyphs as letters.',
       glyph_scope='Synthetic out-of-alphabet marks83/84 are disjoint from83ordinary deck labels:85possible glyphs. Eye marks28/35 would leave81observed ordinary glyphs in an83-card model. The equation-level solver allows unused labels; this is a declared support-distribution mismatch,not an81-card model or empirical support match.',
       success='Owner>=98% correct with selected legal key exactly reencrypting every ordinary cell and reinserting fixed mark glyphs to reproduce full marked packet; planted key also reencrypts. Every residual explicitly certified by both legal reencryption witnesses. No readable null output; stricter0legal null emissions required. Unique plaintext models need exact.',
       gain='MARKS_GAIN if either marks arm>=3of4,or beats baseline by>=2with all four nulls silent;else MARKS_NO_GAIN. Only>=3of4arm can advance to fresh owner gate.',
       seal='Same-executor procedural split: all24outputs sealed before evaluator answers reopen; solvers receive ciphertext and frozen crib array only,never key/source/fulltext. No OS-level or human blinding claimed.'))
    checkpoint('freeze paired P1 mark pilot after sparse-crib controls')

def run(phase='pilot',only_arm=None):
    clock('stage2_pilot_start' if phase=='pilot' else 'stage3_gate_start');freeze=read(R/('P1_PILOT_FREEZE1062.json' if phase=='pilot' else 'P1_GATE_FREEZE1062.json'))
    for p in freeze['code']:assert sha(ROOT/p['path'])==p['sha256']
    assert sha(G/'pengine')==freeze['binary']['sha256'] and sha(G/'models/A27_order5.bin')==freeze['model']['sha256']
    prefix='P1_PILOT' if phase=='pilot' else 'P1_GATE';assert not (R/f'{prefix}_INPUT_SEAL1062.json').exists()
    base=1062300000 if phase=='pilot' else 1062600000;entries=[];jobs=[];arms=freeze['arms']
    for i in range(4):
        book=freeze['books'][i%len(freeze['books'])];plain,src=source.plant(book,base+i);sites=src['mark_sites'];assert all(plain[b][p]==26 for b,ps in enumerate(sites) for p in ps)
        rng=random.Random(base+10000+i);q=list(range(83));rng.shuffle(q);word=[rng.randrange(27),rng.randrange(27),0,0]
        ct=physical_encrypt('M61_A4',word,q,plain,27);assert generic_encrypt(word,q,plain,83,27)==ct
        marked,where=insert_marks(ct,sites,base+30000+i);child,cert=null(ct,base+20000+i,sites);nullmarked,_=insert_marks(child,sites,base+30000+i)
        ans=G/f'answers/{phase}_p1_{i}.json';write(ans,dict(plaintext=plain,key=dict(w=word,q=q),source=src,marked_ciphertext=marked,mark_raw_positions=where))
        ni=G/f'inputs/{phase}_p1_nullmarked_{i}.json';write(ni,dict(ciphertext=nullmarked));cp=R/f'{prefix}_NULL_{i}_1062.json';write(cp,cert)
        entries.append(dict(case=i,answer=pin(ans),certificate=pin(cp),null_marked=pin(ni),ordinary_lengths=list(map(len,plain)),marks=14,classes=[7,7]))
        for arm in arms:
            cr=cribs(plain,sites,arm)
            for kind,cipher in [('null',child),('plant',ct)]:
                p=default(cipher,cr);p['seed']=1062500000+i+(0 if phase=='pilot' else 100000)
                name=f'{phase}_p1_{i}_{arm}_{kind}';ip=G/f'inputs/{name}.json';write(ip,p);jobs.append(dict(label=name,case=i,arm=arm,kind=kind,input=pin(ip)))
    write(R/f'{prefix}_INPUT_SEAL1062.json',dict(entries=entries,jobs=jobs,before_any_solver_call=True,answers_excluded=True))
    outputs=[]
    def work(job):
        clock('stage2_before_p1_call' if phase=='pilot' else 'stage3_before_p1_call',case=job['case'],arm=job['arm'],kind=job['kind'])
        result,pinout=portfolio(read(ROOT/job['input']['path']),job['label'])
        print('P1_OUTPUT',job['label'],len(result['witnesses']),result['total_seconds'],flush=True)
        return dict(**job,output=pinout,witnesses=len(result['witnesses']),seconds=result['total_seconds'])
    for kind in ['null','plant']:
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures=[executor.submit(work,j) for j in jobs if j['kind']==kind]
            for future in as_completed(futures):
                outputs.append(future.result());write(G/f'{prefix}_progress.json',outputs)
    write(R/f'{prefix}_OUTPUT_SEAL1062.json',dict(outputs=outputs,all_outputs_before_answer_reveal=True))
    grades=[]
    for row in outputs:
        out=read(ROOT/row['output']['path']);p=read(ROOT/row['input']['path']);hs=out['witnesses'];g=dict(case=row['case'],arm=row['arm'],kind=row['kind'],witnesses=len(hs),seconds=row['seconds'])
        if hs:
            text=verify(hs[0],p);g['legal_reencryption']=True
        if row['kind']=='plant':
            answer=read(ROOT/entries[row['case']]['answer']['path']);truth=answer['plaintext'];assert physical_encrypt('M61_A4',answer['key']['w'],answer['key']['q'],truth,27)==p['ct']
            total=sum(map(len,truth));correct=sum(x==y for a,b in zip(truth,text) for x,y in zip(a,b)) if hs else 0
            if hs:
                restored,_=insert_marks(p['ct'],answer['source']['mark_sites'],base+30000+row['case']);assert restored==answer['marked_ciphertext']
            g.update(total=total,correct=correct,exact=correct==total,accuracy=correct/total,pass_owner=bool(hs) and correct/total>=.98,
              residual_certification='Both planted and selected legal83-card A4keys reencrypt the entire ordinary packet exactly; fixed marks reinsert to match every1027cell. Every residual is in that explicit ciphertext-equivalence class.' if hs else 'NO_WITNESS')
        grades.append(g)
    summary=[]
    for arm in arms:
        pos=[x for x in grades if x['arm']==arm and x['kind']=='plant'];neg=[x for x in grades if x['arm']==arm and x['kind']=='null']
        summary.append(dict(arm=arm,owner_passes=sum(x['pass_owner'] for x in pos),exact=sum(x['exact'] for x in pos),null_emissions=sum(x['witnesses'] for x in neg),cases=4))
    baseline=next((x['owner_passes'] for x in summary if x['arm']=='baseline24'),0)
    passing=[x['arm'] for x in summary if x['arm']!='baseline24' and x['owner_passes']>=3 and x['null_emissions']==0]
    gain=any(x['arm']!='baseline24' and x['null_emissions']==0 and (x['owner_passes']>=3 or x['owner_passes']>=baseline+2) for x in summary)
    write(R/f'{prefix}1062.json',dict(arms=summary,grades=grades,verdict=('MARKS_GAIN' if gain else 'MARKS_NO_GAIN') if phase=='pilot' else ('GATE_PASS' if passing else 'GATE_FAIL'),passing_rungs=passing,all_outputs_sealed=pin(R/f'{prefix}_OUTPUT_SEAL1062.json'),null_readability='0legal emissions implies no readable null text; any emission blocks advancement without tuning.'))
    clock('stage2_pilot_complete' if phase=='pilot' else 'stage3_gate_complete',arms=summary,passing=passing)
    checkpoint('complete sealed paired P1 pilot' if phase=='pilot' else 'complete fresh P1 owner gate')

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    else:run(sys.argv[1])
