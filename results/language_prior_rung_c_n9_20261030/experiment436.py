"""Synthetic book plants, frozen catalogue rescoring, seals and post-seal grading."""
import argparse, itertools, json, math, os, random, signal, subprocess, sys, time
from fractions import Fraction as Q
import numpy as np
from common import ROOT,REPO,save,clock,digest,history,canon
from language436 import train,anonymous_score,entropy
from solver270 import legal,physical,aligned_distance
from solver349 import recover_key
from pool349 import neighborhoods

def eq_cribs(text,p):
    z=0
    for i in range(9):
        for j in range(i+1,9):
            if text[i][:p['prefix'][z]]!=text[j][:p['prefix'][z]]:return False
            z+=1
    return True

def stream(r,book,count):
    start=r.randrange(len(book)-count+1)
    return book[start:start+count],start

def generate(tag):
    old=history().old;p=history().parameters(9,4);r=random.Random(tag)
    books=json.loads((ROOT/'SOURCE_DESIGN.json').read_text())['books'];row=r.choice(books)
    book=json.loads((ROOT/f'generated/evaluator/book{row["book"]}.json').read_text())['tokens']
    key=old.make_key(p,r);from source_bounds import openings
    opens=openings(p)
    for attempt in range(10000):
        base,start=stream(r,book,max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,g,children in p['forks']:
            vals=r.sample(range(p['a']),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v
        for b in range(9):
            for t in range(opens[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(p['a']-1);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']);motif,mi=stream(r,book,m);copies=[]
        for b,offset in zip((1,2),p['motif_offsets']):
            at=r.randint(opens[b]+1,len(text[b])-m-offset)
            for s in (at,at+offset):text[b][s:s+m]=motif;copies.append([b,s])
        be=[]
        for t,g,children in p['forks']:
            child=r.randrange(len(children));tokens,ti=stream(r,book,p['block_length'])
            for b in children[child]:text[b][t+1:t+1+len(tokens)]=tokens
            be.append(dict(fork=t,child=child,tokens=tokens,window=ti))
        if old.tree(text)==p['prefix']:break
    else:raise RuntimeError('source rejection cap')
    # Preserve mapped symbol names for evaluation; search itself uses anonymous classes.
    ct=old.encode(key,text);assert old.decode(key,ct)==text and legal(key) and physical(key,text)==ct
    from source_probability import probability
    source=probability(p,text);assert source>0
    packet=dict(tag=tag,params=p,ciphertext=ct)
    answer=dict(key=key,plaintext=text,book=row['book'],base_window=start,motif_window=mi,copies=copies,BE=be,attempts=attempt+1,v4_source=str(source))
    save(f'generated/solver/packet{tag}.input.json',packet);save(f'generated/evaluator/packet{tag}.answer.json',answer)
    save(f'generated/evaluator/oracle{tag}.json',train(text))

def generate_null(tag,parent):
    r=random.Random(tag);packet=json.loads((ROOT/f'generated/solver/packet{parent}.input.json').read_text());ct=[];n=packet['params']['n']
    for body in packet['ciphertext']:
        out=body[:7]
        for _ in body[7:]:
            v=r.randrange(n-1);out.append(v+(v>=out[-1]))
        ct.append(out)
    save(f'generated/solver/packet{tag}.input.json',dict(tag=tag,params=packet['params'],ciphertext=ct))

def seal(name,paths):
    save(name+'.json',dict(files={str(p.relative_to(ROOT)):digest(p) for p in paths},checkpoint=clock(name)))

def run_A(tag,seed):
    stem=f'case{tag}';clock(stem+'_before');before=time.monotonic()
    cmd=[sys.executable,'-B',str(ROOT/'solver349.py'),f'generated/solver/packet{tag}.input.json',stem,'--cap','60','--seed',str(seed)]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:out,err=child.communicate(timeout=420)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM);out,err=child.communicate(timeout=5)
        save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=[],selected_text=None,selected_key=None,accepted=False,stats={},replicate_stems=[],seconds=time.monotonic()-before,return_status='WHOLE_CASE_TIMEOUT'))
        return
    if child.returncode:raise RuntimeError(err)
    save(f'generated/solver/{stem}.log.json',dict(command=cmd,stdout=out,stderr=err))

def logfraction(x):
    x=Q(x)
    return math.log2(x.numerator)-math.log2(x.denominator) if x else -math.inf

def rescore(packet,result,model,order,label):
    p=packet['params'];oracle=history();rows=result['classes'];texts=[tuple(row['plaintext']) for row in rows]
    logweights=[];sources=[];removed=0
    for row,t in zip(rows,texts):
        bodies=oracle.split(t,p['lengths']);ok=eq_cribs(bodies,p)
        if not ok:removed+=1
        score=anonymous_score(model,bodies,order) if ok else -math.inf
        sources.append(score);logweights.append(logfraction(row['class_mass'])+score)
    finite=[x for x in logweights if math.isfinite(x)]
    selected=None;posteriors=[];key=None;text=None
    if finite:
        top=max(finite);weights=np.asarray([2**(x-top) if math.isfinite(x) else 0. for x in logweights])
        posteriors=(weights/weights.sum()).tolist()
        near=neighborhoods(texts,p['a'],sum(p['lengths'])//50)
        balls=near@weights;best=max(float(v) for i,v in enumerate(balls) if weights[i]>0);index=next(i for i,v in enumerate(balls) if v==best and weights[i]>0)
        selected=texts[index];key,text=recover_key(packet,selected,result['replicate_stems'])
        assert legal(key) and physical(key,text)==packet['ciphertext']
    output=dict(arm=label,tag=packet['tag'],selected_text=text,selected_key=key,classes=len(rows),crib_classes_removed=removed,
        entropy_bits=entropy(logweights),selected_language_log2=anonymous_score(model,text,order) if text else None,
        class_rows=[dict(plaintext=t,log2_weight=w if math.isfinite(w) else None,language_log2=s if math.isfinite(s) else None,posterior=posteriors[i] if posteriors else 0.) for i,(t,w,s) in enumerate(zip(texts,logweights,sources))])
    return output

def baseline_output(packet,result,model,order):
    rows=result['classes'];ws=[logfraction(r['weight']) for r in rows]
    finite=[x for x in ws if math.isfinite(x)];z=max(finite) if finite else 0
    weights=[2**(x-z) if math.isfinite(x) else 0. for x in ws];s=sum(weights)
    return dict(arm='A',tag=packet['tag'],selected_text=result['selected_text'],selected_key=result['selected_key'],classes=len(rows),
        entropy_bits=entropy(ws),selected_language_log2=anonymous_score(model,result['selected_text'],order) if result['selected_text'] else None,
        class_rows=[dict(plaintext=r['plaintext'],log2_weight=w if math.isfinite(w) else None,posterior=v/s if s else 0.) for r,w,v in zip(rows,ws,weights)])

def random_key_readability(packet,outputs,model,order):
    old=history().old;r=random.Random(436400000+packet['tag']);scores=[];valid=0
    for _ in range(200):
        key=old.make_key(packet['params'],r);text=old.decode(key,packet['ciphertext'])
        score=anonymous_score(model,text,order) if text is not None else -math.inf
        valid+=text is not None;scores.append(score)
    # numpy percentile with infinities gives NaN; linear interpolation explicitly.
    scores.sort();pos=.99*(len(scores)-1);lo=math.floor(pos);hi=math.ceil(pos)
    cutoff=scores[lo] if scores[lo]==scores[hi] or not math.isfinite(scores[lo]) else scores[lo]+(scores[hi]-scores[lo])*(pos-lo)
    assert not math.isnan(cutoff)
    return dict(random_keys=200,complete_decrypts=valid,threshold_log2=cutoff if math.isfinite(cutoff) else '-Infinity',
        readable={arm:row['selected_language_log2'] is not None and row['selected_language_log2']>cutoff for arm,row in outputs.items()},
        interpretation='Incomplete random-key decryption scores -Infinity; a finite selected score exceeds an all-incomplete cutoff. This is the requested rule, not a calibrated natural-language classifier.')

def selected_outputs(tag,oracle_control=False):
    clock(f'rescore{tag}_before');packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())
    result=json.loads((ROOT/f'generated/solver/case{tag}.output.json').read_text())
    model=json.loads((ROOT/'generated/language_model.json').read_text());order=json.loads((ROOT/'LM_ENTROPY.json').read_text())['best_order']
    outputs={'A':baseline_output(packet,result,model,order),'B':rescore(packet,result,model,order,'B')}
    for arm,row in outputs.items():save(f'generated/solver/{arm}{tag}.output.json',row)
    # Seal input-only outputs before the oracle control receives plant n-grams.
    seal(f'generated/solver/AB{tag}_SEAL',[ROOT/f'generated/solver/{a}{tag}.output.json' for a in outputs])
    if oracle_control:
        opath=ROOT/f'generated/evaluator/oracle{tag}.json'
        omodel=json.loads(opath.read_text()) if opath.exists() else model
        outputs['O']=rescore(packet,result,omodel,order,'O')
        # Readability is always evaluated with the heldout book model, including O.
        ot=outputs['O']['selected_text'];outputs['O']['selected_language_log2']=anonymous_score(model,ot,order) if ot else None
        save(f'generated/solver/O{tag}.output.json',outputs['O'])
    readability=random_key_readability(packet,outputs,model,order)
    save(f'generated/solver/readability{tag}.json',readability)
    clock(f'rescore{tag}_checkpoint')

def grade_arm(tag,arm):
    from verify349 import grade
    row=json.loads((ROOT/f'generated/solver/{arm}{tag}.output.json').read_text())
    answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
    true=canon(x for body in answer['plaintext'] for x in body)
    index=next((i for i,r in enumerate(row['class_rows']) if tuple(r['plaintext'])==true),None)
    if index is None:rank=None;probability=0.;cause='DISCOVERY'
    else:
        target=row['class_rows'][index];w=target['log2_weight']
        rank=1+sum(r['log2_weight'] is not None and (w is None or r['log2_weight']>w) for r in row['class_rows']) if w is not None else None
        probability=target['posterior'];cause='POSTERIOR'
    out=grade(tag,row,f'{arm}{tag}')
    out.update(arm=arm,planted_rank=rank,planted_posterior=probability,planted_class_discovered=index is not None,miss_cause=None if out['success'] else cause,
        selected_exact_class=row['selected_text'] is not None and canon(x for b in row['selected_text'] for x in b)==true,entropy_bits=row['entropy_bits'],classes=row['classes'],crib_classes_removed=row.get('crib_classes_removed'))
    return out

def verdict(prior_gain=True,oracle_pass=True,devA=None,devB=None,rung=None):
    if not prior_gain:return 'NO_PRIOR_GAIN'
    if not oracle_pass:return 'ORACLE_CANNOT_SEPARATE'
    if devB>=7 and devB>devA:return 'RUNG_C PASS' if rung is True else 'DEV_ONLY'
    if devB>devA:return 'PRIOR_HELPS_PARTIAL'
    return 'NO_GAIN'

def rehearse():
    from report436 import render
    assert verdict(False)=='NO_PRIOR_GAIN'
    assert verdict(oracle_pass=False)=='ORACLE_CANNOT_SEPARATE'
    assert verdict(devA=4,devB=6)=='PRIOR_HELPS_PARTIAL'
    assert verdict(devA=6,devB=6)=='NO_GAIN'
    assert verdict(devA=6,devB=7)=='DEV_ONLY'
    assert verdict(devA=6,devB=7,rung=True)=='RUNG_C PASS'
    assert verdict(devA=6,devB=7,rung=False)=='DEV_ONLY'
    p=history().parameters(9,4);example=[[0]*n for n in p['lengths']]
    assert eq_cribs(example,p);example[1][0]=1;assert not eq_cribs(example,p)
    assert entropy([0.,0.])==1. and entropy([]) is None
    # Exercise missing, posterior, exact and98% certificate report fields using a
    # self-generated control, independently of all pilot/development tags.
    generate(436000010)
    ans=json.loads((ROOT/'generated/evaluator/packet436000010.answer.json').read_text())
    from verify349 import grade
    good=grade(436000010,dict(selected_text=ans['plaintext'],selected_key=ans['key']),'rehearsal436')
    assert good['success'] and good['accuracy']==1
    missing=grade(436000010,dict(selected_text=None,selected_key=None),'missing436');assert not missing['success']
    hist=json.loads((ROOT/'generated/solver/historical_replay436.output.json').read_text())
    hp=json.loads((ROOT/'generated/solver/historical_packet349200000.input.json').read_text())
    controltag=436000011;save(f'generated/solver/packet{controltag}.input.json',{**hp,'tag':controltag})
    save(f'generated/evaluator/packet{controltag}.answer.json',dict(key=hist['selected_key'],plaintext=hist['selected_text']))
    target=tuple(x for b in hist['selected_text'] for x in b)
    near=next(tuple(r['plaintext']) for r in hist['classes'] if 0<aligned_distance(target,r['plaintext'],3)<=9)
    far=next(tuple(r['plaintext']) for r in hist['classes'] if aligned_distance(target,r['plaintext'],3)>9)
    nk,nt=recover_key(hp,near,hist['replicate_stems']);fk,ft=recover_key(hp,far,hist['replicate_stems'])
    ngrade=grade(controltag,dict(selected_text=nt,selected_key=nk),'residual436')
    fgrade=grade(controltag,dict(selected_text=ft,selected_key=fk),'below98436')
    assert ngrade['success'] and ngrade['distance']>0 and ngrade['residual_equivalence_certified']
    assert not fgrade['success'] and fgrade['exact_reencryption']
    rendered=[]
    for name in ['NO_PRIOR_GAIN','ORACLE_CANNOT_SEPARATE','PRIOR_HELPS_PARTIAL','NO_GAIN','DEV_ONLY','RUNG_C PASS']:
        text=render(dict(verdict=name,pilot={'status':'REHEARSAL'},development={'status':'REHEARSAL','rows':[]},rung={'status':'REHEARSAL'},lm={'best_bits_per_character':1.,'v4_bits_per_character':1.584962500721156,'orders':{'1':1.2,'5':1.}},forecast={}))
        assert name in text and 'REHEARSAL' in text
        rendered.append(dict(verdict=name,report_sha256=__import__('hashlib').sha256(text.encode()).hexdigest()))
    save('REHEARSAL.json',dict(status='PASS',verdict_branches=7,crib_positive_negative=True,physical_exact_and_missing=True,entropy_empty_and_binary=True,
        report_branches=rendered,control_tag=436000010,residual98=ngrade,legal_below98=fgrade,checkpoint=clock('rehearsal_checkpoint')))

def freeze():
    assert json.loads((ROOT/'PRECHECK.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'LM_ENTROPY.json').read_text())['precheck']=='PASS'
    rehearse()
    files=['common.py','solver270.py','solver_single349.py','solver349.py','pool349.py','prior270.py','search349.cpp','V4_PROTOCOL.json','verify349.py','language436.py','stage0436.py','experiment436.py','campaign436.py','report436.py','SOURCE_DESIGN.json','LM_ENTROPY.json','FRAMING.json','generated/search349','generated/language_model.json']
    protocol=dict(arms=dict(A='Unchanged349 sequential min2/max4 x60s,420s whole-case. Exact Fraction98%ball selection and .8 bootstrap stop.',
        B='Same pooled discovered catalogue at A stopping point; replace v4 source likelihood by pooled book order5 Markov likelihood, summed over6 global namings, multiply by unchanged estimated conditional key-class mass. Hard equality cribs t<LCP; no oracle plaintext or key used.',
        C='OMITTED: isolate rescoring question; no search tuning or guided-search arm. Discovery misses remain explicit.',
        O='Control only: same B calculation with add1/2 order5 n-grams trained on that plant. Null uses ordinary book model because it has no plant. A/B outputs sealed before O reads the oracle model.'),
        numerical='B/O log2 scores and ball sums Float64; lexicographic exact-equality tie rule. All are posteriors restricted to discovered classes, never complete N9 posterior.',
        pilot=[436100000,436100001,436100002],development=list(range(436200000,436200008)),rung=list(range(436300000,436300008)),
        solver_seed='436500000 + (tag-436000000); native uses10*seed+rep per frozen349',
        null='349 law: preserve first7 ciphertext cells; every later cell uniform among N-1 labels excluding predecessor; no redraw.',
        readability='Same ciphertext,200 independent legal TC keys from fixed436400000+tag seed; complete decrypt scored by heldout book model, incomplete=-Infinity. Selected decrypt must have finite score strictly greater than linear99th-percentile. No selected key=>not readable.',
        success='349 globally aligned >=98% chars; selected and planted legal keys independently reencrypt entire packet exactly. Both full witnesses plus residual coordinates certify ciphertext equivalence.',
        power='O exact planted class selected OR planted class rank improves by>=10 versusA in>=1/2 plants; null readable in no A/B/O arm.',
        forecast='Before stage3, doubled maximum pilot case seconds * (8 development+8 possible rung) must fit with1800seconds reserve. Otherwise max development count>=4 that fits doubled pilot cost; labelSHORTENED. No fresh rung unless full8 development has B>=7 and strictly beatsA.',
        misses='DISCOVERY if exact planted class absent from catalogue; otherwise POSTERIOR for B failures, with separate98%ball success indicator.',
        verdicts=['RUNG_C PASS','DEV_ONLY','PRIOR_HELPS_PARTIAL','NO_GAIN','ORACLE_CANNOT_SEPARATE','NO_PRIOR_GAIN'],
        actual_eye_run=False,owner_gate_credit=0,workers=1,checkpoint=clock('protocol_before_pilot'))
    save('PROTOCOL.json',protocol);files+=['PROTOCOL.json','REHEARSAL.json']
    save('FREEZE.json',dict(files={f:digest(ROOT/f) for f in files},historical_freeze=digest(REPO/'results/ciphertext_only_n9_v4_20261030/V4_FREEZE.json'),checkpoint=clock('freeze_before_fresh_generation')))

def assert_freeze():
    for path,h in json.loads((ROOT/'FREEZE.json').read_text())['files'].items():assert digest(ROOT/path)==h,path

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['freeze','runA','rescore']);ap.add_argument('--tag',type=int);ap.add_argument('--oracle',action='store_true');args=ap.parse_args()
    try:os.nice(10)
    except PermissionError:pass
    if args.command=='freeze':freeze()
    elif args.command=='runA':run_A(args.tag,436500000+args.tag-436000000)
    else:selected_outputs(args.tag,args.oracle)
