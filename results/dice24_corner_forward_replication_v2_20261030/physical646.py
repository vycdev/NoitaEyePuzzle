"""Independent physical and protected-null checks for step 646 packets."""
from collections import Counter

def transform(packet, backward=False):
    key=packet['key']; outputs=[]
    for seq in packet['S' if backward else 'pt']:
        if packet['id']=='K0':
            deck=list(key['deck']); last=None
            spare=next(i for i in range(83) if i not in key['read'])
            readers=key['read']
        else:
            deck=[key['D'][voice['offset']+i] for voice,start in zip(key['voices'],key['initial']) for i in voice['mul'][start]]
            readers=key['read_global']; last=None
        result=[]
        for symbol in seq:
            visible=deck.copy()
            if packet['id']=='K0' and last is not None:
                position=visible.index(last)
                if position in readers: visible[position],visible[spare]=visible[spare],visible[position]
            bank=[visible[i] for i in readers]
            letter=bank.index(symbol) if backward else symbol
            cipher=symbol if backward else bank[letter]
            result.append(letter if backward else cipher)
            deck=[deck[i] for i in key['actions'][letter]]
            last=cipher
        outputs.append(result)
    return outputs

def verify_original(packet):
    assert transform(packet)==packet['S']
    assert transform(packet,True)==packet['pt']
    return sum(map(len,packet['pt']))

def verify_null(original, null):
    receipt=null['null_receipt']; perm=receipt['P']
    assert sorted(perm)==list(range(83)) and receipt['proposals']==2048
    assert len(receipt['attempts'])==9 and all(1<=n<=100000 for n in receipt['attempts'])
    for i,(source,out) in enumerate(zip(original['S'],null['S'])):
        assert len(source)==len(out) and Counter(source)==Counter(out)
        assert all(a!=b for a,b in zip(out,out[1:]))
        cuts=[]
        for j,other in enumerate(original['S']):
            if i==j: continue
            k=0
            while k<min(len(source),len(other)) and source[k]==other[k]: k+=1
            cuts.append(k)
        assert source[:max(cuts)+1]==out[:max(cuts)+1]
    for h in original['H']:
        for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(start,start+h['length']):
                assert null['S'][body][t]==perm[original['S'][body][t]]
