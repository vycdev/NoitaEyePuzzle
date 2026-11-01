"""A: chronological offset/register/DFA propagation, own physical replay/inverse."""
def physical(q,word,s,law='DIFF',p=None):
    A,N=q['A'],q['N']; p=q['p0'] if p is None else p
    states=[[s,p]]; wire=[]; digits=[]
    for a in word:
        b=(a+s)%A if law=='PLUS' else (a-s)%A
        p=(p+1+b)%N; wire.append(q['rho'][p]); digits.append(b)
        s=b if law=='STATE_B' else a; states.append([s,p])
    return dict(states=states,wire=wire,digits=digits)
def inverse(q,actual,s):
    inv={v:i for i,v in enumerate(q['rho'])}; p=actual['states'][0][1]; out=[]; valid=True
    for y in actual['wire']:
        if y not in inv: valid=False; break
        pp=inv[y]; b=(pp-p-1)%q['N']
        if b>=q['A']: valid=False; break
        s=(s+b)%q['A']; out.append(s); p=pp
    return dict(valid=valid,source=out,final=[s,p])
def solve(q,law='DIFF',fault=None,cap=None):
    A,N=q['A'],q['N']; inverse_name={v:i for i,v in enumerate(q['rho'])}
    p=q['p0']; digits=[]
    for y in q['wire']:
        if y not in inverse_name: return []
        pp=inverse_name[y]; b=(pp-p-1)%N; p=pp
        if b>=A and fault!='invalid_mod': return []
        digits.append(b%A)
    entries=q['I'] if fault!='ignore_I' else [[s,0] for s in range(A)]
    result=[]
    for initial_s,initial_q in entries:
        if cap==0: break
        s=0 if fault=='reset_s0' else initial_s
        st=0 if fault=='grammar_reset' else initial_q
        word=[]; grammar=[st]
        for b in digits:
            s=(s+b)%A; word.append(s); st=q['dfa'][st][s]; grammar.append(st)
        accept=st in q['F']
        if fault in ('ignore_grammar','ignore_F'): accept=True
        replay=physical(q,word,0 if fault=='reset_s0' else initial_s,law,p=(q['p0']+1)%N if fault=='wrong_predecessor' else None)
        result.append(dict(entry=[initial_s,initial_q],source=word,grammar=grammar,accept=accept,physical=replay,inverse=inverse(q,replay,replay['states'][0][0])))
    return result
