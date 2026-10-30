"""One-worker generation, pinned kernel and class-MAP comparison."""
import json,math,os,random,signal,subprocess,sys,time
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history,canon
from language436 import PERMS,train,anonymous_score,log2_prob
from source448 import Source,lse
from solver270 import legal,physical
from solver349 import recover_key

OLD=REPO/'results/language_prior_rung_c_n9_20261030'

def parameters(f=1.):
    p=history().parameters(9,4)
    from source_bounds import openings
    opens=openings(p)
    # Opening includes its forced distinct fork symbol at clock opens[b].
    p['lengths']=[o+1+math.floor((n-o-1)*f) for n,o in zip(p['lengths'],opens)]
    return p

def generate(tag,f=1.,persist=True):
    old=history().old;p=parameters(f);r=random.Random(tag)
    row=r.choice(json.loads((ROOT/'SOURCE_DESIGN.json').read_text())['books'])
    book=json.loads((OLD/f'generated/evaluator/book{row["book"]}.json').read_text())['tokens']
    key=old.make_key(p,r)
    from source_bounds import openings
    opens=openings(p)
    def window(n):
        s=r.randrange(len(book)-n+1);return book[s:s+n],s
    for attempt in range(10000):
        base,start=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        origin=[['opening' if t<=opens[b] else 'background' for t in range(n)] for b,n in enumerate(p['lengths'])]
        for t,g,children in p['forks']:
            vals=r.sample(range(p['a']),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v;origin[b][t]='fork'
        for b in range(9):
            for t in range(opens[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(p['a']-1);text[b][t]=v+(v>=text[b][t]);origin[b][t]='edit'
        m=r.randint(p['motif_min'],p['motif_max']);motif,mi=window(m);copies=[]
        for b,offset in zip((1,2),p['motif_offsets']):
            at=r.randint(opens[b]+1,len(text[b])-m-offset)
            for s in (at,at+offset):
                text[b][s:s+m]=motif;origin[b][s:s+m]=['motif']*m;copies.append([b,s])
        be=[]
        for t,g,children in p['forks']:
            child=r.randrange(len(children));tokens,ti=window(p['block_length'])
            for b in children[child]:
                text[b][t+1:t+1+len(tokens)]=tokens;origin[b][t+1:t+1+len(tokens)]=['BE']*len(tokens)
            be.append(dict(fork=t,child=child,tokens=tokens,window=ti))
        if old.tree(text)==p['prefix']:break
    else:raise RuntimeError('source rejection cap')
    ct=old.encode(key,text);assert legal(key) and physical(key,text)==ct
    packet=dict(tag=tag,params=p,ciphertext=ct)
    answer=dict(key=key,plaintext=text,book=row['book'],base_window=start,motif_window=mi,copies=copies,BE=be,attempts=attempt+1)
    if persist:
        save(f'generated/solver/packet{tag}.input.json',packet);save(f'generated/evaluator/packet{tag}.answer.json',answer)
        save(f'generated/evaluator/origin{tag}.json',origin)
    return packet,answer,origin

def generate_null(tag,parent):
    r=random.Random(tag);packet=read(f'generated/solver/packet{parent}.input.json');ct=[];n=packet['params']['n']
    for body in packet['ciphertext']:
        out=body[:7]
        for _ in body[7:]:
            v=r.randrange(n-1);out.append(v+(v>=out[-1]))
        ct.append(out)
    save(f'generated/solver/packet{tag}.input.json',dict(tag=tag,params=packet['params'],ciphertext=ct))

def read(name):return json.loads((ROOT/name).read_text())
def logfraction(v):
    q=Q(v);return math.log2(q.numerator)-math.log2(q.denominator) if q else -math.inf
def seal(name,files):save(name+'.json',dict(files={str(p.relative_to(ROOT)):digest(p) for p in files},checkpoint=clock(name)))

def run_A(tag):
    clock(f'A{tag}_before');start=time.monotonic()
    seed=448500000+tag-448000000
    cmd=[sys.executable,'-B',str(ROOT/'solver349.py'),f'generated/solver/packet{tag}.input.json',f'case{tag}','--cap','60','--seed',str(seed)]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:out,err=child.communicate(timeout=420)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM);out,err=child.communicate(timeout=5)
        save(f'generated/solver/case{tag}.output.json',dict(tag=tag,classes=[],selected_text=None,selected_key=None,replicate_stems=[],stats={},seconds=time.monotonic()-start,return_status='WHOLE_CASE_TIMEOUT'))
    else:
        if child.returncode:raise RuntimeError(err)
    save(f'generated/solver/case{tag}.log.json',dict(command=cmd,stdout=out,stderr=err))

def make_output(packet,result,arm,model):
    p=packet['params'];rows=result['classes'];hist=history();src=Source(model)
    scores=[]
    for row in rows:
        if arm=='A':v=logfraction(row['weight'])
        elif arm=='B2':v=logfraction(row['class_mass'])+src.score(p,hist.split(row['plaintext'],p['lengths']))
        else:v=logfraction(row['class_mass'])+anonymous_score(model,hist.split(row['plaintext'],p['lengths']),5)
        scores.append(v)
    z=lse(scores);best=max(scores,default=-math.inf)
    if arm=='A':
        weights=[Q(r['weight']) for r in rows];bestq=max(weights,default=Q(0))
        index=next((i for i,v in enumerate(weights) if v and v==bestq),None)
    else:index=next((i for i,v in enumerate(scores) if math.isfinite(v) and v==best),None)
    key=text=None
    if index is not None:key,text=recover_key(packet,tuple(rows[index]['plaintext']),result['replicate_stems'])
    return dict(arm=arm,tag=packet['tag'],selection='class-MAP; lexicographic exact tie',selected_key=key,selected_text=text,
        classes=len(rows),class_rows=[dict(plaintext=r['plaintext'],log2_weight=w if math.isfinite(w) else None,posterior=2**(w-z) if math.isfinite(w) else 0.,exact_A_weight=r['weight'] if arm=='A' else None) for r,w in zip(rows,scores)])

def grade(tag,arm):
    from verify349 import grade as physical_grade
    result=read(f'generated/solver/{arm}{tag}.output.json');ans=read(f'generated/evaluator/packet{tag}.answer.json')
    true=canon(x for b in ans['plaintext'] for x in b);found=next((r for r in result['class_rows'] if tuple(r['plaintext'])==true),None)
    w=found['log2_weight'] if found else None
    rank=None if w is None else 1+sum(r['log2_weight'] is not None and r['log2_weight']>w for r in result['class_rows'])
    if arm=='A' and found is not None:
        rank=1+sum(Q(r['exact_A_weight'])>Q(found['exact_A_weight']) for r in result['class_rows'])
    out=physical_grade(tag,result,f'{arm}{tag}')
    out.update(planted_rank=rank,planted_posterior=found['posterior'] if found else 0.,miss_cause=None if out['success'] else ('POSTERIOR' if found else 'DISCOVERY'),planted_class_discovered=found is not None)
    return out

def select(tag,oracle=False):
    clock(f'select{tag}_before');packet=read(f'generated/solver/packet{tag}.input.json');result=read(f'generated/solver/case{tag}.output.json');model=read('generated/language_model.json')
    for arm in ('A','B2'):save(f'generated/solver/{arm}{tag}.output.json',make_output(packet,result,arm,model))
    save(f'generated/solver/A_BALL{tag}.output.json',dict(selected_text=result['selected_text'],selected_key=result['selected_key']))
    seal(f'generated/solver/AB{tag}_SEAL',[ROOT/f'generated/solver/{a}{tag}.output.json' for a in ('A','B2')])
    if oracle:
        path=ROOT/f'generated/evaluator/packet{tag}.answer.json'
        omodel=train(json.loads(path.read_text())['plaintext']) if path.exists() else model
        save(f'generated/solver/O{tag}.output.json',make_output(packet,result,'O',omodel))
    clock(f'select{tag}_checkpoint')

def readability(tag,arms):
    model=read('generated/language_model.json');r=random.Random(448800000+tag-448000000)
    values={};details={}
    for arm in arms:
        row=read(f'generated/solver/{arm}{tag}.output.json');text=row['selected_text']
        if text is None:values[arm]=False;details[arm]=dict(complete=False);continue
        # Preserve order-0 composition of that complete book-class candidate.
        # Each shuffle resets at the same body boundaries. No random keys.
        flat=[x for b in text for x in b];n=len(flat);scores=[]
        for _ in range(200):
            shuffled=flat.copy();r.shuffle(shuffled);bodies=history().split(shuffled,list(map(len,text)))
            scores.append(anonymous_score(model,bodies,5)/n)
        scores.sort();pos=.99*199;lo=math.floor(pos);hi=math.ceil(pos);cut=scores[lo]+(scores[hi]-scores[lo])*(pos-lo)
        score=anonymous_score(model,text,5)/n;values[arm]=score>cut
        details[arm]=dict(complete=True,per_char_book_log2=score,shuffle_percentile99=cut,shuffles=200,baseline='Order0 shuffle of complete selected book-class text, pooled counts and same body lengths; six-name book score.')
    return dict(readable=values,details=details)

def gains(rows):
    pa=rows['A']['planted_posterior'];pb=rows['B2']['planted_posterior']
    return math.log2(pb/pa) if pa and pb else None

if __name__=='__main__':
    tag=int(sys.argv[2])
    try:os.nice(10)
    except PermissionError:pass
    if sys.argv[1]=='runA':run_A(tag)
    elif sys.argv[1]=='select':select(tag,'--oracle' in sys.argv)
