from bound import *
def generate(frame,t,max_extra):
    x=[s[t:] for s in inputs()]
    rows,inp=problem(x,'strong')
    k=int(inp.split()[0])
    for i in range(1,max_extra+1):
        tic=time.perf_counter()
        stem=f'{frame}_plus{i}'
        with (TMP/(stem+'.txt')).open('w') as f,(TMP/(stem+'.log')).open('w') as log:
            subprocess.run([TMP/'strong'],input=str(k+i)+inp[len(str(k)):],text=True,stdout=f,stderr=log,check=True)
        a,b,c=save(frame,x,'plus'+str(i))
        print(frame,i,a/b,c/b,'above clique',a/b-(18-i),time.perf_counter()-tic,flush=True)
        if a<=b*(18-i)+1:break

if __name__=='__main__':generate(sys.argv[1],int(sys.argv[1]=='payload'),int(sys.argv[2]))
