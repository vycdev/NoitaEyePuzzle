"""Spec-first physical-position TS codec; created before inspecting step 205 codec."""
def run(text, key, h, decrypt=False):
    if h not in (2,4): raise ValueError('H')
    deck=list(key['deck']); read=key['read']; fast=key['fast']; actions=key['U']
    if sorted(deck)!=list(range(len(deck))) or len(set(read))!=len(read): raise ValueError('key')
    hist=[]; previous=None; out=[]; guards=0; n=len(deck)
    for symbol in text:
        bank=list(read)
        for a in hist:
            bank=[fast[a][p] for p in bank]
        if len(set(bank))!=len(bank): raise ValueError('bank')
        if previous is not None:
            p=deck.index(previous)
            if p in bank:
                q=next((i for i in range(n) if i not in bank and deck[i]!=previous),None)
                if q is None: raise ValueError('guard')
                deck[p],deck[q]=deck[q],deck[p]; guards+=1
        if decrypt:
            try: a=bank.index(deck.index(symbol))
            except ValueError: raise ValueError('missing face') from None
            face=symbol; out.append(a)
        else:
            if symbol<0 or symbol>=len(read): raise ValueError('letter')
            a=symbol; face=deck[bank[a]]; out.append(face)
        u=actions[a]
        if sorted(u)!=list(range(n)): raise ValueError('action')
        after=[0]*n
        for p,source in enumerate(u): after[p]=deck[source]
        deck=after; hist=(hist+[a])[-h:]; previous=face
    return out,guards

def returns(messages, maxlag=32):
    counts=[0]*maxlag
    for i,x in enumerate(messages):
        for y in messages[i+1:]:
            n=min(len(x),len(y)); d=next((j for j in range(n) if x[j]!=y[j]),None)
            if d is None or d==0: continue
            for k in range(1,maxlag+1):
                if d+k<n and x[d+k]==y[d+k]: counts[k-1]+=1
    return counts
