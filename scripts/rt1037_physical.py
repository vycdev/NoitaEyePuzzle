"""New physical-card encrypter, complete finite oracle and owner grader."""
import itertools

def destinations(n, a, word):
    readers = [3*x for x in range(a)]
    complement = sorted(set(range(n)) - set(readers))
    result = []
    for letter in range(a):
        setting = word[letter % 4]
        # Build old-site destinations directly from the rank cycle, then
        # undo the final shift: pull[new]=T[new+1].
        dest = [None]*n
        for group in (readers, complement):
            m = len(group)
            if not m: continue
            ordered = sorted(range(m), key=lambda r: (
                (r+letter+3*setting) % 5, (r+2*setting+letter//3) % m))
            for j, rank in enumerate(ordered):
                old = group[ordered[(j+1+letter % 3) % m]]
                dest[old] = (group[rank]-1) % n
        assert sorted(dest) == list(range(n))
        result.append(dest)
    return result

def encrypt(text, word, q, n=83, a=27):
    assert sorted(q) == list(range(n))
    moves = destinations(n, a, word)
    output = []
    for body in text:
        site = list(q)
        cipher = []
        for letter in body:
            glyph = site.index(3*letter)
            cipher.append(glyph)
            site = [moves[letter][s] for s in site]
        output.append(cipher)
    return output

def decode(cipher, word, q, n=83, a=27, moves=None):
    if sorted(q) != list(range(n)): return None
    moves = destinations(n, a, word) if moves is None else moves
    output = []
    for body in cipher:
        site = list(q)
        letters = []
        for glyph in body:
            s = site[glyph]
            if s % 3 or s//3 >= a: return None
            letter = s//3
            letters.append(letter)
            site = [moves[letter][s] for s in site]
        output.append(letters)
    return output

def brute(packet):
    n, a = packet.get('n',83), packet.get('a',27)
    answers = set()
    for w in itertools.product(*packet.get('domains', [list(range(a))]*4)):
        moves = destinations(n, a, w)
        for q in itertools.permutations(range(n)):
            if any(x >= 0 and q[i] != x for i,x in enumerate(packet.get('q',[-1]*n))): continue
            text = decode(packet['cipher'], w, q, n, a, moves)
            if text is not None and all(t[:len(k)] == k for t,k in zip(text,packet['crib'])):
                answers.add((w,q,tuple(map(tuple,text))))
    return answers

def python_roots(packet):
    """Literal origin trajectories, separately from C++ site decks."""
    n,a=packet.get('n',83),packet.get('a',27)
    survivors=[]
    for w in itertools.product(*packet.get('domains',[list(range(a))]*4)):
        move=destinations(n,a,w);names=list(packet.get('q',[-1]*n));used={x:i for i,x in enumerate(names) if x>=0}
        positions=[list(range(n)) for _ in packet['cipher']];times=[0]*len(positions)
        okay=True;change=True
        while change and okay:
            change=False
            for b,ct in enumerate(packet['cipher']):
                while times[b]<len(ct):
                    t=times[b];g=ct[t];sites=positions[b]
                    if t<len(packet['crib'][b]):
                        letter=packet['crib'][b][t];origin=sites.index(3*letter)
                        if (names[g]>=0 and names[g]!=origin) or (origin in used and used[origin]!=g):okay=False;break
                        names[g]=origin;used[origin]=g
                    elif names[g]>=0:
                        s=sites[names[g]]
                        if s%3 or s//3>=a:okay=False;break
                        letter=s//3
                    else:break
                    positions[b]=[move[letter][s] for s in sites];times[b]+=1;change=True
        if not okay:continue
        allowed={}
        for b,ct in enumerate(packet['cipher']):
            t=times[b]
            if t==len(ct):continue
            g=ct[t];sites=positions[b]
            choices={origin for origin,s in enumerate(sites) if origin not in used and s%3==0 and s//3<a}
            allowed[g]=choices if g not in allowed else allowed[g]&choices
        if any(not x for x in allowed.values()):continue
        ident=0
        for x in w:ident=ident*a+x
        survivors.append((ident,sum(x>=0 for x in names)))
    return sorted(survivors,key=lambda x:(-x[1],x[0]))

def grade(witness, packet, answer=None):
    n,a=packet.get('n',83),packet.get('a',27)
    result=dict(owner_pass=False,correct=0,total=sum(map(len,packet['cipher'])),reencrypts=False)
    if witness is None:return result
    w,q=witness.get('keyword'),witness.get('q')
    if not isinstance(w,list) or len(w)!=4 or any(type(x)is not int or x<0 or x>=a for x in w):return result
    if not isinstance(q,list) or sorted(q)!=list(range(n)):return result
    text=decode(packet['cipher'],w,q,n,a)
    if text is None:return result
    result['reencrypts']=encrypt(text,w,q,n,a)==packet['cipher']
    result['crib_agrees']=all(t[:len(k)]==k for t,k in zip(text,packet['crib']))
    result['text']=text
    if answer is None:return result
    truth=answer.get('text',answer.get('plaintext'))
    if truth and isinstance(truth[0],str):
        alphabet='abcdefghijklmnopqrstuvwxyz '
        truth=[[alphabet.index(c) for c in body] for body in truth]
    result['correct']=sum(x==y for t,u in zip(text,truth) for x,y in zip(t,u))
    result['exact']=text==truth
    result['certificate']='TRIVIAL_EXACT_CL' if result['exact'] else 'UNCERTIFIED_CL_RESIDUAL'
    result['owner_pass']=bool(result['reencrypts'] and result['crib_agrees'] and result['exact'])
    if 'w' in answer and 'q' in answer:
        from rt1037_certificate import certificate,passes
        cert=certificate(dict(w=w,q=q,text=text),dict(w=answer['w'],q=answer['q'],text=truth),packet['cipher'],a)
        result['certificate_detail']=cert
        result['certificate']=cert['status']
        result['owner_pass']=bool(result['crib_agrees'] and passes(cert))
    return result
