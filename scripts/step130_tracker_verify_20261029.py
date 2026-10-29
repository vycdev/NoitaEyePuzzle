"""Independent scalar tracker; forward and inverse share only this verifier's state machine."""
def transform(key, values, inverse=False, trace=False):
    voices=[(key['n'][0],0,1),(key['n'][1],1,1)]
    phase=key['h']; previous=None; output=[]; events=[]
    for t,value in enumerate(values):
        scored=[]
        for x in range(7):
            score=sum((amp+1)*(3-min((x-note)%7,(note-x)%7)) for note,age,amp in voices)
            scored.append((-score,x))
        scored.sort()
        raw=[key['L'][(x+phase)%7] for _,x in scored]
        bank=[v for v in raw if v!=previous]
        if inverse:
            if value not in bank[:3]: return output,False,events
            a=bank.index(value); y=value; output.append(a)
        else:
            a=value; y=bank[a]; output.append(y)
        aged=[(n,age+1,amp) for n,age,amp in voices]
        j=(0 if aged[0][1]>=aged[1][1] else 1) if a==2 else t%2
        events.append({'tie':len({v[0] for v in scored})<7,'space':a==2,'wrap':phase+key['s'][a]>=7,'removal_changes':previous is not None and raw[a]!=y,'prev':previous,'out':y,'replace':j})
        aged[j]=(key['n'][a],0,0 if a==2 else 1+a)
        voices=aged; phase=(phase+key['s'][a])%7; previous=y
    return output,True,events
