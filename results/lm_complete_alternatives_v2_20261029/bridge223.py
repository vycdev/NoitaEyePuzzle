"""Sequential C++ sampler bridge and independent full-witness certification."""
import subprocess
from common223 import *
from model223 import *
from language223 import tree_anonymous,tree_terms
from analysis223 import metrics

def generate(key,pt,tag,target,cap=238,maxproposals=10**12,purpose='generator'):
    ct=old.encode(key,pt);assert legal(key) and old.decode(key,ct)==pt
    values=[f"{key['n']} {key['a']} {target} {cap:.9f} {seed(tag,purpose)} {maxproposals}",' '.join(map(str,key['S'])),' '.join(map(str,key['read']))]
    values+=[' '.join(str(x) for pairs in key['pairs'] for pair in pairs for x in pair),str(len(ct))]
    values += [str(len(row))+' '+' '.join(map(str,row)) for row in ct+pt]
    infile=ROOT/f'generated/input_{tag}_{purpose}.txt';outfile=ROOT/f'generated/raw_{tag}_{purpose}.json'
    infile.write_text('\n'.join(values)+'\n');start=time.monotonic()
    with infile.open() as f,outfile.open('w') as out:
        subprocess.run([str(ROOT/'generated/generator223')],stdin=f,stdout=out,check=True,timeout=cap+10)
    raw=json.loads(outfile.read_text());raw['bridge_seconds']=time.monotonic()-start
    return ct,raw

def certify(key,pt,ct,raw,lm):
    trueclass=canonical(pt);seen=set();rows=[];witnesses=chars=0;truth_score=tree_anonymous(lm,pt)
    for c in raw['classes']:
        q=c['plaintext'];sig=class_hash(q);assert sig not in seen;seen.add(sig)
        assert c['truth_class']==(canonical(q)==trueclass)
        assert len(q)==len(pt) and all(len(x)==len(y) for x,y in zip(q,pt))
        assert old.tree(q)==old.tree(pt)
        physkeys=set();factorized=0
        for pairs in c['witness_pairs']:
            k=changed_key(key,pairs)
            # Only action factors changed: supplied S/readers/deck are retained.
            assert k['S']==key['S'] and k['read']==key['read'] and k['deck']==key['deck']
            assert legal(k) and old.decode(k,ct)==q and physical(k,q)==ct
            h=tuple(x for row in k['actions'] for x in row);assert h not in physkeys;physkeys.add(h)
            factorized+=factor_multiplicity(k);witnesses+=1;chars+=sum(map(len,q))
        rep=changed_key(key,c['representative_pairs']);assert physical(rep,q)==ct
        score=tree_anonymous(lm,q)
        if c['truth_class']:assert abs(score-truth_score)<1e-10
        else:
            row=dict(class_sha256=sig,lm=score,gap_nats=truth_score-score,**accuracy(q,pt,key['a']),observed_physical_key_witnesses=len(physkeys),log_observed_physical_witnesses=math.log(len(physkeys)),factorized_key_witness_lower_bound=factorized,log_factorized_witness_lower_bound=math.log(factorized))
            assert row['hamming']>0;rows.append(row)
    assert len(rows)==raw['distinct_wrong_classes']
    return rows,dict(physical_witnesses=witnesses,characters=chars,classes=len(seen),full_ciphertext=True),truth_score

def contest(p,pt,key,meta,lm,tag,kind,target=64,cap=238,maxproposals=10**12,purpose='generator'):
    before=clock(f'before_{kind}_{tag}');start=time.monotonic();cap=min(cap,max(0,before['remaining_seconds']-600))
    ct,raw=generate(key,pt,tag,target,cap,maxproposals,purpose)
    rows,verification,true_lm=certify(key,pt,ct,raw,lm)
    result=dict(id=tag,a=p['a'],kind=kind,source=meta,characters=sum(map(len,pt)),tree_tokens=len(tree_terms(pt)),wrong_classes=len(rows),true_lm=true_lm,base=metrics(0,[0]*len(rows)),plus=metrics(true_lm,[r['lm'] for r in rows]),verification=verification,generator_seconds=raw['bridge_seconds'],total_seconds=time.monotonic()-start,counters={k:v for k,v in raw.items() if k!='classes'},checkpoint=clock(f'checkpoint_{kind}_{tag}'))
    save(f'generated/case_{tag}.json',dict(result=result,params=p,truth=pt,key=key,ciphertext=ct,alternatives=rows,raw=raw))
    return result,rows
