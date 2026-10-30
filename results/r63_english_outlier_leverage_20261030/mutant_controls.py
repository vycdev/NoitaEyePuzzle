import counters as c, pathlib,random,json
D=pathlib.Path(__file__).resolve().parent
source=(D/'counters.py').read_text();rng=random.Random(22);s=[[rng.randrange(8) for _ in range(25)] for _ in range(4)];o=(1,1,1,1);h=[{'i':0,'j':1,'start':1,'end':4,'other_start':2,'other_end':5}];base=c.sparse(s,h,o)
mutations={'wrong_mask':("range(max(0,start),min(len(seq[i]),end))","range(max(0,start),min(len(seq[i]),end+1))",1),'wrong_role':("(e if i%2==0 else w)[v]+=1","(e if i==0 else w)[v]+=1",1),'omitted_cross':("cross=sum(2*(A*sum(body[i][k]*body[j][k] for k in body[i])-n[i]*n[j]) for i in range(len(seq)) for j in range(i+1,len(seq)))","cross=0",0),'untied_rank':("for t in order[k:j]:r[t]=(k+j+1)/2","for t in order[k:j]:r[t]=t+1",1)}
out={}
for name,(old,new,idx) in mutations.items():
 assert old in source;ns={};exec(compile(source.replace(old,new),name,'exec'),ns);x=ns['sparse'](s,h,o);assert x[idx]!=base[idx],(name,base,x);out[name]={'base':base[idx],'mutant':x[idx],'caught':True}
(D/'MUTANTS.json').write_text(json.dumps(out,indent=2)+'\n');print('four production counter mutants caught')
