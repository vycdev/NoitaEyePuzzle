"""Independent recount/grade. Imports no production or copied production module."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/c1k1_keygate_20261102';G=R/'generated'
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[name]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,math,collections,ctypes as C,time,datetime,sys,subprocess
import numpy as np
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
def read(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def checkpoint(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat('2026-11-02T19:10:01+00:00')).total_seconds()
    assert elapsed<12600
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,monotonic=time.monotonic(),**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
def charge(stage,seconds):
    p=R/'MACHINE.jsonl';used=sum(json.loads(s)['seconds'] for s in p.read_text().splitlines())
    assert used+seconds<=3000
    with p.open('a') as f:f.write(json.dumps(dict(stage=stage,seconds=seconds,total_seconds=used+seconds))+'\n')

def encode(model,key,texts):
    if model=='C1':assert len(key)==5 and key[0] in range(1,27) and key[0]%3 and all(0<=a<27 for a in key[1:3])
    else:assert len(key)==3 and 0<=key[0]<19683
    m,h=key[-2:];assert 1<=m<=82 and 0<=h<83
    result=[]
    for text in texts:
        previous=82;out=[]
        if model=='C1':carry=key[2]
        else:board=[[(key[0]//3**(3*r+c))%3 for c in range(3)] for r in range(3)]
        for a in text:
            assert 0<=a<27
            if model=='C1':
                carry,digit=divmod(key[0]*a+key[1]+carry,27);previous=(previous+digit+1)%83
            else:
                digits=[a%3,a//3%3,a//9]
                b=sum(((digits[i]+board[0][i])%3)*3**i for i in range(3))
                tag=(board[1][0]+2*board[1][1]+board[1][2])%3
                rank=(3*b+tag+sum(board[2][i]*3**i for i in range(3)))%82
                previous=[x for x in range(83) if x!=previous][rank]
                for i in range(3):board[i][i]=(board[i][i]+digits[i])%3
                A=((1,1,0),(0,1,1),(1,1,1))
                board=[[sum(A[r][j]*board[c][j] for j in range(3))%3 for c in range(3)] for r in range(3)]
            out.append((m*previous+h)%83)
        result.append(out)
    return result

def framing(packet):
    assert list(map(len,packet))==L
    # Independent group refinement, rather than the production ternary expression.
    groups=[(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
    for i in range(9):
        for j in range(i+1,9):
            common=max(n for members,n in groups if i in members and j in members)
            assert packet[i][:common]==packet[j][:common] and packet[i][common]!=packet[j][common]

def word_model():
    books=[(G/'books'/f'text{bid}.txt').read_text() for bid in [11,84]]
    counts=collections.Counter(w for b in books for w in b.split())
    pairs=collections.Counter((a,b) for s in books for a,b in zip(s.split(),s.split()[1:]))
    doc=(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md').read_text()
    assert sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    tail=doc.split('## Frozen calibrated rules')[1];rules,_=json.JSONDecoder().raw_decode(tail[tail.index('{'):])
    return counts,pairs,np.load(G/'lm27.npy'),rules['base904']['27'],rules['word_order']['27']

def features(texts,model):
    counts,pairs,lp,base,rule=model;total=sum(counts.values());vocab=len(counts)
    grams=[];costs=[];oov=0;llrs=[];ascending=[];trigram_count=0;repeat=0
    for text in texts:
        for t in range(len(text)-3):
            ix=0
            for a in text[t:t+4]:ix=ix*27+a
            grams.append(float(lp[ix]))
        words=[w for w in ''.join(ABC[a] for a in text).split(' ')[1:-1] if w]
        triples=list(zip(words,words[1:],words[2:]));trigram_count+=len(triples);repeat+=len(triples)-len(set(triples))
        for w in words:
            costs.append(-math.log((counts[w]+.1)/(total+.1*(vocab+1))))
            if not counts[w]:oov+=len(w)
        for u,v in zip(words,words[1:]):
            p=(counts[v]+.1)/(total+.1*(vocab+1));alpha=rule['alpha']
            llrs.append(math.log((pairs[u,v]+alpha*p)/(counts[u]+alpha)/p));ascending.append(u<=v)
    f=dict(score=math.fsum(grams),unigram_cost=math.fsum(costs),oov_chars=oov,pair_count=len(llrs),
        llr=math.fsum(llrs)/max(1,len(llrs)),repeat_trigram_fraction=repeat/max(1,trigram_count),
        ascending_pair_fraction=sum(ascending)/max(1,len(ascending)))
    f['accepted_v3']=(f['score']>=base['ngram_floor'] and f['unigram_cost']+2*oov<=base['word_ceiling']
        and f['llr']>=rule['llr_floor'] and f['repeat_trigram_fraction']<=rule['repeat_ceiling']
        and f['ascending_pair_fraction']<=rule['ascending_ceiling'])
    return f

def native_recount(packet,lm):
    library=C.CDLL(str(G/'recount.dylib'));p=C.c_void_p
    library.recount930.argtypes=[C.c_int,p,p,C.c_int,p,C.c_double,p,p,p,C.c_int,C.c_double,p]
    arr=lambda a:np.ascontiguousarray(a,dtype=np.int32)
    flat=arr(sum(packet['ciphertext'],[]));lengths=arr(L)
    capacity=10000;keys=np.empty((capacity,5),np.int32);texts=np.empty((capacity,1027),np.int32)
    scores=np.empty(capacity,np.float64);stats=np.zeros(6,np.uint64);start=time.monotonic()
    n=library.recount930(packet['model']=='K1',flat.ctypes.data,lengths.ctypes.data,9,
        lm[2].ctypes.data,lm[3]['ngram_floor'],keys.ctypes.data,texts.ctypes.data,scores.ctypes.data,
        capacity,120,stats.ctypes.data)
    assert not stats[5]
    result=[]
    for j in range(n):
        flat=texts[j].tolist();pt=[];off=0
        for length in L:pt.append(flat[off:off+length]);off+=length
        result.append((tuple(keys[j,:(3 if packet['model']=='K1' else 5)].tolist()),digest(pt)))
    return result,list(map(int,stats)),time.monotonic()-start

def main(cohort):
    checkpoint(f'{cohort.lower()}_before_independent_recount_and_answer_reveal');start=time.monotonic()
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/c1k1_keygate930_recount.cpp'),'-o',str(G/'recount.dylib')],check=True,timeout=60,env=os.environ)
    sealpath=R/('OUTPUT_SEAL.json' if cohort=='GATE' else 'PILOT_OUTPUT_SEAL.json')
    seal=read(sealpath);commit=read(R/f'{cohort}_INPUT_COMMITMENT.json')
    assert sha(R/f'{cohort}_INPUT_COMMITMENT.json')==seal['input_commitment_sha256']
    assert seal['all_outputs_sealed_before_answer_reveal']
    for r in seal['rows']:assert sha(G/'outputs'/f"{r['label']}.json")==r['output_sha256']
    reveal=datetime.datetime.now(datetime.timezone.utc).isoformat();assert reveal>seal['utc']
    lm=word_model();rows=[];recounts=[];maxdiff=0.;inspection=[]
    for sealed in seal['rows']:
        label=sealed['label'];_,model,idx,kind=label.split('_');idx=int(idx)
        packet=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json')
        framing(packet['ciphertext']);assert out['status']=='EXHAUSTIVE'
        expected={(tuple(c['key']),digest(c['plaintext'])) for c in out['candidates']}
        actual,counts,seconds=native_recount(packet,lm)
        assert set(actual)==expected and len(actual)==len(expected)
        s=out['stats'];assert counts[:5]==[s[k] for k in ['full_legal','ngram_rejected','ngram_passed','legal_xor64','legal_sum64']]
        accepted=[];allfeatures=[]
        for j,c in enumerate(out['candidates']):
            assert encode(model,c['key'],c['plaintext'])==packet['ciphertext'];framing(c['plaintext'])
            f=features(c['plaintext'],lm);allfeatures.append(f)
            for k in f:
                if isinstance(f[k],bool):assert f[k]==c['features'][k]
                else:maxdiff=max(maxdiff,abs(f[k]-c['features'][k]));assert abs(f[k]-c['features'][k])<1e-7
            if f['accepted_v3']:accepted.append(j)
        selected=min(accepted,key=lambda j:(-allfeatures[j]['score'],out['candidates'][j]['key'])) if accepted else None
        assert selected==out['selected'] and accepted==out['accepted_indices']
        answerpath=G/'answers'/f'{cohort}_{model}_{idx}.json';assert sha(answerpath)==commit['answers'][answerpath.name]
        answer=read(answerpath) # All outputs in the entire cohort have already been sealed.
        row=dict(label=label,model=model,index=idx,kind=kind,complete=True,caps=0,
            seconds=out['seconds'],full_legal=s['full_legal'],readable_v3=len(accepted),
            ngram_passed=len(expected),all_admitted_keys_independently_reencrypted=True,
            supplied_plaintext_characters=0)
        if kind=='PLANT':
            truth=answer['plaintext'];assert encode(model,answer['key'],truth)==packet['ciphertext']
            candidate=out['candidates'][selected] if selected is not None else None
            pt=candidate['plaintext'] if candidate else [[] for _ in L]
            correct=sum(a==b for x,y in zip(truth,pt) for a,b in zip(x,y))
            residual=[(b,t) for b in range(9) for t in range(L[b]) if not candidate or pt[b][t]!=truth[b][t]]
            valid=bool(candidate and encode(model,candidate['key'],pt)==packet['ciphertext'])
            row.update(correct_characters=correct,total_characters=1027,exact=correct==1027,
                recovery_criterion=correct/1027>=.98 and valid,physical_equivalence=valid,
                residual_positions=residual,original_key_equality=bool(candidate and candidate['key']==answer['key']),
                selected_key=candidate['key'] if candidate else None,
                selected_plaintext_sha256=digest(pt),ciphertext_sha256=digest(packet['ciphertext']))
            if candidate:inspection.append(dict(label=label,text=[''.join(ABC[a] for a in b) for b in pt],exact=correct==1027))
        else:
            parent=read(G/'inputs'/f'{cohort}_{model}_{idx}_PLANT.json')['ciphertext'];framing(parent)
            for b in range(9):
                old=parent[b];new=packet['ciphertext'][b]
                assert sorted(old)==sorted(new) and old[:OPEN[b]+1]==new[:OPEN[b]+1] and old!=new
                assert all(a!=b for a,b in zip(new,new[1:]))
            row.update(null_invariants_recounted=True,no_readable_null=not accepted)
        rows.append(row);recounts.append(dict(label=label,full_legal=counts[0],
            key_text_decision_fingerprints_agree=True,all_ngram_pass_key_text_sets_identical=True,
            all_a27_decisions_and_ranking_agree=True,seconds=seconds))
        print(label,'verified',counts[0],len(accepted),row.get('correct_characters'),flush=True)
    summaries={}
    for model in sorted({r['model'] for r in rows}):
        plants=[r for r in rows if r['model']==model and r['kind']=='PLANT'];nulls=[r for r in rows if r['model']==model and r['kind']=='NULL']
        count=sum(r['recovery_criterion'] for r in plants);null_count=sum(not r['no_readable_null'] for r in nulls)
        passed=count>=(3 if cohort=='GATE' else 2) and null_count==0
        summaries[model]=dict(label=('GATE_PASSES' if passed else 'GATE_FAILS') if cohort=='GATE' else ('PILOT_PASSES' if passed else 'PILOT_FAILS'),
            plants=len(plants),plants_correct=count,exact_plants=sum(r['exact'] for r in plants),
            nulls=len(nulls),readable_nulls=null_count,caps=0,original_key_equal=sum(r['original_key_equality'] for r in plants))
    result=dict(summaries=summaries,rows=rows,output_seal_utc=seal['utc'],answer_reveal_utc=reveal,
        all_outputs_sealed_first=True,owner_gate_run=cohort=='GATE',eye_run=False,
        equivalence_rule='Every selected legal key independently re-encrypts the entire recovered plaintext to exactly the input; all residual positions listed. Exact outputs have empty residuals.')
    write(R/('GATE_RESULT.json' if cohort=='GATE' else 'PILOT.json'),result)
    write(R/('RECOUNT.json' if cohort=='GATE' else 'PILOT_RECOUNT.json'),dict(pass_recount=True,rows=recounts,
        max_feature_difference=maxdiff,seconds=time.monotonic()-start,
        independence='Standalone Python and separately written forward-table C++ census; imports no production module. Same author, definitions and pinned A27 table shared. All legal key/text decisions recounted by count and two64-bit streaming fingerprints; all ngram-passing key/text sets compared exactly.'))
    write(G/f'{cohort}_inspection.json',inspection)
    charge(cohort.lower()+'_independent_recount_grading',time.monotonic()-start)
    checkpoint(cohort.lower()+'_independent_recount_complete',summaries=summaries)

if __name__=='__main__':main(sys.argv[1])
