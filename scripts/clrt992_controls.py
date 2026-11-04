"""Separate complete physical-card oracle and historical synthetic replay."""
from clrt992_common import *
import random

def brute(cipher,crib,n,a,domains):
    found=set()
    for word in itertools.product(*domains):
        moves=physical_actions(n,a,word)
        for q in itertools.permutations(range(n)):
            legal=True
            for body,known in zip(cipher,crib):
                positions=list(q)
                for t,label in enumerate(body):
                    site=positions[label]
                    if site%3 or site//3>=a:
                        legal=False;break
                    letter=site//3
                    if t<len(known) and letter!=known[t]:
                        legal=False;break
                    positions=[moves[letter][site] for site in positions]
                if not legal:break
            if legal:found.add((tuple(word),q))
    return found

def main():
    checkpoint('stage1_before_controls')
    rows=[];faults=[]
    for i in range(12):
        rng=random.Random(992100000+i);n=6;a=2
        word=[rng.randrange(a) for _ in range(4)]
        q=list(range(n));rng.shuffle(q)
        text=[[rng.randrange(a) for _ in range(9)] for _ in range(3)]
        c=encrypt(text,word,q,n,a)
        if i%3==2: c[2][-1]=(c[2][-1]+1)%n
        cr=[x[:(i%4)] for x in text]
        dom=[list(range(a))]*4
        oracle=brute(c,cr,n,a,dom)
        got,s=solve('tiny%02d'%i,c,cr,n,a,dom,cap=30,enum=1)
        assert s['status'] in ['EMPTY','EXHAUSTIVE'],'UNRESOLVED_CONTROL tiny cap'
        assert keyset(got)==oracle, 'FAILED_CONTROL tiny set mismatch'
        rows.append(dict(case=i,nominal_keys=2**4*720,keys=len(oracle),exact_sets=True,call=s))
        if i==0:
            assert oracle
            mutant=set(oracle);mutant.pop()
            assert mutant!=keyset(got)
            faults.append('Dropped legal key detected by exact complete-set comparison')
            witness=got[0];bad=list(witness['q']);bad[0]=bad[1]
            try: decode(c,witness['keyword'],bad,n,a)
            except AssertionError: faults.append('Nonbijective card naming rejected by physical replay')
            else: raise AssertionError('FAILED_CONTROL naming fault not caught')
            # A missing reset carries the first body final positions into body2.
            physical=physical_actions(n,a,word);pos=list(q);broken=[]
            for body in text:
                out=[]
                for letter in body:
                    out.append(pos.index(3*letter));pos=[physical[letter][s] for s in pos]
                broken.append(out)
            assert broken!=encrypt(text,word,q,n,a)
            faults.append('Omitted per-body reset changes physical ciphertext and is caught')
    write(R/'TINY992.json',dict(passed=True,rows=rows,faults=faults,oracle='Full physical decryption of every complete naming and keyword, no lazy solver reuse'))
    checkpoint('stage1_tiny_complete',instances=12,nominal_keys=12*11520,faults=len(faults))
    # Whole text deliberately supplied by each historical serialized input.
    planned=[]
    for i in range(4):planned.append(('whole%d'%i,S981/('inputs/whole%d.in'%i)))
    for rung in range(2):
        for i in range(4):
            for kind in ['plant','wrong','null']:
                name=f'ladder{rung}_{i}_{kind}'
                planned.append((name,S981/('inputs/'+name+'.in')))
    outputs=[]
    for name,p in planned:
        w,s=replay_old('s1_'+name,p,cap=60)
        outputs.append(dict(name=name,witnesses=w,summary=s))
        assert s['status'] in ['EMPTY','EXHAUSTIVE'],'UNRESOLVED_CONTROL historical cap'
        if name.startswith('whole') or name.endswith('plant'):
            assert len(w)==1,'FAILED_CONTROL expected unique witness'
        else:assert not w,'FAILED_CONTROL unexpected wrong/null key'
        print(name,s['status'],len(w),s['seconds'],flush=True)
    # Seal every solver output before evaluator answers are opened.
    write(R/'STAGE1_OUTPUT_SEAL992.json',{'rows':[{'name':x['name'],'sha256':x['summary']['output_sha256']} for x in outputs]})
    grade_outputs(outputs,faults)

def grade_outputs(outputs,faults):
    grades=[]
    for x in outputs:
        name=x['name']
        if not x['witnesses']:continue
        stem=name if name.startswith('whole') else name.removesuffix('_plant')
        answer=read(S981/('answers/'+stem+'.json'))
        # Evaluator field names are inspected here only after sealing.
        write(G/'answer_schema992.json',{k:type(v).__name__ for k,v in answer.items()})
        w=x['witnesses'][0]
        text=decode(historical(S981/('inputs/'+name+'.in'))['cipher'],w['keyword'],w['q'])
        truth=answer['source']['plaintext']
        aq=answer['q'];aw=answer['w']
        assert truth is not None and aq is not None and aw is not None, list(answer)
        assert text==truth and w['q']==aq and w['keyword']==aw,'FAILED_CONTROL historical truth mismatch'
        grades.append(dict(name=name,exact_keyword=True,exact_naming=True,correct=sum(map(len,text)),unique=True))
    write(R/'STAGE1_RESULT992.json',dict(passed=True,tiny=12,nominal_tiny_keys=138240,faults=faults,grades=grades,calls=[x['summary'] for x in outputs],seal_sha256=sha(R/'STAGE1_OUTPUT_SEAL992.json')))
    checkpoint('stage1_complete',historical_calls=len(outputs),exact_recoveries=len(grades))

if __name__=='__main__':
    import sys
    if '--grade-sealed' in sys.argv:
        seal=read(R/'STAGE1_OUTPUT_SEAL992.json');outputs=[]
        calls=[json.loads(x) for x in (G/'CALLS992.jsonl').read_text().splitlines()]
        for x in seal['rows']:
            op=G/('s1_'+x['name']+'.jsonl');assert sha(op)==x['sha256']
            rows=[json.loads(t) for t in op.read_text().splitlines()]
            s=next(z for z in calls if z['name']=='s1_'+x['name'])
            outputs.append(dict(name=x['name'],witnesses=rows[:-1],summary=s))
        grade_outputs(outputs,read(R/'TINY992.json')['faults'])
    else:main()
