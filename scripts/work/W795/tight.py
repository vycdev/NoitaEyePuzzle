"""Larger slices for the remaining two-count Eye tests, preserving every timed record."""
from two import *

def overlay(base,updates):
    for i,j,x,y in updates:
        base['rows'][i][2][j]=[x,y]

def main():
    before=time.monotonic()
    E=ExceptionPair(two=True,fast=True)
    prev=json.loads((OUT/'two.json').read_text())
    fast=json.loads((OUT/'fast.json').read_text())
    overlay(prev,fast['rows'])
    control=plants(E,fast['plants'])
    print('positive',Counter((x[0],y[0]) for x,y in control),E.cpu,flush=True)
    pkt=list(alltraces())
    passes=[]
    # Prioritize the two actual traces. After those, first cover remaining nulls
    # where only one proof is missing, staying within the aggregate CPU ceiling.
    for scope,seconds,limits in [('eye',.8,(115,70)),('eye',4,(195,115)),('one',.05,(225,135))]:
        rows=[]
        for i,(name,d,ev,full) in enumerate(pkt):
            if (name=='eye')!=(scope=='eye'):continue
            n,k,data=prev['rows'][i]
            assert (n,k)==(name,d)
            E.load(ev,full=full)
            for j,((b,e,s),q) in enumerate(zip(prev['settings'],data)):
                ix=[z for z in range(2) if q[z][0]==4]
                if scope=='one' and len(ix)!=1:continue
                ix=[z for z in ix if E.cpu[z]<limits[z]]
                if not ix:continue
                for z,v in zip(ix,E.trial(books()[b],tuple(e),s,seconds,ix)):q[z]=v
                assert len({v[0]==3 for v in q if v[0]!=4})<=1
                rows.append([i,j,*q])
            print(scope,seconds,i,len(rows),Counter((x[0],y[0]) for x,y in data),E.cpu,flush=True)
        passes.append(dict(scope=scope,slice=seconds,rows=rows))
        save('tight.json',dict(plants=control,passes=passes,cpu=E.cpu,elapsed=time.monotonic()-before))
    E.close()

if __name__=='__main__':main()
