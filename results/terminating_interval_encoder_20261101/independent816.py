"""Implementation B. Integer q-adic intervals; no Fraction and no A imports."""
import json
from math import gcd
from pathlib import Path
from spec816 import cases, NAMES, CAP_BITS, CAP_DIGITS, CAP_LABELS

def rat(n,d):
    g=gcd(n,d);return [n//g,d//g]
def pair(t,D): return [rat(t,D),rat(t+1,D)]
def permutation(c,name):
    if name=='identity': return c
    if name=='reverse': return 82-c
    return (9+17*c)%83
def out_digits(k,m):
    return [(k//(82**j))%82 for j in reversed(range(m))]
def source_cell(word,a):
    t=0;D=1
    for s in word:
        if type(s) is not int or s not in range(a): raise ValueError('source')
        t=t*(a+1)+s;D*=a+1
    return t,D
def prefix_digits(t,D):
    best=[];N=1
    for m in range(1,CAP_DIGITS+2):
        N*=82
        left=t*N//D;right=((t+1)*N-1)//D
        if left!=right: return best
        best=out_digits(left,m)
    raise ValueError('prefix cap')
def choose(t,D):
    N=1
    for m in range(CAP_DIGITS+1):
        k=(t*N+D-1)//D
        if (k+1)*D<=(t+1)*N:
            return out_digits(k,m),k,N
        N*=82
    raise ValueError('termination cap')
def emit(ds,name='identity',previous=82):
    named=[]
    for d in ds:
        # Explicit ordered allowed list, independent of A's branch formula.
        allowed=[c for c in range(83) if c!=previous]
        previous=allowed[d];named.append(permutation(previous,name))
    return named,previous
def recover(named,name='identity',previous=82):
    inverse={permutation(c,name):c for c in range(83)};ds=[]
    for label in named:
        if type(label) is not int or label not in inverse: raise ValueError('range')
        physical=inverse[label]
        allowed=[c for c in range(83) if c!=previous]
        if physical not in allowed: raise ValueError('double')
        ds.append(allowed.index(physical));previous=physical
    return ds,previous
def stream(source,a,name='identity',previous=82):
    t=0;D=1;sent=0
    for s in source:
        if type(s) is not int or s not in range(a):raise ValueError('source')
        t=t*(a+1)+s;D*=a+1
        determined=prefix_digits(t,D)
        for d in determined[sent:]:
            mapped,previous=emit([d],name,previous);yield mapped[0]
        sent=len(determined)
    t=t*(a+1)+a;D*=a+1
    final=choose(t,D)[0]
    for d in final[sent:]:
        mapped,previous=emit([d],name,previous);yield mapped[0]
def encode(word,a,name='identity',previous=82):
    cs=list(stream(iter(word),a,name,previous));ds,p=recover(cs,name,previous)
    return cs,ds,p
def decode_one(cs,a,name='identity',previous=82):
    t=0;D=1;k=0;N=1;word=[];received=[];q=a+1
    for count,c in enumerate(cs,1):
        one,previous=recover([c],name,previous)
        received+=one;k=82*k+one[0];N*=82
        while True:
            s=(k*D*q)//N-q*t
            if s<0 or s>=q or (k+1)*D*q>(q*t+s+1)*N: break
            t=q*t+s;D*=q
            if s==a:
                if choose(t,D)[0]!=received: raise ValueError('noncanonical')
                return word,count,previous
            word.append(s)
            if len(word)>128: raise ValueError('source cap')
    raise ValueError('incomplete')
def decode(cs,a,name='identity',previous=82):
    w,count,p=decode_one(cs,a,name,previous)
    if count!=len(cs): raise ValueError('trailing')
    return w,p
def row(ident,a,word,name):
    trace=[];t=0;D=1;maxbits=1
    for j in range(len(word)+1):
        ds=prefix_digits(t,D);cell=pair(t,D)
        trace.append({'n':j,'interval':cell,'digits':ds,'labels':emit(ds,name)[0]})
        maxbits=max([maxbits]+[abs(x).bit_length() for edge in cell for x in edge])
        if j<len(word):t=t*(a+1)+word[j];D*=a+1
    t=t*(a+1)+a;D*=a+1
    ds,k,N=choose(t,D);cs,p=emit(ds,name)
    if encode(word,a,name)[0]!=cs:raise ValueError('stream replay')
    decoded,end=decode(cs,a,name)
    if decoded!=word or end!=p or encode(decoded,a,name)[0]!=cs: raise ValueError('replay')
    leaf=pair(t,D);cyl=pair(k,N)
    maxbits=max([maxbits,N.bit_length()]+[abs(x).bit_length() for edge in leaf+cyl for x in edge])
    if maxbits>CAP_BITS: raise ValueError('precision cap')
    if ds[:len(trace[-1]['digits'])]!=trace[-1]['digits']: raise ValueError('stream')
    return {'id':ident,'a':a,'name':name,'word':list(word),'source_n':len(word),
            'eof_present':True,'status':'EXACT','trace':trace,'leaf':leaf,
            'digits':ds,'labels':cs,'length':len(cs),'cylinder':{'k':k,'m':len(ds),'interval':cyl},
            'decoded':decoded,'final_previous':permutation(p,name),'precision_bits':maxbits}
def boundary_vectors():
    # Cross multiplication, explicitly retaining closed lower / open upper points.
    def inclusion(ln,ld,un,ud):
        return ln*82<=ld and 2*ud<=un*82
    return {'exact_cylinder_included':inclusion(1,82,2,82),
            'cross_lower_rejected':not inclusion(82**2+1,82**3,2,82),
            'cross_upper_rejected':not inclusion(1,82,2*82**2-1,82**3),
            'left_point_included':1*82>=1*82 and 1*82<2*82,
            'upper_point_excluded':not(2*82>=1*82 and 2*82<2*82),
            'one_excluded':not(0<=1 and 1<1),'leading_zero_digits':out_digits(19,2)}
def concatenate_checks():
    words=[[],[0],[0]*5,[1,0,1],[]];reset=[];carry=[];previous=82
    for w in words:
        reset+=encode(w,2)[0]
        packet,_,previous=encode(w,2,previous=previous);carry+=packet
    decoded=[];cursor=0;previous=82
    while cursor!=len(carry):
        w,size,previous=decode_one(carry[cursor:],2,previous=previous)
        decoded.append(w);cursor+=size
    if decoded!=words: raise ValueError('concat')
    witness=encode([],2)[0]+encode([],2)[0]
    return {'words':words,'reset_labels':reset,'carry_labels':carry,'decoded':decoded,
            'carry_no_doubles':all(carry[i]!=carry[i-1] for i in range(1,len(carry))),
            'reset_double_witness':witness,'reset_has_boundary_double':witness[0]==witness[1]}
def copied_witness():
    seq=[[],[0]*4];before=[];after=[]
    for h in seq:
        before.append(prefix_digits(*source_cell(h,2)))
        after.append(prefix_digits(*source_cell(h+[0],2)))
    return {'a':2,'block':[0],'histories':seq,'before':before,'after':after,
            'new_digits':[after[i][len(before[i]):] for i in range(2)],'automatic_transport':False}
def catalogue():
    result={'schema':'interval816-v1','rows':[], 'boundaries':boundary_vectors(),
            'concatenation':concatenate_checks(),'copied_block':copied_witness()}
    for ident,a,w in cases():
        for name in NAMES:result['rows'].append(row(ident,a,w,name))
    if sum(len(r['labels']) for r in result['rows'])>CAP_LABELS: raise ValueError('label cap')
    return result
def summarize(cat):
    data=cat['rows'];buckets={};collisions=[];prefixes=[];comparisons=0
    for r in data:buckets.setdefault((r['a'],r['name']),[]).append(r)
    for rs in buckets.values():
        for i in range(len(rs)):
            for j in range(i+1,len(rs)):
                comparisons+=1;r,s=rs[i],rs[j];x,y=r['labels'],s['labels']
                if x==y:collisions.append([r['id'],s['id'],r['name']])
                elif all(x[k]==y[k] for k in range(min(len(x),len(y)))):
                    prefixes.append([r['id'],s['id'],r['name']])
    by={}
    for a in (2,3,27,30):
        rs=buckets[(a,'identity')];hist={};overhead={}
        for r in rs:
            m=r['length'];hist[str(m)]=hist.get(str(m),0)+1
            text=str(82**m)+'/'+str((a+1)**(r['source_n']+1))
            overhead[text]=overhead.get(text,0)+1
        by[str(a)]={'words':len(rs),'source_symbols':sum(len(r['word']) for r in rs),
                    'labels':sum(len(r['labels']) for r in rs),
                    'min_length':min(len(r['labels']) for r in rs),
                    'max_length':max(len(r['labels']) for r in rs),
                    'length_histogram':hist,'max_precision_bits':max(r['precision_bits'] for r in rs),
                    'post_EOF_digits':sum(len(r['digits'])-len(r['trace'][-1]['digits']) for r in rs),
                    'source_to_EOF_power_ratios':overhead}
    if collisions or prefixes or len(data)!=2721: raise ValueError('catalogue obligations')
    return {'schema':'interval816-decision-v1','decision':'ENCODER_COMPLETE','rows':len(data),
            'words':907,'label_total':sum(len(r['labels']) for r in data),
            'source_prefix_records':sum(len(r['trace']) for r in data),
            'pair_comparisons':comparisons,'collisions':collisions,'proper_prefix_relations':prefixes,
            'by_alphabet':by,'all_exact':all(r['status']=='EXACT' for r in data),
            'max_precision_bits':max(r['precision_bits'] for r in data)}
def render(dec):
    lines=['# Interval816 machine report','','Decision: '+dec['decision'],
           'Words: '+str(dec['words']),'Rows: '+str(dec['rows']),
           'Labels: '+str(dec['label_total']),'Pair comparisons: '+str(dec['pair_comparisons']),
           'Collisions: '+str(len(dec['collisions'])),
           'Proper prefixes: '+str(len(dec['proper_prefix_relations']))]
    return '\n'.join(lines)+'\n'
def dump(obj):return json.dumps(obj,separators=(',',':'),sort_keys=True)+'\n'
def write_all(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    cat=catalogue();dec=summarize(cat)
    for name,text in (('CATALOGUE.json',dump(cat)),('DECISION.json',dump(dec)),('REPORT.md',render(dec))):
        (directory/name).write_text(text)
    print(dump({'rows':dec['rows'],'labels':dec['label_total'],'max_bits':dec['max_precision_bits']}),flush=True)

# This validator reconstructs the frozen fixture from its ID, not mutable source metadata.
def assess(packet):
    official={ident:(a,w) for ident,a,w in cases()};errors=[]
    if packet.get('status')!='EXACT':errors.append('not-exact')
    if packet.get('expected_count')!=1 or packet.get('present_count')!=1:errors.append('count')
    r=packet.get('record')
    if not isinstance(r,dict):errors.append('missing-record')
    elif r.get('id') not in official or r.get('name') not in NAMES:errors.append('recipe')
    else:
        a,w=official[r['id']];expected=row(r['id'],a,w,r['name'])
        errors.extend('record:'+key for key in sorted(set(r)|set(expected)) if r.get(key)!=expected.get(key))
        # Also exercise supplied-output decoding, independently of object equality.
        try:
            actual,_=decode(r['labels'],a,r['name'])
            if actual!=w:errors.append('decoded-source')
        except (ValueError,KeyError,IndexError,TypeError):errors.append('invalid-or-incomplete-body')
    if packet.get('boundaries')!=boundary_vectors():errors.append('boundaries')
    if packet.get('copied_block')!=copied_witness():errors.append('shared-or-copied-prefix')
    return {'decision':'FAILED_CONTROL' if errors else 'ENCODER_COMPLETE','errors':errors}
def parse_control(text):
    lines=text.splitlines()
    if len(lines)!=3 or lines[0]!='# Interval816 control report' or not lines[1].startswith('Decision: '):
        raise ValueError('report shape')
    obj=json.loads(lines[2])
    if lines[1][10:]!=obj['decision']:raise ValueError('report verdict')
    return obj
def validate_control(packet,decision,text):
    expected=assess(packet)
    if decision!=expected or parse_control(text)!=expected:raise ValueError('report/decision tampering')
    return expected
if __name__=='__main__':
    import sys
    write_all(sys.argv[1])
