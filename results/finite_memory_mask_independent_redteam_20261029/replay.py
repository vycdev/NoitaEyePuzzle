"""Independent post-seal literal replay, using deques and coordinate-scatter inverse.

The literal encoder/decoder call neither registers.py, clauses.py nor either
compiled engine. The runner imports only clock/save entry points from study.
"""
from collections import deque
from itertools import product
import json
from pathlib import Path
import struct
import sys
import time

ROOT = Path(__file__).resolve().parent

def digits(y,A,k):
    if not isinstance(y,int) or not 0<=y<A**k:
        raise ValueError('invalid label')
    # Positional quotients, separately derived from the forward serializer.
    return tuple((y//A**(k-1-j))%A for j in range(k))

def serialize(s,A):
    return sum(v*A**j for j,v in enumerate(reversed(s)))

def literal(x,pre,A,old):
    queue=deque(pre,maxlen=len(pre));ys=[];traces=[]
    for a in x:
        before=list(queue)
        if old:ys.append(serialize(queue,A))
        queue.append(a)
        if not old:ys.append(serialize(queue,A))
        traces.append({'before':before,'after':list(queue),'input':a,'output':ys[-1]})
    return {'outputs':ys,'trace':traces,'final':list(queue),'flush':serialize(queue,A)}

def scatter(outputs,pre,A,old,final=None,flush=None):
    n=len(outputs);k=len(pre);known={j-k+1:v for j,v in enumerate(pre)}
    def put(tup,last):
        for q,a in enumerate(tup):
            j=last-k+q+1
            if j in known and known[j]!=a:raise ValueError('coordinate disagreement')
            known[j]=a
    for tick,y in enumerate(outputs,1):
        put(digits(y,A,k),tick-int(old))
    if final is not None:
        if len(final)!=k or any(not 0<=a<A for a in final):raise ValueError('bad final')
        put(final,n)
    if flush is not None:put(digits(flush,A,k),n)
    if n and old and final is None and flush is None:raise ValueError('invisible last input')
    if any(j not in known for j in range(1,n+1)):raise ValueError('missing coordinate')
    return [known[j] for j in range(1,n+1)]

def pair(w,k,tm,target):
    A=w['A'];pre=w['prehistory'];old=tm=='OLD';n=len(w['left'])
    for side in ('left','right'):
        x=w[side];saved=w[side+'_encoding'];actual=literal(x,pre,A,old)
        assert actual==saved
        for boundary in ({'final':actual['final']},{'flush':actual['flush']},
                         {'final':actual['final'],'flush':actual['flush']}):
            assert scatter(actual['outputs'],pre,A,old,**boundary)==x
        if not old:assert scatter(actual['outputs'],pre,A,False)==x
    a=w['left_encoding']['outputs'];b=w['right_encoding']['outputs']
    assert sum((x!=y)<<j for j,(x,y) in enumerate(zip(a,b)))==target
    return n

def main():
    # Import only the clock/helper after the independent implementations above.
    from study import clock,save
    clock('before independent witness/decoder replay')
    beginning=time.monotonic();pairs=0;ticks=0
    for directory in (ROOT,ROOT/'generated'/'clean_main',ROOT/'generated'/'plants',ROOT/'generated'/'pilot',ROOT/'generated'/'pilot_clean',ROOT/'generated'/'distinct_controls'):
        cs=json.loads((directory/'CELLS.json').read_text());ws=json.loads((directory/'WITNESSES.json').read_text())
        for c in cs:
            for w in ws[c['id']]:ticks+=pair(w,c['k'],c['timing'],c['target']);pairs+=1
    negative=0;old_boundaries=0
    for A in (2,3,4):
        for k in range(1,9):
            pre=[j%A for j in range(k)];x=[(j+1)%A for j in range(49)];enc=literal(x,pre,A,True)
            assert scatter(enc['outputs'],pre,A,True,final=enc['final'])==x
            assert scatter(enc['outputs'],pre,A,True,flush=enc['flush'])==x
            for kwargs in ({},{'final':enc['final'],'flush':(enc['flush']+1)%(A**k)}):
                try:scatter(enc['outputs'],pre,A,True,**kwargs)
                except ValueError:negative+=1
                else:raise AssertionError('invalid OLD boundary accepted')
            other=literal(x[:-1]+[(x[-1]+1)%A],pre,A,True)
            assert enc['outputs']==other['outputs'] and enc['final']!=other['final']
            old_boundaries+=1
    # Exhaust all alternative right-symbol assignments for every NEW accepted
    # full-size mask, not just the minimum/maximum witness for that mask.
    allchoices=[];cs=json.loads((ROOT/'CELLS.json').read_text())
    for c in cs:
        masks=[x[0] for x in struct.iter_unpack('<I',(ROOT/'generated'/'main_masks'/(c['id']+'.masks.u32')).read_bytes())]
        for A in (2,3,4):
            pre=[(j+2)%A for j in range(c['k'])];left=[(j*j+j+1)%A for j in range(49)]
            lt=literal(left,pre,A,c['timing']=='OLD');seen=set()
            for mask in masks:
                positions=[j+24 for j in range(25) if mask>>j&1]
                alternatives=[[v for v in range(A) if v!=left[j]] for j in positions]
                for values in product(*alternatives):
                    right=left[:]
                    for j,v in zip(positions,values):right[j]=v
                    rt=literal(right,pre,A,c['timing']=='OLD')
                    assert sum((a!=b)<<j for j,(a,b) in enumerate(zip(lt['outputs'],rt['outputs'])))==c['target']
                    assert scatter(rt['outputs'],pre,A,c['timing']=='OLD',final=rt['final'],flush=rt['flush'])==right
                    assert tuple(right) not in seen;seen.add(tuple(right))
            assert len(seen)==c['right_strings'][str(A)]
            allchoices.append({'id':c['id'],'A':A,'right_strings':len(seen),'status':'MATCH'})
    result={'status':'PASS','independent_implementation':'deque encoder and coordinate-scatter decoder',
            'witness_pairs':pairs,'paired_ticks':ticks,'decoded_input_characters_per_boundary_mode':2*ticks,
            'extra_full49_OLD_boundary_cases':old_boundaries,'negative_boundary_rejections':negative,
            'all_fullsize_right_symbol_assignments':sum(c['right_strings'] for c in allchoices),
            'multiplicity_checks':allchoices,'seconds':time.monotonic()-beginning}
    save(ROOT/'REPLAY.json',result);clock('checkpoint independent witness/decoder replay');print(json.dumps({k:v for k,v in result.items() if k!='multiplicity_checks'}))

if __name__=='__main__':main()
