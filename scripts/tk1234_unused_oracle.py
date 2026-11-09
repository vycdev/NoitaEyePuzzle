"""Independent feasibility census for the new unused-action completion rule."""
from tk1234_campaign import *

def main():
    clock('unused_action_completion_oracle',True)
    left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
    if left<1320:
        dump('UNUSED_ORACLE_TIME_LIMIT1234',dict(utc=utc(),remaining=left,
            required='At least 1320 seconds, including 20-minute closeout reserve'))
        return
    assert read(R/'NATIVE_ORACLE_parameters_1234.json')['status']=='PASS'
    n=5;a=3;identity=list(range(n));rows=[]
    # Letter 2 is never emitted. Its legal action cannot affect any physical
    # output, so census all used actions and names with a legal identity
    # representative for that unused component. Fixed actions stay literal.
    candidates=[list(p) for p in itertools.permutations(range(n))
        if legal([identity,list(p),identity],n,a,2)]
    for i in range(30):
        rng=random.Random(1234000090000+i);key=uniform_key(1234000091000+i,n,a)
        text=[[0]+[rng.randrange(2) for _ in range(5+i%3)] for _ in range(2)]
        text[0][1]=1;text[1][1]=1
        packet=dict(n=n,a=a,ciphertext=physical(text,key['T'],key['q'],n,a),
            crib=text,engine='native',engine_binary='generated/tk1234/nativeparam',
            engine_source='scripts/tk1234_nativeparam.cpp')
        if i%5==1:packet['fixed_q']=key['q']
        elif i%5==2:packet['fixed_T']=key['T']
        elif i%5==3:
            packet['ciphertext'][0][1]=packet['ciphertext'][0][0]
        elif i%5==4:
            packet['ciphertext'][1][0]=next(g for g in range(n)
                if g!=packet['ciphertext'][0][0] and g!=packet['ciphertext'][1][1])
        expected=False;examined=0
        for action in ([key['T'][1]] if 'fixed_T' in packet else candidates):
            actions=key['T'] if 'fixed_T' in packet else [identity,action,identity]
            for naming in ([key['q']] if 'fixed_q' in packet else itertools.permutations(range(n))):
                examined+=1
                if physical(text,actions,naming,n,a)==packet['ciphertext']:
                    expected=True;break
            if expected:break
        out,row=call('unused_completion_oracle'+str(i),packet,2)
        assert out['status']==('SAT' if expected else 'UNSAT'),(i,expected,out['status'])
        if not expected:assert out['complete']
        elif 'fixed_T' not in packet:assert out['keys'][0]['T'][2]==identity
        rows.append(row|dict(expected_SAT=expected,independent_tuples_examined=examined,
            unused_letter=2,agreement=True))
    dump('UNUSED_ACTION_ORACLE1234',dict(utc=utc(),status='PASS',cases=30,rows=rows,
        scope='Independent used-action/naming feasibility census with one provably unused action. Tests SAT and UNSAT, supplied naming, literal supplied actions, and legal identity completion. Not a complete equivalent-key census or full-size recovery result.'))
    from tk1234_report import report
    report('unused_completion_checks');checkpoint('independent unused-action completion controls')

if __name__=='__main__':main()
