"""Independent reduction of retained trace/witness records and deterministic prose."""
import json,struct
from pathlib import Path
from profile417 import parse,decode,physical,canonical,sha,split,probability,interval,audit

def reconstruct(packet,work,seed,target):
    p=packet['params'];L=sum(p['lengths']);data=(work/'hits.tsv.depth').read_bytes()
    if len(data)!=target*2:raise ValueError('trace length')
    hist=[0]*(L+1)
    for i in range(0,len(data),2):
        depth=int.from_bytes(data[i:i+2],'little')
        if depth>L:raise ValueError('depth')
        hist[depth]+=1
    raw=(work/'hits.tsv').read_bytes();classes={};seen=set()
    for line in raw.decode().splitlines():
        count,encoded,*f=line.split('\t');cnt=int(count);w=tuple(f)
        if w in seen or cnt<1:raise ValueError('witness row')
        seen.add(w);k=parse(f,p);dep,pt=decode(k,packet['ciphertext'],p['n'])
        if dep!=L or pt is None or physical(k,pt,p['n'])!=packet['ciphertext']:raise ValueError('witness replay')
        text=canonical(x for row in pt for x in row)
        if ''.join(map(str,text))!=encoded:raise ValueError('class')
        c=classes.setdefault(text,[0,0]);c[0]+=cnt;c[1]+=1
    rows=[]
    for text,(count,nkeys) in sorted(classes.items()):
        score=probability(p,split(text,p['lengths']));exact=f'{score.numerator}/{score.denominator}'
        rows.append({'id':sha(bytes(text)),'hits':count,'witnesses':nkeys,'source_sha256':sha(exact.encode())})
    saved=json.loads((work/'science.json').read_text());audit(saved)
    expected={'histogram':hist,'draws':target,'hits':hist[-1],'classes':rows,'witnesses':len(seen),'ci95':interval(hist[-1],target),'trace_sha256':sha(data),'witness_file_sha256':sha(raw),'seed':seed,'target':target,'tag':packet['tag'],'a':p['a'],'n':p['n']}
    if any(saved[k]!=v for k,v in expected.items()):raise ValueError('independent reconstruction mismatch')
    native=json.loads((work/'native.json').read_text())
    if native['draws']!=target or native['prefix_histogram']!=hist or native['full_decode_hits']!=hist[-1] or native['action_rejection_draws']!=saved['rejection_draws']:raise ValueError('native mismatch')
    return saved

def prose(rows):
    out=['| Tag | Seed | Draws | Hits | Conditional mass [95% CP] | Unconditional mass | Witnesses | Classes |','|---|---:|---:|---:|---|---:|---:|---:|']
    for s in rows:
        audit(s); frac=s['hits']/s['draws'];lo,hi=s['ci95'];out.append(f"| {s['tag']} | {s['seed']} | {s['draws']} | {s['hits']} | {frac:.9g} [{lo:.9g}, {hi:.9g}] | {frac*s['a']/s['n']:.9g} | {s['witnesses']} | {len(s['classes'])} |")
    return '\n'.join(out)+'\n'

def check_timing(t):
    keys=('whole','native_wall','proposal','decode','independent_decode','native_aggregation','native_serialization','native_residual','serialization_parsing','physical_and_class','source','controller_residual','controller_cpu','native_cpu','native_total')
    if any(k not in t for k in keys):raise ValueError('missing timing')
    if abs(t['whole']-sum(t[k] for k in ('native_wall','serialization_parsing','physical_and_class','source','controller_residual')))>1e-6:raise ValueError('whole phase sum')
    if abs(t['native_wall']-sum(t[k] for k in ('proposal','decode','independent_decode','native_aggregation','native_serialization','native_residual')))>1e-6:raise ValueError('native phase sum')
    return True

def verify_prose(text,rows):
    if text!=prose(rows):raise ValueError('prose corrupted')
    return True

def depth_rows(science,lengths):
    L=sum(lengths); rows=[]
    for depth,count in enumerate(science['histogram']):
        if not count:continue
        if depth==L:rows.append({'depth':depth,'count':count,'status':'complete','global_cell':None,'body':None,'tick':None});continue
        remaining=depth
        for body,length in enumerate(lengths):
            if remaining<length:break
            remaining-=length
        rows.append({'depth':depth,'count':count,'status':'first_failure','global_cell':depth,'body':body,'tick':remaining})
    return rows

def historical_comparison(rows):
    """Reference values are the six aggregate figures already printed in the note."""
    old={197450000:(2.8727707e-5,55.004,2.059,.010,.381),197450001:(1.4748751e-5,55.006,2.148,.006,.336),270400000:(.013628568,56.310,2.088,68.062,25.249),270400001:(.013672286,56.360,2.000,77.176,20.678),270500000:(.0031552908,58.475,.696,9.980,265.717),270500001:(0.,58.734,.468,0.,0.)}
    return [{'tag':s['tag'],'seed':s['seed'],'historical_conditional_mass':old[int(s['tag'])][0],'current_conditional_mass':s['hits']/s['draws'],'historical_proposal_decode_verify_source_seconds':old[int(s['tag'])][1:]} for s in rows]
