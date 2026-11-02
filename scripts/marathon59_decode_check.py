"""Independent state/physical replay: no forward encoder or native imports."""
from marathon59_decode_common import *
import itertools

def legal_key(model,k):
    if model=='C1':
        return len(k)==5 and 0<k[0]<27 and math.gcd(k[0],27)==1 and all(0<=v<27 for v in k[1:3]) and 1<=k[3]<83 and 0<=k[4]<83
    return len(k)==3 and 0<=k[0]<19683 and 1<=k[1]<83 and 0<=k[2]<83

def matrix_action(state,a):
    board=[list(state[i:i+3]) for i in [0,3,6]]
    digits=[a%3,(a//3)%3,a//9]
    for i in range(3):
        board[i][i]=(board[i][i]+digits[i])%3
    mat=((1,1,0),(0,1,1),(1,1,1))
    result=[[sum(mat[row][k]*board[col][k] for k in range(3))%3
             for row in range(3)] for col in range(3)]
    return tuple(result[col][row] for row in range(3) for col in range(3))

def states(model,k):
    if model=='C1':
        return k[2]
    value=k[0];x=[]
    for _ in range(9):
        value,digit=divmod(value,3);x.append(digit)
    return tuple(x)

def emission(model,k,state,prev,a):
    if model=='C1':
        carry,digit=divmod(k[0]*a+k[1]+state,27)
        y=(prev+digit+1)%83
        return y,carry
    a0,a1,a2=a%3,a//3%3,a//9
    b=((a0+state[0])%3)+3*((a1+state[1])%3)+9*((a2+state[2])%3)
    tag=sum(c*x for c,x in zip((1,2,1),state[3:6]))%3
    offset=sum(c*x for c,x in zip((1,3,9),state[6:9]))
    rank=(3*b+tag+offset)%82
    available=[v for v in range(83) if v!=prev]
    return available[rank],matrix_action(state,a)

def physical_encode(model,k,pt):
    assert legal_key(model,k)
    output=[]
    m,h=k[-2:]
    for body in pt:
        state=states(model,k);prev=82;out=[]
        for a in body:
            prev,state=emission(model,k,state,prev,a)
            out.append((m*prev+h)%83)
        output.append(out)
    return output

def inverse(model,k,ct):
    """Literal27-source next-output table, not the production inverse formula."""
    assert legal_key(model,k)
    pt=[];m,h=k[-2:]
    for body in ct:
        state=states(model,k);prev=82;out=[]
        for target in body:
            possible=[]
            for a in range(27):
                y,s=emission(model,k,state,prev,a)
                if (m*y+h)%83==target:
                    possible.append((a,y,s))
            if len(possible)!=1:
                return None
            a,prev,state=possible[0];out.append(a)
        pt.append(out)
    return pt

def consume_report(input_packet,output_report,framing=True,decode=True):
    """Identical actual serialized report route for lawful/fault controls/pilots."""
    p=json.loads(canon(input_packet));r=json.loads(canon(output_report))
    errors=[]
    ct=p['ciphertext'];model=p['model']
    if framing:
        try:validate_framing(ct)
        except AssertionError:errors.append('ciphertext_framing')
    for index,c in enumerate(r['candidates']):
        k=c['key'];pt=c['plaintext']
        if not legal_key(model,k):errors.append(f'key:{index}');continue
        if [len(b) for b in pt]!=[len(b) for b in ct] or any(not 0<=a<27 for b in pt for a in b):
            errors.append(f'plaintext_domain:{index}');continue
        if physical_encode(model,k,pt)!=ct:errors.append(f'physical_reencryption:{index}')
        if decode and inverse(model,k,ct)!=pt:errors.append(f'independent_inverse:{index}')
        if pt[0][:len(p['crib'])]!=p['crib']:errors.append(f'crib:{index}')
        if framing:
            try:validate_framing(pt)
            except AssertionError:errors.append(f'plaintext_framing:{index}')
    if r.get('selected') is not None and not 0<=r['selected']<len(r['candidates']):errors.append('selected_index')
    return dict(pass_consumer=not errors,errors=errors,candidates=len(r['candidates']),
        complete_physical_reencryption=not errors)
