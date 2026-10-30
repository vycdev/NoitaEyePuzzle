"""Synthetic N7 exhaustive catalogues and frozen B2 experiment, step 518.

All enumeration is finite, with no discovery/search cap. Solver artifacts carry
only ciphertext/parameters. Answers are in a separate evaluator directory and
all stage outputs are sealed before the stage's grading. This is procedural
separation, not an operating-system enforced blind experiment.
"""
from common import *
import collections,itertools,math,random,re,shutil,statistics,subprocess,sys,unicodedata
from fractions import Fraction as Q
import numpy as np
from source_bounds import old,openings
from source_probability import probability
from source448 import Source,lse
from language436 import normalize,train,PERMS

HIST=REPO/'results/language_prior_rung_c_v2_n9_20261030'
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_prior_rung_c_v2_n9_20261030')

def split(flat,lens):
    at=0;rows=[]
    for n in lens:rows.append(list(flat[at:at+n]));at+=n
    assert at==len(flat)
    return rows

def logq(q):return math.log2(q.numerator)-math.log2(q.denominator) if q else -math.inf

def coefficient(n,state):
    # Copied algebra from197/270. Integer counts come from complete enumeration.
    f=3;g=n-3;k=state//100;nf=state%100//10;ng=state%10;nx=k-nf-ng;c=Q(7836693,500000000)
    ws=Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*c**k*(1-c)**(min(f,g)-k)
    wf=Q(2,n*(f-1))*(1-c);wg=Q(2,n*(g-1))*(1-c)
    wx=c*Q(1,n)*(Q(1,f)+Q(1,g));z=1-f*wx
    return ws*Q(1,g)**(3-k)*(wf/z)**nf*(wg/z)**ng*(wx/z)**nx/math.comb(n,3)

def physical(key,text):
    n=key['n'];assert sorted(key['deck'])==list(range(n))
    assert set(key['read'])==set(key['F']) and len(set(key['read']))==3
    inv=[]
    for j,u in enumerate(key['actions']):
        v=key['S'].copy();x,y=key['pairs'][j][0];assert x!=y;v[x],v[y]=v[y],v[x]
        assert v==u and key['read'][j] not in [u[r] for r in key['read']]
        w=[0]*n
        for site,src in enumerate(u):w[src]=site
        inv.append(w)
    initial=[0]*n
    for site,card in enumerate(key['deck']):initial[card]=site
    out=[]
    for body in text:
        pos=initial.copy();ct=[]
        for a in body:ct.append(pos.index(key['read'][a]));pos=[inv[a][v] for v in pos]
        out.append(ct)
    return out

def params(L):
    # Keep448's source geometry exactly, changing only N/f/m and body lengths.
    p=json.loads((HIST/'SOURCE_DESIGN.json').read_text())['packet_parameters']
    p.update(n=7,f=3,m=1,lengths=[L]*9);p['lengths'][4]+=8
    return p

def prepare_sources():
    clock('sources_before');design=json.loads((HIST/'SOURCE_DESIGN.json').read_text())
    books={};training=[];pins={};words=collections.Counter()
    for row in design['books']:
        path=REPO/row['path'];assert digest(path)==row['sha256']
        raw=path.read_bytes();tokens=normalize(raw);end=int(.6*len(tokens));begin=int(.8*len(tokens))
        training.append(tokens[:end]);books[row['book']]=dict(language=row['language'],tokens=tokens[begin:].tolist())
        # Dictionary of vowel/consonant word shapes, only from the training split.
        seq=tokens[:end].tolist();cur=[]
        for x in [*seq,2]:
            if x==2:
                if len(cur)>=4:words[''.join(map(str,cur))]+=1
                cur=[]
            else:cur.append(x)
        pins[row['path']]=digest(path)
    frozen=SAVED/'generated/language_model.json';model=json.loads(frozen.read_text())
    rebuilt=train(training)
    assert model==rebuilt,'Frozen448 LM reconstruction mismatch'
    assert digest(frozen)=='d69c62ed11563544df6923ff99a370eaf7d82ffaaf4c8d811bd3bb8816fd40e6'
    shutil.copyfile(frozen,ROOT/'generated/language_model.json')
    save('generated/evaluator/books.json',books)
    save('generated/word_shapes.json',sorted(w for w,c in words.items() if c>=5))
    save('SOURCE_REBUILD.json',dict(status='PASS',source_pins=pins,model_sha256=digest(frozen),training_symbols=model['symbols'],dictionary_sha256=digest(ROOT/'generated/word_shapes.json'),word_shapes=sum(c>=5 for c in words.values()),checkpoint=clock('sources_checkpoint')))

def generate(tag,L,language):
    r=random.Random(tag);p=params(L);books=read('generated/evaluator/books.json')
    ids=sorted(int(k) for k,b in books.items() if b['language']==language)
    bid=r.choice(ids);book=books[str(bid)]['tokens'];key=old.make_key(p,r);op=openings(p)
    def window(n):
        s=r.randrange(len(book)-n+1);return book[s:s+n]
    for attempt in range(10000):
        base=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,g,children in p['forks']:
            vals=r.sample(range(3),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v
        for b in range(9):
            for t in range(op[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(2);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']);motif=window(m)
        for b,off in zip((1,2),p['motif_offsets']):
            s=r.randint(op[b]+1,len(text[b])-m-off)
            for at in (s,s+off):text[b][at:at+m]=motif
        for t,g,children in p['forks']:
            child=r.randrange(len(children));v=window(1)
            for b in children[child]:text[b][t+1:t+2]=v
        if old.tree(text)==p['prefix']:break
    else:raise RuntimeError('source rejection cap')
    ct=old.encode(key,text);assert physical(key,text)==ct
    stem=f'{tag}_L{L}';packet=dict(tag=tag,language=language,params=p,ciphertext=ct)
    save(f'generated/solver/{stem}.input.json',packet)
    save(f'generated/evaluator/{stem}.answer.json',dict(key=key,plaintext=text,book=bid,attempts=attempt+1))
    return stem

def null_packet(tag,L):
    p=params(L);r=random.Random(tag);stem=f'{tag}_L{L}'
    save(f'generated/solver/{stem}.input.json',dict(tag=tag,params=p,ciphertext=[[r.randrange(7) for _ in range(n)] for n in p['lengths']]))
    return stem

def enumerate_packet(stem):
    packet=read(f'generated/solver/{stem}.input.json');p=packet['params'];n=p['n'];ct=packet['ciphertext']
    flat=canon(x for b in ct for x in b);q=split(flat,p['lengths']);labels=[]
    for b in ct:
        for x in b:
            if x not in labels:labels.append(x)
    labels+=sorted(set(range(n))-set(labels))
    path=ROOT/f'generated/solver/{stem}.native';out=path.with_suffix('.tsv')
    path.write_text(str(n)+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in q)+'\n')
    remaining=clock(stem+'_enumeration_before')['remaining_seconds']
    proc=subprocess.run([str(ROOT/'generated/enumerate518'),str(path),str(out)],capture_output=True,text=True,check=True,timeout=max(1,remaining-600))
    stats=json.loads(proc.stderr);assert stats['key_combinations_containing_first_label']==math.comb(n-1,2)*(5640 if n==5 else 7225344)
    masses=collections.defaultdict(Q);keys={};terms=collections.defaultdict(collections.Counter)
    for line in out.read_text().splitlines():
        state,enc,count,ss,rr,pp=line.split('\t');state=int(state);count=int(count);text=tuple(map(int,enc))
        masses[text]+=coefficient(n,state)*count;terms[text][state]+=count
        if text in keys:continue
        s=list(map(int,ss.split(',')));r=list(map(int,rr.split(',')));pairs=list(map(int,pp.split(',')));actions=[];ps=[]
        for a in range(3):
            u=s.copy();x,y=pairs[2*a:2*a+2];u[x],u[y]=u[y],u[x];actions.append(u);ps.append([[x,y]])
        key=dict(n=n,a=3,m=1,S=s,read=r,F=sorted(r),deck=labels,actions=actions,pairs=ps)
        assert physical(key,split(text,p['lengths']))==ct
        keys[text]=key
    assert sum(sum(t.values()) for t in terms.values())==stats['complete_keys']
    result=dict(tag=packet['tag'],stats=stats,classes=[dict(plaintext=t,class_mass=str(masses[t]),key=keys[t],coefficients=dict(terms[t])) for t in sorted(masses)],tsv_sha256=digest(out))
    save(f'generated/solver/{stem}.catalogue.json',result)
    return result

def select(stem,b2=False):
    packet=read(f'generated/solver/{stem}.input.json');p=packet['params'];cat=enumerate_packet(stem)
    source=Source(read('generated/language_model.json'));rows=[]
    for row in cat['classes']:
        text=split(row['plaintext'],p['lengths']);a=Q(row['class_mass'])*probability(p,text)
        row.update(A_weight=str(a),A_log2=logq(a) if a else None)
        if b2:
            b=logq(Q(row['class_mass']))+source.score(p,text)
            row['B2_log2']=b if math.isfinite(b) else None
        rows.append(row)
    output=dict(tag=packet['tag'],classes=len(rows),positive_classes=sum(Q(r['A_weight'])>0 for r in rows),rows=rows,stats=cat['stats'],arms={})
    for arm in (('A','B2') if b2 else ('A',)):
        logs=[r[arm+'_log2'] if r[arm+'_log2'] is not None else -math.inf for r in rows];z=lse(logs)
        if arm=='A':best=max((Q(r['A_weight']) for r in rows),default=Q(0));i=next((i for i,r in enumerate(rows) if best>0 and Q(r['A_weight'])==best),None)
        else:best=max(logs,default=-math.inf);i=next((i for i,v in enumerate(logs) if math.isfinite(v) and v==best),None)
        post=[2**(v-z) if math.isfinite(v) else 0. for v in logs]
        for row,v in zip(rows,post):row[arm+'_posterior']=v
        output['arms'][arm]=dict(index=i,selected=None if i is None else rows[i]['plaintext'],max_posterior=max(post,default=0.))
    save(f'generated/solver/{stem}.output.json',output)
    return output

def seal(stage,stems):
    files={f'generated/solver/{s}.{suffix}.json':digest(ROOT/f'generated/solver/{s}.{suffix}.json') for s in stems for suffix in ('input','output')}
    save(stage+'_SEAL.json',dict(files=files,checkpoint=clock(stage+'_sealed_before_grade')))

def grade(stem):
    output=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json');packet=read(f'generated/solver/{stem}.input.json')
    truth=canon(x for b in ans['plaintext'] for x in b);rows=output['rows'];ti=next((i for i,r in enumerate(rows) if tuple(r['plaintext'])==truth),None)
    assert ti is not None,'Complete catalogue omitted planted truth'
    assert Q(rows[ti]['A_weight'])>0,'Truth has zero uniform-source likelihood'
    result=dict(tag=packet['tag'],language=packet['language'],classes=len(rows),positive_classes=output['positive_classes'],truth_present=True,arms={})
    for arm,v in output['arms'].items():
        i=v['index'];chosen=None if i is None else rows[i];correct=i==ti
        tr=rows[ti];w=tr[arm+'_log2'];assert w is not None
        if arm=='A':rank=1+sum(Q(r['A_weight'])>Q(tr['A_weight']) for r in rows)
        else:rank=1+sum(r[arm+'_log2'] is not None and r[arm+'_log2']>w for r in rows)
        if chosen:
            selected=chosen['plaintext'];dist=min(sum(x!=perm[y] for x,y in zip(truth,selected)) for perm in PERMS)
            reencryption=physical(chosen['key'],split(selected,packet['params']['lengths']))==packet['ciphertext']
        else:dist=None;reencryption=False
        result['arms'][arm]=dict(correct=correct,truth_rank=rank,truth_posterior=tr[arm+'_posterior'],truth_log2_posterior=w-lse(r[arm+'_log2'] if r[arm+'_log2'] is not None else -math.inf for r in rows),distance=dist,accuracy=None if dist is None else 1-dist/len(truth),exact_reencryption=reencryption,max_posterior=v['max_posterior'])
    if 'B2' in result['arms']:
        gain=result['arms']['B2']['truth_log2_posterior']-result['arms']['A']['truth_log2_posterior']
        result.update(gain_bits=gain,gain_bits_per_char=gain/len(truth))
    return result

def word_hit(text):
    if text is None:return dict(readable=False,hits=0,eligible=0,ratio=0.)
    words=set(read('generated/word_shapes.json'));best=dict(readable=False,hits=0,eligible=0,ratio=0.)
    for perm in PERMS:
        eligible=hits=0
        for row in text:
            current=[]
            for y in [*row,None]:
                x=2 if y is None else perm[y]
                if x==2:
                    if len(current)>=4:
                        eligible+=1;hits+=''.join(map(str,current)) in words
                    current=[]
                else:current.append(x)
        ratio=hits/eligible if eligible else 0.
        v=dict(readable=eligible>=5 and ratio>=.8,hits=hits,eligible=eligible,ratio=ratio)
        if (v['readable'],v['ratio'],v['hits'])>(best['readable'],best['ratio'],best['hits']):best=v
    return best

def grade_null(stem):
    out=read(f'generated/solver/{stem}.output.json');pkt=read(f'generated/solver/{stem}.input.json');b=out['arms']['B2']
    detail=word_hit(None if b['selected'] is None else split(b['selected'],pkt['params']['lengths']))
    return dict(tag=pkt['tag'],classes=out['classes'],positive_classes=out['positive_classes'],B2_max_posterior=b['max_posterior'],posterior_at_least_half=b['max_posterior']>=.5,word_hit=detail,clean=b['max_posterior']<.5 and not detail['readable'])

def gain_summary(rows):
    from scipy.stats import t
    v=[r['gain_bits_per_char'] for r in rows];mean=statistics.mean(v)
    radius=float(t.ppf(.975,len(v)-1))*statistics.stdev(v)/math.sqrt(len(v)) if len(v)>1 else None
    return dict(mean_bits=statistics.mean(r['gain_bits'] for r in rows),mean_bits_per_char=mean,interval95_bits_per_char=None if radius is None else [mean-radius,mean+radius],interval_method='two-sided Student t interval over fresh paired plant gains; descriptive under empirical source law',positive=sum(r['gain_bits']>0 for r in rows),A_correct=sum(r['arms']['A']['correct'] for r in rows),B2_correct=sum(r['arms']['B2']['correct'] for r in rows))

def decide_p0(summary,nulls):
    return summary['mean_bits']>0 and summary['positive']>=8 and summary['B2_correct']>=summary['A_correct']+3 and len(nulls)==12 and all(n['clean'] for n in nulls)

def verdict(stage1=True,regime=True,p0=None,rung=None,incomplete=False):
    if incomplete:return 'INCOMPLETE'
    if not stage1:return 'CATALOGUE_INVALID'
    if not regime:return 'NO_MISS_REGIME'
    if p0 is False:return 'P0_FAIL'
    if rung is True:return 'RUNG_C_PASS'
    if rung is False:return 'P0_FAIL' # Rung failure is below the required pass; label disclosed.
    return 'INCOMPLETE'

def fixture_rehearsal():
    from finish518 import rehearse
    report=rehearse()
    good=dict(mean_bits=.1,positive=8,A_correct=3,B2_correct=6);nulls=[dict(clean=True)]*12
    assert decide_p0(good,nulls)
    checks=[]
    for k,v in [('mean_bits',0),('positive',7),('B2_correct',5)]:
        bad={**good,k:v};assert not decide_p0(bad,nulls);checks.append(k)
    assert not decide_p0(good,[dict(clean=False),*nulls[1:]])
    assert not decide_p0(good,nulls[:11])
    expected=['CATALOGUE_INVALID','NO_MISS_REGIME','P0_FAIL','RUNG_C_PASS','P0_FAIL','INCOMPLETE']
    got=[verdict(stage1=False),verdict(regime=False),verdict(p0=False),verdict(p0=True,rung=True),verdict(p0=True,rung=False),verdict(incomplete=True)]
    assert got==expected
    assert not word_hit(None)['readable'];sample=read('generated/word_shapes.json')[0]
    assert word_hit([[*map(int,(sample+'2')*6)]])['readable']
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',branches=got,report=report,P0_boundary_failures=checks+['null_contamination','missing_null'],empty_and_positive_word_hit=True,checkpoint=clock('finalizer_rehearsal_checkpoint')))

def stage2():
    clock('stage2_regime_before');results=[]
    for L in (20,30,45,70):
        stems=[generate(518000000+i,L,'en' if i<8 else 'fi') for i in range(16)]
        for stem in stems:select(stem)
        seal(f'CAL_L{L}',stems);rows=[grade(s) for s in stems]
        cell=dict(L=L,total_characters=9*L+8,accuracy=sum(r['arms']['A']['correct'] for r in rows),of=16,median_catalogue=statistics.median(r['classes'] for r in rows),median_positive_catalogue=statistics.median(r['positive_classes'] for r in rows),rows=rows)
        cell['qualifies']=cell['accuracy']<=8 and cell['median_catalogue']>=4
        results.append(cell);save('REGIME_PROGRESS.json',dict(cells=results,checkpoint=clock(f'stage2_L{L}_checkpoint')))
        print(json.dumps({k:v for k,v in cell.items() if k!='rows'}),flush=True)
    chosen=next((c['L'] for c in results if c['qualifies']),None)
    save('REGIME.json',dict(selected_L=chosen,cells=results,calibration_tags=list(range(518000000,518000016)),paired_length_design='Same16 excluded seeds, each regenerated at eachL under the exact length-specific source geometry;64 packets. Books uniform within the required8EN/8FI strata.',checkpoint=clock('stage2_checkpoint')))
    return chosen

def freeze(L):
    clock('stage3_freeze_before');fixture_rehearsal()
    protocol=dict(L=L,lengths=params(L)['lengths'],N=7,alphabet=3,f=3,m=1,source='Frozen448 empirical book-window construction with original motif3/offsets3,4 and12% edits, balanced language strata; per-language book selected uniformly;80-100% plant split.',baseline='A: complete exact TC class mass times the349 uniform-latent construction likelihood, integrated over motif/BE geometry; exact Fraction classMAP, lexical tie. This retains the body correlations, rather than iid emitted tokens.',B2='Byte-identical448 source448.Source, order5 pooled nine-book alpha1/2 Markov surrogate; six global namings; exact class-key mass unchanged. Float64 classMAP with lexical exact tie.',B2_model_sha256=digest(ROOT/'generated/language_model.json'),word_detector=dict(dictionary_sha256=digest(ROOT/'generated/word_shapes.json'),rule='Try six global namings; split on space separately per body. Words of length>=4 whose mapped vowel/consonant shape occurs>=5 times in frozen training partition; readable iff>=5 eligible words and hit fraction>=.8. Proxy only: three classes cannot recover literal words.'),pilot_tags=list(range(518100000,518100012)),pilot_null_tags=list(range(518110000,518110012)),rung_tags=list(range(518200000,518200032)),rung_null_tags=list(range(518210000,518210032)),nulls='Independent uniform iid seven-symbol ciphertext in every cell, matched nine body lengths; no opening constraints supplied.',P0='Mean truth log2 posterior gain>0 AND>=8/12 positive AND B2 classMAP correct>=A+3; all12 nulls have no posterior>=.5 and no readable word-hit decode.',rung='Only after P0; B2 classMAP correct>=24/32, each correct case>=98% aligned characters and exact legal re-encryption, all32 matched nulls clean. Exact class correctness implies100% under global naming.',budget_seconds=12600,selection='Seal all outputs of each stage before evaluator truth comparison. Complete finite enumeration; never condition catalogue on planted truth.',allowed_verdicts=['RUNG_C_PASS','P0_FAIL','NO_MISS_REGIME','CATALOGUE_INVALID','INCOMPLETE'],rung_failure_label='P0_FAIL if the pilot passes but final rung fails; report stage distinction explicitly because task supplies no RUNG_C_FAIL label.',files={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},checkpoint=clock('protocol_frozen_before_fresh_generation'))
    save('PROTOCOL.json',protocol)

def trial(stage,count,start,nullstart,L):
    clock(stage+'_before');stems=[generate(start+i,L,'en' if i<count//2 else 'fi') for i in range(count)]
    nulls=[null_packet(nullstart+i,L) for i in range(count)]
    save(stage+'_INPUT_SEAL.json',dict(files={s:digest(ROOT/f'generated/solver/{s}.input.json') for s in stems+nulls},protocol_sha256=digest(ROOT/'PROTOCOL.json')))
    for s in stems+nulls:select(s,True)
    seal(stage,stems+nulls)
    rows=[grade(s) for s in stems];nr=[grade_null(s) for s in nulls];summary=gain_summary(rows)
    passed=decide_p0(summary,nr) if stage=='P0' else summary['B2_correct']>=24 and all(r['arms']['B2']['accuracy']>=.98 and r['arms']['B2']['exact_reencryption'] for r in rows if r['arms']['B2']['correct']) and all(n['clean'] for n in nr)
    result=dict(status='PASS' if passed else 'FAIL',summary=summary,rows=rows,nulls=nr,nulls_clean=sum(n['clean'] for n in nr),checkpoint=clock(stage+'_checkpoint'))
    save(stage+'.json',result);print(json.dumps(dict(stage=stage,summary=summary,nulls_clean=result['nulls_clean'],status=result['status'])),flush=True)
    return passed

def main():
    try:os.nice(10)
    except PermissionError:save('PRIORITY.json',dict(nice_adjustment='denied; one worker retained'))
    command=sys.argv[1]
    if command=='sources':prepare_sources()
    elif command=='calibration':stage2()
    elif command=='pilot':
        L=read('REGIME.json')['selected_L'];assert L is not None;freeze(L);trial('P0',12,518100000,518110000,L)
    elif command=='rung':
        assert read('P0.json')['status']=='PASS';trial('RUNG',32,518200000,518210000,read('PROTOCOL.json')['L'])

if __name__=='__main__':main()
