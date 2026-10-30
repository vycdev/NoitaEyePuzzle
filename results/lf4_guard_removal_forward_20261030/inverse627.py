"""Inverse-location physical encoder/decoder, independent of pull-deck code."""
def run(k, seq, guard, decode=False, trace=False):
    deck=k['deck']; n=len(deck); loc=[0]*n
    for p,label in enumerate(deck): loc[label]=p
    inverses=[]
    for a in k['actions']:
        z=[0]*n
        for dest,src in enumerate(a): z[src]=dest
        inverses.append(z)
    history=[]; last=None; result=[]; states=[]
    for v in seq:
        size=len(k['read']); shift=sum(history)
        bank=[k['read'][(shift-i)%size] for i in range(size)]
        index=bank.index(loc[last]) if guard and last is not None and loc[last] in bank else -1
        if index>=0: bank[index]=k['spare']
        letter=bank.index(loc[v]) if decode else v
        face=v if decode else loc.index(bank[letter])
        result.append(letter if decode else face)
        loc=[inverses[letter][p] for p in loc]
        history=(history+[letter])[-3:]; last=face
        if trace:
            current=[0]*n
            for label,p in enumerate(loc):current[p]=label
            states.append((face,letter,index>=0,index==letter,current,history[:]))
    return result,states
