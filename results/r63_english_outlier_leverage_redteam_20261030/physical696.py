"""Direct physical deck replay for R_6_3 and K0; reset per message."""
def run(key,source,decode=False):
    deck=list(key['deck']);queue=[None]*key['d'];last=None;result=[];guards=selected=0
    for value in source:
        if key['kind']=='RAIL':
            shift=sum(0 if x is None else x+1 for x in queue);sites=[2*((a+shift)%(len(deck)//2)) for a in range(len(key['read']))]
        elif key['kind']=='K0':sites=key['read']
        else:raise ValueError('unsupported kind')
        faces=[deck[i] for i in sites]
        guard=faces.index(last) if key['guard'] and last in faces else -1
        if guard>=0:faces[guard]=deck[key['spare']];guards+=1
        if len(set(faces))!=len(faces):raise ValueError('bank collision')
        symbol=faces.index(value) if decode else value
        if symbol==guard:selected+=1
        output=symbol if decode else faces[symbol];cipher=value if decode else output
        action=(queue[0] if queue else symbol)
        permutation=key['S'] if action is None else key['actions'][action]
        deck=[deck[i] for i in permutation]
        if queue:queue=queue[1:]+[symbol]
        last=cipher;result.append(output)
    return result,guards,selected

def verify(packet):
    guards=selected=0
    for plaintext,cipher in zip(packet['pt'],packet['S']):
        actual,g,s=run(packet['key'],plaintext);back,_,_=run(packet['key'],cipher,True)
        if actual!=cipher or back!=plaintext:raise ValueError('physical mismatch')
        guards+=g;selected+=s
    if (guards,selected)!=(packet['guards'],packet['selected_guards']):raise ValueError('guard mismatch')
    return sum(map(len,packet['S']))
