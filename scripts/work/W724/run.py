from prepare import *
import sys
import resource

def check():
    w=[list(map(int,r.split()))[2:] for r in lines().splitlines()]
    assert all(x[:2]==[66,5] for x in w)
    for k,i in [(24,0),(20,6)]:
        assert len({tuple(x[:k]) for x in w[i:i+3]})==1
        assert len({x[k] for x in w[i:i+3]})>1
    return lines()

def run(name,deadline):
    t=monotonic()
    with (G/(name+'.log')).open('w') as f:
        child=subprocess.run([G/name,str(deadline)],text=True,input=check(),stdout=f)
        if name=='wide' and child.returncode==2:
            print('Width extension CPU cap. Only a verified prefix may be credited.')
        else:
            child.check_returncode()
    print(name,monotonic()-t,resource.getrusage(resource.RUSAGE_CHILDREN))

if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]))
