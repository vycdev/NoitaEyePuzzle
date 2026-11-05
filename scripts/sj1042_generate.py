"""Frozen classes for synthetic decoder-relative puzzle readability tests."""
from sj1042_common import *
import subprocess, bisect, pickle
KINDS=['P','S1','S2','S3','S4','S5','S6','S7']
def freeze():
    clock('stage1_class_freeze')
    models=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json');rows=[]
    for m in models['models']:
        p=Path(m['path']);assert sha(p)==m['sha256'];rows.append(pin(p))
    for b in models['books']:
        p=Path(b['path']);assert sha(p)==b['sha256'];rows.append(pin(p))
    write(R/'CLASSES_FREEZE1042.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),lengths=[110,300,1027],
      classes=dict(P='Exact normalized contiguous public-book windows, word start; final word may be cut.',
       S1='Uniform shuffle of complete internal words of the matching P window; edge fragments retained.',
       S2='Empirical word bigram Markov, unigram fallback. Half source-book, half decoder-training books.',
       S3='Empirical word trigram Markov, bigram then unigram fallback. Half source-book, half decoder-training books; no resets or forced corruption.',
       S4='Conditional character order5 samples from the exact frozen1013/P1 table, temperature1.',
       S5='Beam maximization of exact P1/1013 order5 log score; uniform independent fixed per-position allowed-letter sets. Even split K=8,16,A-1,A; beam64/128 alternating. P1 and1013 use the same score at fixed depth.',
       S6='Even split sorted word lists, shuffled word lists, spelled numerals, repeated word-table templates. No prose snippets.',
       S7='Shuffled original sentence units from source book; report-only, counts as readable.'),
      pilots_per_class_length=32,heldout_per_class={110:128,300:128,1027:400},
      seeds='1042*1000000 + A*10000 + length + phase_code*100000 + index*101 + class_index*7',
      phases=dict(pilot=0,reference=1,heldout=2),
      pilot_target='At1027: P>=30/32; every S1..S6<=1/32. S7 report only. If no finite design passes, stop heldout validation with LOW_POWER.',
      heldout_target='At1027: P>=95% pooled and each predeclared register; eachS1..S6>=99% rejected.110/300report only. Wilson95% intervals.',
      normalization=ABC,letter_count_includes_spaces=True,space_framing='one normalized body; no punctuation or sentence boundary supplied to judge',
      models=rows,implementation=[pin(ROOT/'scripts'/n) for n in ['sj1042_generate.py','sj1042_adversary.cpp','sj1042_common.py']],
      binary=pin(G/'adversary'),reservations=pin(R/'RESERVATIONS1042.json'),heldout_scores_opened=False))
def window(text,N,rng):
    starts=[m.start() for m in re.finditer(r'(?<!\S)\S',text) if m.start()+N<len(text)]
    s=rng.choice(starts);return text[s:s+N],s
class Markov:
    def __init__(self,text):
        self.words=text.split();self.bi=collections.defaultdict(list);self.tri=collections.defaultdict(list)
        for i,w in enumerate(self.words):
            if i:self.bi[self.words[i-1]].append(w)
            if i>1:self.tri[tuple(self.words[i-2:i])].append(w)
    def emit(self,N,order,rng):
        i=rng.randrange(max(1,len(self.words)-2));ws=self.words[i:i+order-1];size=sum(map(len,ws))+len(ws)-1
        while size<N:
            choices=self.tri.get(tuple(ws[-2:])) if order==3 else None
            choices=choices or self.bi.get(ws[-1]) or self.words
            w=rng.choice(choices);ws.append(w);size+=1+len(w)
        return ' '.join(ws)[:N]
def generate(phase,A,lengths=None):
    clock('stage1_generate_begin',phase=phase,A=A)
    f=read(R/'CLASSES_FREEZE1042.json');assert sha(ROOT/'scripts/sj1042_generate.py')==f['implementation'][0]['sha256']
    if phase=='heldout':assert read(R/f'FREEZE_A{A}_1042.json')['pilot_pass']
    books=[b for b in read(R/'RESERVATIONS1042.json')['books'] if b['A']==A and b['role']==('heldout' if phase=='heldout' else 'calibration')]
    phaseid={'pilot':0,'reference':1,'heldout':2}[phase];data={};chains={};sents={}
    for b in books:
        s=Path(b['normalized']['path']).read_text()
        lo,hi=(0,len(s)) if phase=='heldout' else (b['reference_end'],len(s)) if phase=='pilot' else (b['train_end'],b['reference_end'])
        data[b['book']]=s[lo:hi];chains[b['book']]=Markov(s[lo:hi])
        whole=read(G/'books'/f'sentences{b["book"]}.json');sents[b['book']]=[s for s in whole if s]
    meta=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')
    decoder=Markov(' '.join(Path(b['path']).read_text() for b in meta['books'] if b['A']==A))
    requests=[];rows=[]
    for N in lengths or f['lengths']:
        n=32 if phase in ['pilot','reference'] else f['heldout_per_class'][str(N)]
        for i in range(n):
            b=books[i%len(books)];bid=b['book'];seed=1042000000+A*10000+N+phaseid*100000+i*101
            rng=random.Random(seed);p,offset=window(data[bid],N,rng)
            for k,kind in enumerate(KINDS):
                local=random.Random(seed+k*7);name=f'{phase}_A{A}_N{N}_{kind}_{i:04}'
                r=dict(id=name,phase=phase,A=A,length=N,kind=kind,index=i,book=bid,register=b['register'],seed=seed+k*7)
                if kind=='P':s=p;r['offset_in_phase_slice']=offset
                elif kind=='S1':
                    ws=p.split(' ');internal=ws[1:-1];local.shuffle(internal);s=' '.join([ws[0],*internal,ws[-1]])
                elif kind in ['S2','S3']:
                    chain=chains[bid] if i%2==0 else decoder;s=chain.emit(N,int(kind[-1]),local);r['adversary_training']='source_phase_slice' if i%2==0 else 'decoder_training_books'
                elif kind in ['S4','S5']:
                    if kind=='S4':mode,K,B='sample',A,1
                    else:mode,K,B='beam',[8,16,A-1,A][i%4],[64,128][(i//4)%2]
                    requests.append(f'{name} {mode} {N} {K} {B} {seed+k*7}');r.update(allowed_letters=K,beam=B);s=None
                elif kind=='S6':
                    words=decoder.words;sub=i%4
                    if sub==0:ws=sorted(local.choices(words,k=500))
                    elif sub==1:ws=local.choices(words,k=500)
                    elif sub==2:ws=local.choices(('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty' if A==27 else 'nolla yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän kymmenen yksitoista kaksitoista kolmetoista neljätoista viisitoista kuusitoista seitsemäntoista kahdeksantoista yhdeksäntoista kaksikymmentä').split(),k=500)
                    else:
                        cells=local.sample(words,12);ws=(cells*100)
                    s=' '.join(ws)[:N];r['subclass']=['sorted_list','shuffled_list','numerals','repeated_table'][sub]
                else:
                    units=[];size=0;source=sents[bid];start=local.randrange(len(source))
                    while size<N+200:
                        unit=source[(start+len(units))%len(source)];units.append(unit);size+=1+len(unit)
                    local.shuffle(units);s=' '.join(units)[:N]
                if s is not None:assert len(s)==N,(name,len(s),N)
                r['text']=s;rows.append(r)
    model=next(m for m in meta['models'] if m['A']==A)
    inp='\n'.join(requests)+'\n';request=G/'packets'/f'{phase}_A{A}_requests.txt';request.write_text(inp)
    t=time.monotonic();run=subprocess.run([str(G/'adversary'),str(A),model['path']],input=inp,capture_output=True,text=True,check=True)
    result={}
    for line in run.stdout.splitlines():
        name,score,s=line.split();result[name]=(''.join(ABC[A][ord(c)-65] for c in s),float(score))
    assert len(result)==len(requests)
    for r in rows:
        if r['text'] is None:r['text'],r['decoder_log_score']=result[r['id']]
        assert len(r['text'])==r['length'] and set(r['text'])<=set(ABC[A])
    p=G/'packets'/f'{phase}_A{A}.jsonl'
    with p.open('w') as out:
        for r in rows:out.write(json.dumps(r,ensure_ascii=False)+'\n')
    write(R/f'{phase.upper()}_A{A}_INPUT_SEAL1042.json',dict(packet=pin(p),rows=len(rows),requests=pin(request),
         generator_seconds=time.monotonic()-t,before_judge_scoring=True,phase=phase,A=A,
         counts=dict(collections.Counter(f'{r["kind"]}:{r["length"]}' for r in rows))))
    clock('stage1_generate_complete',phase=phase,A=A,rows=len(rows))
if __name__=='__main__':
    if len(sys.argv)==1 or sys.argv[1]=='freeze':freeze()
    else:generate(sys.argv[1],int(sys.argv[2]))
