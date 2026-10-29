#!/usr/bin/env python3
import collections,json
import study as s
states={s.initial(6):''}; us=s.actions(6,3)
for t,z in enumerate(s.MASK,1):
    nxt={}
    for st,path in states.items():
      for a,b in s.choices('two',t):
        new,eq=s.pull_step(st,a,b,'LF4',True,us)
        if eq==bool(z): nxt.setdefault(new,path+str(a))
    states=nxt
st,path=next((st,path) for st,path in states.items() if st[0]!=st[1])
p=s.initial(6); q=s.initial(6); outputs=[]
for t,ch in enumerate(path,1):
    a=int(ch); b=a^(t in (25,33)); p,eq=s.pull_step(p,a,b,'LF4',True,us); q,eq2=s.loc_step(q,a,b,'LF4',True,us)
    assert s.as_loc(p)==q and eq==eq2 and int(eq)==s.MASK[t-1]
    outputs.append([p[4],p[5]])
assert p==st and p[0]!=p[1]
s.save('witness.json',{'n':6,'pair':3,'reader':'LF4','law':'two','guard':True,'left_bits':path,'right_bits':''.join(str(int(ch)^(t in (25,33))) for t,ch in enumerate(path,1)),'outputs':outputs,'mask':''.join(map(str,s.MASK)),'final_left_deck':p[0],'final_right_deck':p[1],'audit':'physical and inverse agree tick-by-tick'})
