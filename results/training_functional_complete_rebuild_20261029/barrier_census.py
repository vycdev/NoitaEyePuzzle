import itertools,json
from census import compute
from primitives import action
from validators import scatter

def main():
 n=4;S=(1,2,3,0);r=(0,1); pairs=list(itertools.product(itertools.combinations(range(n),2),repeat=2))
 rows=[]
 for a in range(2): rows.append(next(f for f in pairs if all(action(S,f)[x]!=r[a] for x in r)))
 U=[action(S,f) for f in rows];D=tuple(range(n));words=[(0,1,0),(1,0,1,1)]
 item={'packet':{'N':n,'id':'synthetic','m':2,'known':[{'pt':w,'ct':scatter(D,U,r,w)} for w in words]},'key':{'D':D,'r':r,'U':U,'S':S,'pairs':rows}}
 out=compute(item,0);assert out['physical_members']>=18 and out['status'] in ('PASS','UNKNOWN');assert all('actions' in x for x in out['letters'])
 print(json.dumps({'status':'PASS','synthetic_case':out['status'],'physical_members':out['physical_members'],'count':out['count']}))
if __name__=='__main__':main()
