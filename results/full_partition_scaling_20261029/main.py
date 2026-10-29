"""One-worker synthetic main. Certified intervals, not sample-unique point MI."""
import collections
import json
import math
import time
from common import ROOT, canon, clock, save
from confidence import intervals
from source_bounds import parameters,source_entropy,key_capacity,support_caps,old

def return_mask(ct,p):
    out=[];z=0
    for i in range(9):
        for j in range(i+1,9):
            opening=p['prefix'][z];z+=1
            out.extend(int(ct[i][t]==ct[j][t]) for t in range(opening+1,min(len(ct[i]),len(ct[j]))))
    return bytes(out)

def run(n,scale,index):
    clock(f'main_N{n}_scale{scale}_before');start=time.monotonic()
    p=parameters(n,scale);h=source_entropy(p);key=key_capacity(p);caps=support_caps(p)
    qj=collections.Counter();mj=collections.Counter();attempts=collections.Counter();m=2048
    digest_rows=[]
    import hashlib
    for sample in range(m):
        tag=197100000+index*10000+sample
        packet,answer=old.plant(p,tag)
        choices=[row['child'] for row in answer['source']['edits']]
        assert choices[0]==0 and choices[1] in (0,2) and choices[2]==0
        text=bytes(canon(x for body in answer['plaintext'] for x in body))
        q=bytes(canon(x for body in packet['ciphertext'] for x in body))
        mask=return_mask(packet['ciphertext'],p)
        qj[text,q]+=1;mj[text,mask]+=1;attempts[answer['attempts']]+=1
        assert old.encode(answer['key'],answer['plaintext'])==packet['ciphertext']
        if sample<8:
            key0=answer['key']
            for body,cipher in zip(answer['plaintext'],packet['ciphertext']):
                for t,a in enumerate(body):
                    v=key0['read'][a]
                    for j in range(t-1,-1,-1):v=key0['actions'][body[j]][v]
                    assert key0['deck'][v]==cipher[t]
        digest_rows.append([tag,hashlib.sha256(text).hexdigest(),hashlib.sha256(q).hexdigest(),hashlib.sha256(mask).hexdigest()])
        if sample%256==255:clock(f'main_N{n}_scale{scale}_sample{sample+1}')
    empirical={}
    final={}
    for mode,joint in [('Q',qj),('M',mj)]:
        ci=intervals(joint,m,caps['P'],caps[mode],{'log2':caps['P']['log2']+caps[mode]['log2']})
        empirical[mode]=ci
        lo=max(ci['MI'][0],h['H_P_lower']-key['bits'] if mode=='Q' else 0)
        hi=min(ci['MI'][1],h['H_P_upper'],caps[mode]['log2'])
        assert lo<=hi+1e-10
        # Q refines M. Its legal-key fiber bound applies to exact class selection
        # and is consequently also a lower bound for a >=98% aligned ball.
        lower=2**(-key['bits']) if mode=='Q' else 2**(-caps['P']['log2'])
        final[mode]=dict(MI_bits=[max(0.,lo),hi],
             Bayes_class_success=[max(lower,ci['Bayes'][0]),ci['Bayes'][1]],
             Bayes_98pct_ball_success=[max(lower,ci['Bayes'][0]),1.],
             posterior_98pct_ball_attainability='UNKNOWN: bounds admit both outcomes')
    save(f'generated/SAMPLE_DIGESTS_N{n}_scale{scale}.json',digest_rows)
    # Complete exact strings are unnecessary to reproduce: public algorithm + tags.
    result=dict(N=n,scale=scale,parameters=p,total_characters=sum(p['lengths']),
        radius_98pct=sum(p['lengths'])//50,source_entropy=h,key_fiber_capacity=key,
        support_caps=caps,samples=m,source_attempt_histogram=dict(attempts),
        sample_unique_plaintexts=len({x for x,o in qj}),sample_unique_Q=len({o for x,o in qj}),
        empirical_diagnostics=empirical,certified=final,seconds=time.monotonic()-start,
        confidence_failure_upper=sum(v['failure_probability_upper'] for v in empirical.values()),
        clock=clock(f'main_N{n}_scale{scale}_checkpoint'))
    save(f'CELL_N{n}_scale{scale}.json',result)
    print(json.dumps(dict(N=n,scale=scale,length=result['total_characters'],
           MI={x:y['MI_bits'] for x,y in final.items()},seconds=result['seconds'])),flush=True)
    return result

if __name__=='__main__':
    assert json.loads((ROOT/'PILOT_DECISION.json').read_text())['status']=='PASS'
    results=[]
    for index,(n,scale) in enumerate((n,s) for n in (5,7,9,11) for s in (1,2,4)):
        results.append(run(n,scale,index))
    save('MAIN.json',dict(cells=results,simultaneous_failure_upper=sum(x['confidence_failure_upper'] for x in results),
                         status='CERTIFIED INTERVALS; 98% ATTAINABILITY UNRESOLVED',
                         checkpoint=clock('stage3_main_checkpoint')))
