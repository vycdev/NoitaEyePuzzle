"""Implementation A: exact Fraction refinement and sequential containment decoder."""
from fractions import Fraction as F
import json, math
from pathlib import Path
from spec816 import cases, NAMES, CAP_BITS, CAP_DIGITS, CAP_LABELS

def pack(x): return [x.numerator,x.denominator]
def rename(c,name):
    return c if name=='identity' else (17*c+9)%83 if name=='affine17' else 82-c
def unrename(c,name):
    if not isinstance(c,int) or isinstance(c,bool) or not 0<=c<83: raise ValueError('range')
    return c if name=='identity' else ((c-9)*44)%83 if name=='affine17' else 82-c
def labels(ds,name='identity',previous=82):
    out=[]
    for d in ds:
        if not 0<=d<82: raise ValueError('digit')
        previous=d if d<previous else d+1
        out.append(rename(previous,name))
    return out,previous
def digits(cs,name='identity',previous=82):
    out=[]
    for named in cs:
        c=unrename(named,name)
        if c==previous: raise ValueError('double')
        out.append(c if c<previous else c-1)
        previous=c
    return out,previous
def radix(k,m):
    ds=[0]*m
    for i in range(m-1,-1,-1): k,ds[i]=divmod(k,82)
    if k: raise ValueError('overflow')
    return ds
def ceil(x): return -((-x.numerator)//x.denominator)
def common(lo,hi):
    ds=[]; x,y=lo,hi
    while True:
        left=(82*x).__floor__(); right=ceil(82*y)-1
        if left!=right: return ds
        ds.append(left)
        if len(ds)>CAP_DIGITS: raise ValueError('digit cap')
        x,y=82*x-left,82*y-left
def terminal(lo,hi):
    scale=1
    for m in range(CAP_DIGITS+1):
        k=ceil(lo*scale)
        if F(k+1,scale)<=hi: return radix(k,m),k,scale
        scale*=82
    raise ValueError('termination cap')
def interval(word,a):
    lo,hi=F(0),F(1)
    for s in word:
        if not isinstance(s,int) or isinstance(s,bool) or not 0<=s<a: raise ValueError('source')
        width=(hi-lo)/(a+1)
        lo,hi=lo+s*width,lo+(s+1)*width
    return lo,hi
def stream(source,a,name='identity',previous=82):
    lo,hi=F(0),F(1);emitted=[]
    for s in source:
        if type(s) is not int or not 0<=s<a:raise ValueError('source')
        width=(hi-lo)/(a+1);lo,hi=lo+s*width,lo+(s+1)*width
        now=common(lo,hi)
        if now[:len(emitted)]!=emitted:raise ValueError('causal prefix')
        for d in now[len(emitted):]:
            out,previous=labels([d],name,previous)
            yield out[0]
        emitted=now
    width=(hi-lo)/(a+1);lo=lo+a*width
    final,_,_=terminal(lo,hi)
    if final[:len(emitted)]!=emitted:raise ValueError('EOF prefix')
    for d in final[len(emitted):]:
        out,previous=labels([d],name,previous)
        yield out[0]
def encode(word,a,name='identity',previous=82):
    cs=list(stream(iter(word),a,name,previous))
    ds,p=digits(cs,name,previous)
    return cs,ds,p
def decode_one(cs,a,name='identity',previous=82):
    lo,hi=F(0),F(1); k=0; scale=1; word=[]; ds=[]
    for count,named in enumerate(cs,1):
        part,previous=digits([named],name,previous)
        d=part[0]; ds.append(d); k=82*k+d; scale*=82
        low,high=F(k,scale),F(k+1,scale)
        while True:
            width=(hi-lo)/(a+1)
            s=((low-lo)/width).__floor__()
            if not 0<=s<=a or high>lo+(s+1)*width: break
            lo,hi=lo+s*width,lo+(s+1)*width
            if s==a:
                canon,_,_=terminal(lo,hi)
                if canon!=ds: raise ValueError('noncanonical')
                return word,count,previous
            word.append(s)
            if len(word)>128: raise ValueError('source cap')
    raise ValueError('incomplete')
def decode(cs,a,name='identity',previous=82):
    w,n,p=decode_one(cs,a,name,previous)
    if n!=len(cs): raise ValueError('trailing')
    return w,p
def row(ident,a,word,name):
    lo,hi=F(0),F(1); trace=[]; emitted=[]; bitmax=1
    for j in range(len(word)+1):
        now=common(lo,hi)
        if now[:len(emitted)]!=emitted: raise ValueError('causal prefix')
        emitted=now
        trace.append({'n':j,'interval':[pack(lo),pack(hi)],'digits':now,
                      'labels':labels(now,name)[0]})
        bitmax=max(bitmax,*(abs(v).bit_length() for f in (lo,hi) for v in pack(f)))
        if j<len(word):
            width=(hi-lo)/(a+1); s=word[j]
            lo,hi=lo+s*width,lo+(s+1)*width
    width=(hi-lo)/(a+1); lo,hi=lo+a*width,hi
    ds,k,scale=terminal(lo,hi)
    if ds[:len(emitted)]!=emitted: raise ValueError('EOF prefix')
    cs,p=labels(ds,name)
    if encode(word,a,name)[0]!=cs:raise ValueError('stream replay')
    decoded,dp=decode(cs,a,name)
    if decoded!=word or dp!=p or encode(decoded,a,name)[0]!=cs: raise ValueError('replay')
    cyl=[F(k,scale),F(k+1,scale)]
    bitmax=max(bitmax,scale.bit_length(),*(abs(v).bit_length() for f in (lo,hi,*cyl) for v in pack(f)))
    if bitmax>CAP_BITS: raise ValueError('precision cap')
    return {'id':ident,'a':a,'name':name,'word':list(word),'source_n':len(word),
            'eof_present':True,'status':'EXACT','trace':trace,
            'leaf':[pack(lo),pack(hi)],'digits':ds,'labels':cs,'length':len(cs),
            'cylinder':{'k':k,'m':len(ds),'interval':[pack(f) for f in cyl]},
            'decoded':decoded,'final_previous':rename(p,name),
            'precision_bits':bitmax}

def boundary_vectors():
    lo,hi=F(1,82),F(2,82); eps=F(1,82**3)
    def contained(l,h): return l<=lo and hi<=h
    return {'exact_cylinder_included':contained(lo,hi),
            'cross_lower_rejected':not contained(lo+eps,hi),
            'cross_upper_rejected':not contained(lo,hi-eps),
            'left_point_included':lo<=lo<hi,
            'upper_point_excluded':not(lo<=hi<hi),
            'one_excluded':not(F(0)<=F(1)<F(1)),
            'leading_zero_digits':radix(19,2)}
def concatenate_checks():
    words=[[],[0],[0]*5,[1,0,1],[]]
    reset=[];carry=[];p=82
    for w in words:
        reset.extend(encode(w,2)[0]); cs,_,p=encode(w,2,previous=p);carry.extend(cs)
    decoded=[];offset=0;p=82
    while offset<len(carry):
        w,n,p=decode_one(carry[offset:],2,previous=p)
        decoded.append(w);offset+=n
    if decoded!=words: raise ValueError('concat')
    # Explicit boundary-double witness: two empty reset bodies each emit55.
    ee=encode([],2)[0]*2
    return {'words':words,'reset_labels':reset,'carry_labels':carry,
            'decoded':decoded,'carry_no_doubles':all(x!=y for x,y in zip(carry,carry[1:])),
            'reset_double_witness':ee,'reset_has_boundary_double':ee[0]==ee[1]}
def copied_witness():
    return {'a':2,'block':[0],'histories':[[],[0,0,0,0]],
            'before':[common(*interval([],2)),common(*interval([0]*4,2))],
            'after':[common(*interval([0],2)),common(*interval([0]*5,2))],
            'new_digits':[[],[0]],'automatic_transport':False}
def catalogue():
    rows=[row(ident,a,w,name) for ident,a,w in cases() for name in NAMES]
    total=sum(r['length'] for r in rows)
    if total>CAP_LABELS: raise ValueError('label cap')
    return {'schema':'interval816-v1','rows':rows,'boundaries':boundary_vectors(),
            'concatenation':concatenate_checks(),'copied_block':copied_witness()}
def summarize(cat):
    rows=cat['rows']; groups={}; collisions=[];prefixes=[]; comparisons=0
    for r in rows: groups.setdefault((r['a'],r['name']),[]).append(r)
    for group in groups.values():
        for i,r in enumerate(group):
            for s in group[i+1:]:
                comparisons+=1; x,y=r['labels'],s['labels']
                if x==y: collisions.append([r['id'],s['id'],r['name']])
                elif x[:len(y)]==y or y[:len(x)]==x: prefixes.append([r['id'],s['id'],r['name']])
    by={}
    for a in (2,3,27,30):
        group=[r for r in rows if r['a']==a and r['name']=='identity']
        lengths=[r['length'] for r in group]; hist={}
        for m in lengths: hist[str(m)]=hist.get(str(m),0)+1
        # Exact histogram of integer power ratios for overhead; no floating-point science.
        overhead={}
        for r in group:
            key=f"{82**r['length']}/{(a+1)**(r['source_n']+1)}"
            overhead[key]=overhead.get(key,0)+1
        by[str(a)]={'words':len(group),'source_symbols':sum(r['source_n'] for r in group),
                    'labels':sum(lengths),'min_length':min(lengths),'max_length':max(lengths),
                    'length_histogram':hist,'max_precision_bits':max(r['precision_bits'] for r in group),
                    'post_EOF_digits':sum(r['length']-len(r['trace'][-1]['digits']) for r in group),
                    'source_to_EOF_power_ratios':overhead}
    if collisions or prefixes or len(rows)!=2721: raise ValueError('catalogue obligations')
    return {'schema':'interval816-decision-v1','decision':'ENCODER_COMPLETE','rows':len(rows),
            'words':907,'label_total':sum(r['length'] for r in rows),
            'source_prefix_records':sum(len(r['trace']) for r in rows),
            'pair_comparisons':comparisons,'collisions':collisions,'proper_prefix_relations':prefixes,
            'by_alphabet':by,'all_exact':all(r['status']=='EXACT' for r in rows),
            'max_precision_bits':max(r['precision_bits'] for r in rows)}
def render(dec):
    return ('# Interval816 machine report\n\nDecision: '+dec['decision']+
            '\nWords: '+str(dec['words'])+'\nRows: '+str(dec['rows'])+
            '\nLabels: '+str(dec['label_total'])+'\nPair comparisons: '+str(dec['pair_comparisons'])+
            '\nCollisions: '+str(len(dec['collisions']))+
            '\nProper prefixes: '+str(len(dec['proper_prefix_relations']))+'\n')
def dump(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n'
def write_all(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    cat=catalogue();dec=summarize(cat)
    (directory/'CATALOGUE.json').write_text(dump(cat))
    (directory/'DECISION.json').write_text(dump(dec))
    (directory/'REPORT.md').write_text(render(dec))
    print(dump({'rows':dec['rows'],'labels':dec['label_total'],'max_bits':dec['max_precision_bits']}),flush=True)
if __name__=='__main__':
    import sys
    write_all(sys.argv[1])
