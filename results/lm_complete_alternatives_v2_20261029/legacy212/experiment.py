"""One-worker natural-window study. No actual Eye inputs or key fitting."""
import argparse, collections, itertools, statistics
import numpy as np
from common import *
from language import read_books, rank_maps, mapped, build, KN
from objective import old, SourcePrior, legal, number
import classes170 as C
from analysis import metrics, gain, monotonic, decision, safe, med

def natural(books,maps,a,tag):
    lang='en' if tag%2==0 else 'fi';b=next(b for b in books if b['language']==lang and b['heldout']);x=mapped(b,maps,a)
    p=old.params(11,a);r=rng(tag,'natural');by={k:collections.defaultdict(list) for k in range(1,6)}
    for s in range(len(x)-max(p['lengths'])):
        for k in range(1,6):by[k][bytes(x[s:s+k])].append(s)
    mat=[[0]*9 for _ in range(9)]
    for (i,j),v in zip(itertools.combinations(range(9),2),p['prefix']):mat[i][j]=mat[j][i]=v
    for attempt in range(10000):
        starts=[];rows=[]
        for i,L in enumerate(p['lengths']):
            if not i:choices=range(len(x)-max(p['lengths']))
            else:
                k=max(mat[i][:i]);ref=next(j for j in range(i) if mat[i][j]==k)
                choices=by[k].get(bytes(rows[ref][:k]),[])
                choices=[s for s in choices if all(x[s+mat[i][j]]!=rows[j][mat[i][j]] for j in range(i))]
            if not choices:break
            s=r.choice(choices);starts.append(s);rows.append(x[s:s+L].tolist())
        if len(rows)==9:
            assert old.tree(rows)==p['prefix'];return p,rows,dict(language=lang,book=b['book'],starts=starts,attempts=attempt+1,source='nine unedited consecutive class-mapped letter windows, conditioned only on exact opening tree')
    raise RuntimeError('natural-tree construction exhausted predeclared10000 attempts')

def makekey(p,tag):
    # A=6 needs6 reader-containing sites; the original f=5 cannot contain6 readers.
    q={**p,'f':max(p['f'],p['a'])};return old.make_key(q,rng(tag,'key'))

def nulltext(pt,p,tag):
    r=rng(tag,'null');out=[]
    opens=[0]*9
    for (i,j),v in zip(itertools.combinations(range(9),2),p['prefix']):opens[i]=max(opens[i],v);opens[j]=max(opens[j],v)
    for row,k in zip(pt,opens):
        tail=row[k+1:].copy();r.shuffle(tail);out.append(row[:k+1]+tail)
    assert old.tree(out)==p['prefix'] and all(collections.Counter(x)==collections.Counter(y) for x,y in zip(out,pt))
    return out

def rehearse():
    clock('before_rehearsal')
    # Every metric/finalizer decision branch is exercised before fresh draws.
    assert metrics(0,[-1])['demonstrated_first'];assert metrics(0,[1])['rank']==2
    assert metrics(0,[0])['tied_wrong']==1;assert metrics(0,[])['rank'] is None
    assert metrics(-math.inf,[-math.inf])['margin'] is None
    assert gain(metrics(1,[0]),metrics(2,[0]))==1
    fixture=[dict(kind='plant',base=metrics(0,[-1]),plus=metrics(1,[-1]),margin_gain=1) for _ in range(8)]+[dict(kind='null',base=metrics(0,[-1]),plus=metrics(0,[-1]),margin_gain=0) for _ in range(4)]
    assert decision(fixture)['passed'];assert not decision(fixture[:-1])['passed']
    fixture[-1]['margin_gain']=9;fixture[-2]['margin_gain']=9;assert not decision(fixture)['passed']
    for r in fixture:r['margin_gain']=None
    assert decision(fixture)['median_plant_margin_gain'] is None
    assert monotonic([dict(walk_length=L,g=L) for L in C.LENGTHS],'g')['passes']
    assert not monotonic([],'g')['passes']
    m=KN(4,[np.array([0,1,2,3,0,2,1,3]*20,dtype=int)])
    row=[[0,1,2,3,0]];named=[m.named([[perm[x] for x in row[0]]]) for perm in itertools.permutations(range(4))]
    mm=max(named);assert abs(m.anonymous(row)-(mm+math.log(sum(math.exp(s-mm) for s in named)/24)))<1e-12
    p=old.params(11,6);k=makekey(p,-212);pt=[[i%6 for i in range(L)] for L in p['lengths']];ct=old.encode(k,pt)
    assert legal(k) and old.decode(k,ct)==pt
    # Saved fixture feeds analysis, receipt JSON and finalizer pass/fail/stop branches.
    save('generated/rehearsal_cases.json',fixture)
    from finalize import rehearsal as finalizer_rehearsal
    from verify import rehearsal as verifier_rehearsal
    finalizer_rehearsal();verifier_rehearsal()
    save('REHEARSAL.json',dict(pass_all=True,branches=['finite_pass','ranking_fail','ties','empty','minus_inf','missing_case','null_failure','undefined_gain','monotonic_pass_fail','KN_normalization','all_namings','A6_legal_key'],checkpoint=clock('rehearsal_checkpoint')))

def prepare():
    clock('before_stage1');assert load('STAGE0_REPLAY.json')['reading']=='PASS';rehearse()
    books=read_books();maps,ranks=rank_maps(books)
    save('MAPS.json',dict(rule='Training-only frequency rank, equal book weight within language, ties Unicode alphabetic, zero-based rank modulo A. NFC uppercase; discard every nonletter including spaces; EN A-Z, FI A-ZÄÖÅ.',maps=maps,ranks=ranks))
    for a in (6,4):
        lm,tr=build(books,maps,a)
        np.savez(ROOT/f'generated/lm{a}.npz',p1=lm.p1,p2=lm.p2,p3=lm.p3)
    protocol=dict(namespace=212000000,scope='Synthetic only; explicit paths in ACCESS_ALLOWLIST.json; no Eye bodies, step197, scratch, private fixture or other running-task output.',books=load('BOOK_PINS.json'),heldout={'en':1342,'fi':36190},training='Other7 pinned books only.500000 letters per language, equal perbook quota:2ENx250000,5FIx100000. No ngrams across book boundaries.',map=load('MAPS.json'),lm='Interpolated Kneser-Ney, order3 primary/order2 secondary, fixed discount.75; no fitted hyperparameters. Anonymous class log-likelihood is logmeanexp over A! fixed-map global namings, uniform naming prior. Body histories reset.',generator='N11, two transposition factors per letter; lengths13,14,16,13,18,16,16,16,15 total137; unchanged scaled opening tree. Nine unedited consecutive mapped-letter windows from same heldout book, selected sequentially under tree constraints, max10000 restarts. No motifs/BE/substitutions inserted, no positive157-support conditioning. Keys independent of windows, same142 sampler with f=max(floor(N/2),A), hence f6 atA6 and f5 atA4; unsorted named readers retained.',pilot='64 fresh137-letter windows,32EN32FI, versus independent unigram-preserving shuffles. Seed212000000+i, purposepilot_A. Named order3 likelihood binding>=58/64 atA6. Also report anonymous/order2. If fails, stop margin study; try one274-letter pilot only; it does not reopen137 study.',margin='A6 primary8plants+4nulls; A4 secondary8+4. Plant tags212000100+i+1000*(6-A);null tags212000200+i+1000*(6-A), paired first4plants. Null perbody suffix shuffle strictly after opening/fork, preserve every perbody unigram and exact opening tree; it destroys higher-order dependencies, not a theorem of zero LM gain. Same paired key. All cases retained, no yield resampling.',alternatives='Byte-identical170 complete-decoding single-factor walk at truth, true S/readers supplied. Uniform replacement, lengths1,2,4,8,16, target32distinct wrong global relabelling classes. Earliest32, max180s including root scan and max5000 endpoints/case, no root means stop. Purpose/namespace212 replaces170 RNG only. First representative per(class,length); wrong classes use same anonymous naming marginal. Each legal complete key reencrypts every body. These are local oracle diagnostics, not global recovery or Bayes class masses.',scores='Unchanged157 exact SourcePrior logscore and that score plus anonymous order3 LM loglikelihood with weight1; order2 also reported. minusInf+finite stays minusInf; undefined infinity differences are null and never converted to gains. LM-only ranks/gains descriptive diagnostic when157 source support absent.',metrics='True class rank1+strictlyhigher sampledclasses, ties separately, strict first requires nonempty competition and truth>bestwrong. Margin truth-bestwrong; fraction strictlybeaten.170 finite gap median monotonicity1,2,4,8,16 with allgroups required. Class representatives deduplicated forrank; allclass/lengthrows for monotonicity.',success='>=7/8 strictlyfirst A6 plants, positive median finite gain,4nulls with finite gain and median<=halfplantgain. Undefined/infinite and empty contests supply no gain/win credit. Report how many finite records support eachmedian.',bits='Finite plant margin gain/(137ln2) if defined. Also descriptive pilot LLR/(Lln2) and heldout unigram entropy minusKN crossentropy; these are source discrimination, not conditional ciphertext information.181 has H(P|Q)=3.727314212bits/8symbols atN5A2; toy fixeddeficit extrapolation L=3.727314212/g at measured positiveg, and rate comparison. No transfer claim toN11/N83 or98% recovery.',resources=dict(workers=1,threads=1,seconds_per_case=180,cap=12600,reserve_closeout=600),checkpoint=clock('stage1_freeze_checkpoint'))
    save('PROTOCOL.json',protocol)
    files=['common.py','model142.py','objective.py','classes170.py','language.py','analysis.py','experiment.py','finalize.py','verify.py','PROTOCOL.json','MAPS.json','BOOK_PINS.json','ACCESS_ALLOWLIST.json']
    save('SEAL.json',dict(fresh_draws_before_seal=0,files=[dict(path=f,sha256=digest(ROOT/f)) for f in files],checkpoint=clock('sealed_before_fresh_draws')))
    print('FROZEN',digest(ROOT/'PROTOCOL.json'),flush=True)

def models():
    verify_seal();books=read_books();maps=load('MAPS.json')['maps'];return books,maps,{a:build(books,maps,a)[0] for a in (6,4)}

def pilot_one(books,maps,lm,a,L):
    rows=[]
    for i in range(64):
        lang='en' if i%2==0 else 'fi';b=next(b for b in books if b['heldout'] and b['language']==lang);x=mapped(b,maps,a);r=rng(212000000+i,f'pilot_{a}_{L}');s=r.randrange(len(x)-L);pt=x[s:s+L].tolist();sh=pt.copy();r.shuffle(sh)
        rows.append(dict(index=i,language=lang,book=b['book'],start=s,length=L,named3=lm.named([pt])-lm.named([sh]),named2=lm.named([pt],2)-lm.named([sh],2),anonymous3=lm.anonymous([pt])-lm.anonymous([sh]),anonymous2=lm.anonymous([pt],2)-lm.anonymous([sh],2)))
    save(f'generated/pilot_A{a}_L{L}.json',rows)
    return dict(a=a,length=L,pairs=64,**{name:dict(wins=sum(r[name]>0 for r in rows),median_llr_nats=med([r[name] for r in rows]),median_bits_per_character=med([r[name]/L/math.log(2) for r in rows])) for name in ('named3','named2','anonymous3','anonymous2')})

def pilot():
    clock('before_stage2');books,maps,lms=models();entropy=[];p=[]
    for a,lm in lms.items():
        for b in books:
            if not b['heldout']:continue
            x=mapped(b,maps,a);freq=np.bincount(x,minlength=a)/len(x);h=-float(sum(v*math.log2(v) for v in freq if v))
            entropy.append(dict(a=a,book=b['book'],language=b['language'],characters=len(x),unigram_entropy=h,order2_bits=-lm.named([x],2)/len(x)/math.log(2),order3_bits=-lm.named([x],3)/len(x)/math.log(2)))
        p.append(pilot_one(books,maps,lm,a,137))
    passed=p[0]['named3']['wins']>=58
    long=pilot_one(books,maps,lms[6],6,274) if not passed else None
    save('STAGE2_PILOT.json',dict(passed=passed,cross_entropy=entropy,pilots=p,longer_fallback=long,checkpoint=clock('stage2_checkpoint')))
    print(json.dumps(load('STAGE2_PILOT.json')),flush=True)

def contest(p,pt,key,meta,lm,a,tag,kind):
    clock(f'before_stage3_A{a}_{tag}');start=time.monotonic();deadline=start+min(180,max(0,clock('case_budget')['remaining_seconds']-600))
    ct=old.encode(key,pt);assert legal(key) and old.decode(key,ct)==pt and old.tree(ct)==p['prefix']
    prior=SourcePrior(p);base=prior.score_text(tuple(map(tuple,pt)));ll=lm.anonymous(pt);ll2=lm.anonymous(pt,2)
    C.rng=rng;walk=C.Walk(key,ct,tag,'margin');classes=set();seen=set();rows=[];attempts=0
    while walk.root_neighbors and len(classes)<32 and attempts<5000 and time.monotonic()<deadline:
        L=C.LENGTHS[attempts%5];res=walk.endpoint(L,deadline)
        if res is None:break
        k,q=res;attempts+=1
        if C.canonical(q)==C.canonical(pt):continue
        sig=C.class_hash(q)
        if (sig,L) in seen:continue
        classes.add(sig);seen.add((sig,L));s=prior.score_text(tuple(map(tuple,q)));l=lm.anonymous(q);l2=lm.anonymous(q,2)
        assert legal(k) and old.encode(k,q)==ct
        diff=lambda x,y:safe(x-y) if not(x==y and math.isinf(x)) else None
        rows.append(dict(class_sha256=sig,walk_length=L,key=k,plaintext=q,base=safe(s),plus=safe(s+l),plus2=safe(s+l2),lm=l,lm2=l2,base_gap=diff(base,s),plus_gap=diff(base+ll,s+l),lm_gap=ll-l,**C.accuracy(q,pt,a)))
    uniq={}
    for row in rows:uniq.setdefault(row['class_sha256'],row)
    u=list(uniq.values());m0=metrics(base,[float(r['base']) for r in u]);m1=metrics(base+ll,[float(r['plus']) for r in u]);m2=metrics(base+ll2,[float(r['plus2']) for r in u]);ml=metrics(ll,[r['lm'] for r in u])
    result=dict(id=tag,a=a,kind=kind,source=meta,true_base=safe(base),true_lm=ll,true_lm2=ll2,true_plus=safe(base+ll),base=m0,plus=m1,plus2=m2,lm_only=ml,margin_gain=gain(m0,m1),distinct_wrong_classes=len(classes),rows=len(rows),endpoints=attempts,zero_source_wrong=sum(not math.isfinite(float(r['base'])) for r in u),stop='isolated_root' if not walk.root_neighbors else ('target32' if len(classes)>=32 else 'case_cap'),**walk.counters(),seconds=time.monotonic()-start,checkpoint=clock(f'stage3_A{a}_{tag}_checkpoint'))
    save(f'generated/case_{tag}.json',dict(result=result,params=p,truth=pt,key=key,ciphertext=ct,alternatives=rows))
    return result,rows

def margin():
    assert load('STAGE2_PILOT.json')['passed'],'binding pilot failed: no margin generation'
    clock('before_stage3');books,maps,lms=models();allcases=[];allrows={6:[],4:[]}
    for a in (6,4):
        for i in range(8):
            tag=212000100+i+(6-a)*1000;p,pt,meta=natural(books,maps,a,tag);key=makekey(p,tag)
            result,rows=contest(p,pt,key,meta,lms[a],a,tag,'plant');allcases.append(result);allrows[a]+=rows
            save('STAGE3_CHECKPOINT.json',dict(cases=allcases))
            print(json.dumps(result),flush=True)
            if i<4:
                nt=212000200+i+(6-a)*1000;q=nulltext(pt,p,nt);result,rows=contest(p,q,key,{**meta,'matched_plant':tag,'shuffle':True},lms[a],a,nt,'null');allcases.append(result)
                save('STAGE3_CHECKPOINT.json',dict(cases=allcases));print(json.dumps(result),flush=True)
    summaries={str(a):dict(**decision([r for r in allcases if r['a']==a]),base_monotonic=monotonic(allrows[a],'base_gap'),plus_monotonic=monotonic(allrows[a],'plus_gap'),lm_monotonic=monotonic(allrows[a],'lm_gap')) for a in (6,4)}
    save('STAGE3_MARGIN.json',dict(cases=allcases,summaries=summaries,checkpoint=clock('stage3_checkpoint')))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','pilot','margin']);args=ap.parse_args();globals()[args.stage]()
