"""Qualification checks; no fresh recovery plants or Eye inputs."""
from lr1090_solver import *

# Separate literal deck array oracle, not the circuit or its symbolic update.
def literal(m,text,naming,h):
    result=[]
    for row in text:
        cards=list(naming);out=[]
        for a in row:
            out.append(cards[m['bank'][a]])
            old=list(cards)
            for x in range(m['n']):cards[x]=old[m['actions'][h[a]][x]]
        result.append(out)
    return result

def brute(m,ct):
    found={}
    for naming in itertools.permutations(range(m['n'])):
        h=classes(m);out=[];valid=True
        for row in ct:
            cards=list(naming);pt=[]
            for g in row:
                choices=[a for a in range(m['A'])if cards[m['bank'][a]]==g]
                if len(choices)!=1:valid=False;break
                a=choices[0];pt.append(a);old=list(cards)
                for x in range(m['n']):cards[x]=old[m['actions'][h[a]][x]]
            if not valid:break
            out.append(pt)
        if valid:found.setdefault(tuple(map(tuple,out)),dict(text=out,naming=list(naming),classmap=h))
    return list(found.values())

def main():
    clock('stage1_controls_before');language=Language();reduced=[];full=[];faults=[]
    tag=sys.argv[1]if len(sys.argv)>1 else'qual4'
    for n in [7,8]:
        # Multi-answer packets ensure the ordering comparison is nontrivial.
        x=read(OLDG/f'controls/reach_multi_TOPDECK_{n}.json');m=x['recipe'];ct=x['ciphertext']
        expected=brute(m,ct)
        for w in expected:w['score']=language.score(w['text'])
        expected=ranked(expected)
        for arm in ['A','B']:
            o,call=solve(m,ct,f'{tag}_top5_{arm}_{n}',arm,cap=60,beam_width=32)
            assert [w['text']for w in o['witnesses']]==[w['text']for w in expected],(n,arm,o['status'])
            if arm=='A':assert o['status']=='CERTIFIED_TOPK'
            assert all(literal(m,w['text'],w['naming'],w['classmap'])==ct for w in o['witnesses'])
            reduced.append(dict(n=n,arm=arm,all_namings=math.factorial(n),top5_exact=True,expected_scores=[w['score']for w in expected],call=call))
    props=read(OLD/'PROPOSALS1086.json')
    for i,name in enumerate(['TOPDECK','PORT7','BANK1','H27']):
        rr=next(z for z in props['rows']if z['recipe']==name);artifact=rr['cases'][0]['artifact'];x=read(ROOT/artifact['path']);m=recipe(name)
        assert x['book']not in language.meta['training_ids']if 'book'in x else True
        for arm in ['A','B']:
            o,call=solve(m,x['ciphertext'],f'{tag}_full_{arm}_{name}',arm,cap=60,beam_width=32,supplied=x['naming'],given_classmap=x['classmap'])
            assert o['witnesses']and o['witnesses'][0]['text']==x['plaintext'],(name,arm,o['status'])
            assert literal(m,o['witnesses'][0]['text'],o['witnesses'][0]['naming'],o['witnesses'][0]['classmap'])==x['ciphertext']
            full.append(dict(arm=arm,recipe=name,correct=1027,joined_prose=True,development=artifact,call=call))
    rr=next(z for z in props['rows']if z['recipe']=='BANK1');x=read(ROOT/rr['cases'][0]['artifact']['path']);m=recipe('BANK1')
    wrong=[]
    wm=copy.deepcopy(m);wm['actions']=recipe('PORT7')['actions'];wrong.append(('wrong_transposition',wm,x['naming'],x['classmap']))
    wm=copy.deepcopy(m);wm['bank']=[(v+1)%83 for v in m['bank']];wrong.append(('wrong_bank',wm,x['naming'],x['classmap']))
    wrong.append(('off_by_one_parity',m,x['naming'],[1-v for v in x['classmap']]))
    ns=x['naming'].copy();ns[1]=ns[0];wrong.append(('broken_injectivity',m,ns,x['classmap']))
    for label,wm,naming,h in wrong:
        c=Circuit(wm,x['ciphertext'],naming,h)
        truth={v:a for path,row in zip(c.paths,x['plaintext'])for v,a in zip(path,row)}
        model=c.fixed(tuple(truth[v]for v in c.order),'A')
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=30
        status=solver.Solve(model);assert status==cp_model.INFEASIBLE,label
        faults.append(dict(fault=label,caught=True,status=solver.StatusName(status),scope='Same supplied joined-prose key and plaintext, not exclusion under arbitrary alternative names.'))
    # Every table bound dominates the frozen sequential score for complete texts.
    boundchecks=[]
    rng=random.Random(1090000100)
    for i in range(16):
        text=[[rng.randrange(27)for _ in range(8)]for _ in range(3)];paths=[];domains={};j=0
        for row in text:
            path=[]
            for a in row:
                j+=1;path.append(j);domains[j]=(1<<a)|(1<<rng.randrange(27))
            paths.append(path)
        bound=language.bound(paths,domains);score=language.score(text);assert bound>=score
        boundchecks.append(dict(score=score,upper=bound))
    write(R/'CONTROLS1090.json',dict(status='PASS_ALGEBRAIC',reduced=reduced,full=full,sensitive_faults=faults,boundchecks=boundchecks,engineering='Joined-prose free recovery remains separately required. Reduced algebraic checks are not source-power checks.'))
    clock('stage1_algebraic_controls_complete',reduced=len(reduced),full=len(full),faults=len(faults))
    checkpoint('qualify top five oracle ordering supplied keys and faults',extra=['.gitignore'])
if __name__=='__main__':main()
