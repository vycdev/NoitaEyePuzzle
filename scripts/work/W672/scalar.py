"""Third check for H. Each cursor is an integer and each origin-set is explicit."""
import json
from time import perf_counter

from literal import RESULT, S, M, A, I, data, save
from intervals import Masks

N = 82+4096+5*140


def inputs(law, spec, raw):
    n,chart,how,sign,panel,start = spec
    b = 83 if law in ("retry","plain") else 82
    # Compute independently of PM, Masks.stream and reserved.initial.
    values = [S*pow(A,i,M)%M for i in range(1,N+1)]
    deck = list(I)
    for t in range(n):
        i = 82-t
        j = round((values[t]/M)*i)
        deck[i],deck[j] = deck[j],deck[i]
    table = I if chart == "raw" else deck if chart=="D" else [deck.index(x) for x in I]
    seq = [table[v] for v in raw[panel][start-1:]]
    if how=="round":
        u = [round((b-1)*(v/M)) for v in values]
    elif how=="floor":
        u = [int(b*(v/M)) for v in values]
    else:
        u = [v%b for v in values]
    return b,seq,u


def scalar_edges(prev,c,law,sign,u,k,limit):
    # Check each cursor separately, including the forced retry rank.
    b = 83 if law in ("retry","plain") else 82
    if law=="plain":
        return [(k+1,(c-sign*u[k])%b)]
    if law=="retry":
        answer = [(k+1,(c-sign*u[k])%b)]
        miss = (prev-sign*u[k])%b
        while k<limit:
            y = (miss+sign*u[k])%b
            k += 1
            if y!=prev:
                if y==c:
                    answer.append((k,miss))
                break
        return answer
    if law=="skip":
        x = c - (prev<c)
    elif law=="ahead":
        x = (c-prev-1)%83
    else:
        x = (prev-c-1)%83
    return [(k+1,(x-sign*u[k])%b)]


def possible(b, seq, u, law, sign, first, last, origins):
    states = {k:origins[None] for k in range(first,last)}
    for prev,c in zip(seq,seq[1:]):
        next_states = {}
        for k,admissible in states.items():
            if k>=N-1:
                continue
            for end,x in scalar_edges(prev,c,law,sign,u,k,N-1):
                choices = admissible & origins[x]
                if choices:
                    if end in next_states:
                        next_states[end].update(choices)
                    else:
                        next_states[end] = choices
        if not next_states:
            return False
        states = next_states
    return True


def verify(raw,law,spec,reverse,expect=None):
    n,chart,how,sign,panel,start = spec
    b,seq,u = inputs(law,spec,raw)
    if expect is None:
        m = Masks(u,b,sign,reverse,5)
        expect,remaining = m.walk(seq,m.universe if reverse else m.range(n,4096),law)
        assert not remaining
    span = (0,N) if reverse else (n,n+4096)
    origins = {x:{(x-j)%b for j in range(37)} for x in range(b)}
    origins[None] = set(range(b))
    for k in (expect,expect+1):
        segment = seq[-1-k:] if reverse else seq[:1+k]
        result = possible(b,segment,u,law,sign,*span,origins)
        assert result == (k==expect),(law,spec,reverse,k)
    return dict(law=law,spec=spec,backward=reverse,depth=expect)


def main():
    before = perf_counter()
    rows = []
    raw = data()
    for reverse,name in [(False,"intervals"),(True,"suffix")]:
        result = json.loads((RESULT/(name+".json")).read_text())
        for law,case in result["deepest"].items():
            rows.append(verify(raw,law,case[1:],reverse,case[0]))
            for how in ("floor","mod"):
                for sign in (-1,1):
                    rows.append(verify(raw,law,[82,"D",how,sign,0,16],reverse))
            print(name,law,len(rows),flush=True)
    save("scalar.json",dict(rows=rows,seconds=round(perf_counter()-before,5)))


if __name__=="__main__":
    main()
