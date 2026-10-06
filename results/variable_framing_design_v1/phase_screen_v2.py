"""Synthetic-only candidate implementation and scalar oracle for phase framing."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, itertools, json

BASE=Path(__file__).resolve().parent
OUT=BASE/'attempt_06'
PERMS=tuple(itertools.permutations(range(3)))

def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')

def candidate(body,perm,reverse,period,phase):
    """Match prior audit: permute slots per token, reverse flattened digits once."""
    ds=[]
    for v in body:
        xyz=(v//25,v//5%5,v%5)
        ds.extend(xyz[j] for j in perm)
    if reverse: ds=list(reversed(ds))
    out=[]; pos=0; n=len(body)
    if phase:
        # First q-token block, then full B blocks and a short tail.
        widths=[phase]
        remaining=n-phase
        widths.extend(min(period,remaining-i) for i in range(0,remaining,period))
    else:
        widths=[min(period,n-i) for i in range(0,n,period)]
    for w in widths:
        block=ds[pos:pos+3*w]; pos+=3*w
        out.extend(25*block[i]+5*block[w+i]+block[2*w+i] for i in range(w))
    assert pos==3*n
    return out

def scalar_oracle(body,perm,reverse,period,phase):
    """Independent scalar indexing; intentionally shares no decoder helpers."""
    stream=[]
    for token in body:
        coords=[token//25,(token//5)%5,token%5]
        for slot in perm:
            stream.append(coords[slot])
    if reverse:
        stream=[stream[len(stream)-1-i] for i in range(len(stream))]
    n=len(body); boundaries=[]
    cursor=0
    if phase:
        boundaries.append((0,phase)); cursor=phase
    while cursor<n:
        width=min(period,n-cursor)
        boundaries.append((cursor,width)); cursor+=width
    answer=[]
    for token_start,width in boundaries:
        digit_start=3*token_start
        for j in range(width):
            a=stream[digit_start+j]
            b=stream[digit_start+width+j]
            c=stream[digit_start+2*width+j]
            answer.append(25*a+5*b+c)
    return answer

def main():
    OUT.mkdir(exist_ok=False)
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
      'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'scope':'synthetic-only; no Eye inputs opened',
      'target':'Prior body_local_fractionation_audit semantics: extract token slots in perm order, reverse the entire flattened digit stream at most once, then deinterleave each framing block into three rows and zip. Recovered triple digits are used in their deinterleaved order; no second inverse-permutation is applied.',
      'menu':'all six slot permutations × both whole-digit directions × periods 1..n × phases q=0..B-1; q>0 is an initial q-token short block, then full B blocks and short tail.',
      'oracle':'independent scalar indexing implementation; compare every full decoded vector for all settings.'})
    fixtures=[ [1,7,23,48,82], [124,3,91,16,57,106,39],
               [12,88,5,117,34,63,101,2,74] ]
    comparisons=0; witnesses=[]
    for fi,body in enumerate(fixtures):
      n=len(body)
      for perm in PERMS:
       for reverse in (False,True):
        for period in range(1,n+1):
         for phase in range(period):
          got=candidate(body,perm,reverse,period,phase)
          expected=scalar_oracle(body,perm,reverse,period,phase)
          assert got==expected,(fi,perm,reverse,period,phase,got,expected)
          comparisons+=1
      witness=(list(PERMS[4]),True,2,1)
      perm,_,B,q=witness
      fwd=candidate(body,perm,False,B,q)
      rev=candidate(body,perm,True,B,q)
      if fwd!=rev and not witnesses:
        witnesses.append({'fixture_index':fi,'body':body,'perm':list(perm),'period':B,'phase':q,
                          'forward_vector':fwd,'reverse_vector':rev,'vectors_differ':True})
    assert witnesses, 'selected asymmetric fixture must distinguish reversal'
    result={'status':'PASS_SYNTHETIC_ORACLE_COMPARISON','fixtures':len(fixtures),
      'full_vector_comparisons':comparisons,'settings_per_fixture':[12*sum(range(1,len(b)+1)) for b in fixtures],
      'explicit_reversal_witness':witnesses[0],
      'actual_input_accessed':False,
      'scope':'Validates candidate implementation against separate scalar formula; does not evaluate any Eye body or establish cipher fit.'}
    save('result.json',result)
    save('COMPLETION.json',{'status':result['status'],'result_sha256':hashlib.sha256((OUT/'result.json').read_bytes()).hexdigest()})
    print(json.dumps(result))

if __name__=='__main__': main()
