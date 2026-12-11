"""Cross-check both native executables against unmodified W445 Python functions."""
from score import *
from verify import draw
from coverage_fit import complete_fit,partial_fit
from omission_fit import heldout

def main():
    start=time.monotonic()
    expected=[]
    corpus=[]
    coverage=[0,0]
    for case in range(240):
        g=draw('tiny',case)
        size=g.randint(6,11)
        labels=g.sample(range(83),size)
        if case<120:
            train=[[g.choice(labels) for _ in range(g.randint(1,20))] for _ in range(3)]
        else:
            train=[]
            for i in range(3):
                row=[]
                for j in range(g.randint(1,4)):
                    row+=[g.choice(labels[:3]),*([labels[-1]]*g.randint(1,3)),g.choice(labels[3:6])]
                train.append(row)
            if case%2:
                for i in range(2):train[i][g.randrange(len(train[i]))]=labels[-1]
        test=[[g.choice(labels) for _ in range(g.randint(4,27))] for _ in range(6)]
        row=[]
        for j,method in enumerate([complete_fit,partial_fit]):
            roles,info=method(train)
            if j==0:row.append(info['comparisons'])
            coverage[j]+=info['admitted']>0
            values=[info[k] for k in ('menu','admitted','matches','discards')]
            values+=list(roles[0]+roles[1]) or [-1]*6
            ref=heldout(test,(roles,info['matches'],info['menu']))
            result=hold(test,values)
            assert result['p']==ref['rank'] and result['fr']==ref['body_hits'] and result['call']==ref['call']
            row.extend(values)
        expected.append(row)
        corpus.append(train)
    for exe in ['fit','check']:
        with subprocess.Popen([G/exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            for train,row in zip(corpus,expected):
                actual=send(proc,train)
                assert actual==row,(train,row,actual)
            proc.stdin.close()
            assert proc.wait()==0
    (R/'tiny.json').write_text(json.dumps(dict(cases=len(expected),nonempty=coverage,seconds=time.monotonic()-start))+'\n')
if __name__=='__main__':main()
