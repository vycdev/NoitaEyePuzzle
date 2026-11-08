"""Freeze-selected fresh public plants and matched nulls; evaluator labels separate."""
from sp1198_common import *
from sp1198_source import plant
from sp1198_null import parent_null
if __name__=='__main__':
 books=read(R/'SOURCES1198.json')['books'];labels=[];cases=[]
 for i in range(4):
  p=plant('LP',1198400000+i,books[i]['book'],f'gate_{i}');a=read(ROOT/p['answer']['path']);n=parent_null(a['ciphertext'],1198450000+i);assert n['status']=='PASS';np=G/f'inputs/gate_null{i}.json';write(np,dict(ct=n['ciphertext']));labels.append(dict(case=i,answer=p['answer'],language=books[i]['language']));cases.extend([dict(case=i,kind='plant',input=p['input']),dict(case=i,kind='null',input=pin(np),certificate=n['certificate'])])
 lp=G/'answers/gate_labels.json';write(lp,dict(labels=labels));write(sys.argv[1],dict(cases=cases,labels=pin(lp),seeds=list(range(1198400000,1198400004))))
