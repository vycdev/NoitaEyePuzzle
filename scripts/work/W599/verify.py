"""Absolute paired-path proof and wire-only reverse check."""
import json,time
from trial import OUT,setup,run,check,inputs,A,MENU,books,LENGTHS,render,BULK


def extend(left,right,k):
    # At entry the next two masks agree. Determine whether each
    # legal pair of common outputs can extend this to a third.
    sign = 1 if k[1]=='+' else -1
    def visit(l,r,prev):
        a,b,c,d = l
        i,j,h,m = r
        assert (a+b*c-i-j*h)%83==0 and (b+c*d-j-h*m)%83==0
        best = 2
        for x in range(30):
            y = (x+sign*(a+b*c))%83
            if prev==y:
                continue
            t = x if k[2]=='x' else y
            e = (a+t+d*d)%83
            f = (i+t+m*m)%83
            if (c+d*e-h-m*f)%83==0:
                best = max(best,1+visit((b,c,d,e),(j,h,m,f),y))
        return best
    return visit(left,right,None)


def bound(k):
    best = 3
    for d in range(83):
        for other in range(d):
            if 29<d-other<54:
                continue
            # A and B have shifted out after two ticks. Select e,f freely
            # unless y feedback with a minus sign cancels them.
            for e in range(83):
                if k[1:]=='-y' and (e-d*d)%83>=30:
                    continue
                ee = (e+other*other-d*d)%83
                if (d*e-other*ee)%83:
                    continue
                for f in range(83):
                    if k[1:]=='-y' and (f-e*e)%83>=30:
                        continue
                    ff = (f+ee*ee-e*e)%83
                    if (d+e*f-other-ee*ff)%83:
                        continue
                    best = max(best,2+extend((0,d,e,f),(0,other,ee,ff),k))
    return best


def reverse(y,end,k):
    seed,s = setup(k)
    b,c,d,e = end
    x,zeros = [],[]
    for i in reversed(range(len(y))):
        if k[2]=='y':
            a = (e-y[i]-d*d)%83
        elif s<0:
            a = (e-y[i]-d*d-b*c)*42%83
        else:
            assert e==(y[i]-b*c+d*d)%83
            if i<4:
                a = seed[i]
            elif b:
                a = (y[i-1]+c*c-d)*pow(b,-1,83)%83
            else:
                zeros.append(i)
                # Recompute z_i only, without retaining any decoded text.
                a,p,q,h = seed
                for v in y[:i-3]:
                    a,p,q,h = p,q,h,(v-p*q+h*h)%83
                a = h
        x.append((y[i]-s*(a+b*c))%83)
        b,c,d,e = a,b,c,d
    assert (b,c,d,e)==seed
    check(tuple(x[::-1]),y,end,k)
    return tuple(x[::-1]),zeros


def main():
    start = time.perf_counter()
    report = {}
    restricted = json.loads((OUT/'restrict.json').read_text())
    for k in MENU[:4]:
        upper = bound(k)
        report[k[1:]] = upper
        for key in [k,'R'+k[1:]]:
            row = restricted[key]
            assert upper==row['relaxation']['bound']
            x = row['witness']['x']
            y = row['witness']['y']
            i = row['witness']['edit']
            for delta in [0,row['relaxation']['t']]:
                u,v = x[:],y[:]
                u[i],v[i] = (u[i]+delta)%83,(v[i]+delta)%83
                assert len(v)-1-i==upper and max(u)<30 and all(a!=b for a,b in zip([66]+v,v))
                check(tuple(u),tuple(v),run(v,key)[1],key)
    trial = json.loads((OUT/'trial.json').read_text())
    actual = json.loads((BULK/'read.json').read_text())['actual']
    packet = inputs()
    for lang in ['Eye','EN','FI']:
        zeros = {}
        if lang!='Eye':
            texts = [tuple(map(A.index,s[:n-1])) for s,n in zip(books(lang),LENGTHS)]
        for k in MENU:
            zeros[k] = []
            for p,b in enumerate(packet):
                if lang=='Eye':
                    y,end = b[1:],tuple(trial['ends'][k][p])
                else:
                    y,end = run(texts[p],k,False)
                x,misses = reverse(y,end,k)
                assert render(x)==actual[k][p] if lang=='Eye' else x==texts[p]
                zeros[k].append(misses)
        report[lang] = {k:v for k,v in zeros.items() if any(v)}
    report['seconds'] = time.perf_counter()-start
    print(report)
    (OUT/'verify.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
