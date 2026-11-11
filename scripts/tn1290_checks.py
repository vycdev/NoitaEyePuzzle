"""Complete finite solution-set checks of the narrow sparse puzzle encoding."""
from tn1290_backend import *
def signature(k):return tuple(map(tuple,k['T'])),tuple(k['q'])
def finite(names_unknown=False):
    clock('finite_names_'+str(names_unknown),True);Words,model=load_core();rows=[]
    for i,(n,a,length)in enumerate(((4,2,2),(5,2,8),(6,2,18))):
        rng=random.Random(1290000003000+i);key=model.uniform_key(1290000003100+i,n,a)
        text=[[rng.randrange(a)for _ in range(length)]for b in range(2)]
        p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=120,copies=[],enumerate_all=True)
        if not names_unknown:p['fixed_q']=key['q']
        perms=list(itertools.permutations(range(n)));domains=[]
        for j in range(a):
            domains.append([list(v)for v in perms if (j or list(v)==list(range(n)))and model.wide_local(list(v),j,model.banks(n,a),4)])
        brute=set()
        for T in itertools.product(*domains):
            for q in perms if names_unknown else[key['q']]:
                if model.physical(text,T,q,n,a)==p['ciphertext']:brute.add((tuple(map(tuple,T)),tuple(q)))
        op=G/'outputs'/f'finite_{names_unknown}_{n}.json';out=Words(p,op).run();exact={signature(k)for k in out['keys']}
        assert out['complete']and brute and brute==exact,('FINITE_SET',n,len(brute),len(exact),out['reason'])
        rows.append(dict(n=n,a=a,whole_text_letters=sum(map(len,text)),brute_keys=len(brute),exact_keys=len(exact),complete=True,seconds=out['seconds']))
    dump('FINITE_'+('UNKNOWN'if names_unknown else'KNOWN'),dict(status='PASS',rows=rows));print('FINITE PASS',rows,flush=True)
if __name__=='__main__':finite('--unknown'in sys.argv)
