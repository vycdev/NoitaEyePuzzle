"""Sensitivity to referencing the current position of the schedule character."""
import json
import time
import trial as t
from audit import OLD,draw

MENU=[(verb,arm) for verb in (t.B,OLD) for arm in t.MENU if arm[-1]!='E']


def decode(seq,verb,arm):
    seed,key=t.params(arm,verb)
    cards=list(dict.fromkeys(seed+t.ABC))
    text=[]
    for i,j in enumerate(seq):
        rank=cards.index(key[i%len(key)])
        c=cards.pop(j)
        cards.insert((j+rank+1)%83,c)
        text.append(c)
    return ''.join(text)


def encode(text,verb,arm):
    a='KORTIT'+'RIIMUJA'
    b='EI'+'VÄLTTÄMÄTTÄ'+'TIEDÄ'+'MITÄ'+verb[-5:]
    assert b==verb
    seed,schedule=(a,b) if arm.startswith('AB') else (b,a)
    alpha=t.ABC
    initial=sorted(alpha,key=(seed+alpha).index)
    positions=[initial.index(c) for c in alpha]
    out=[]
    for i,c in enumerate(text):
        k=i%len(schedule)
        letter=schedule[k if arm[2]=='+' else -1-k]
        j=positions[alpha.index(c)]
        q=j+1+positions[alpha.index(letter)]
        if q>=83:
            q-=83
        out.append(j)
        positions=[q if x==j else x-1 if j<x<=q else x+1 if q<=x<j else x for x in positions]
    return out


def controls():
    for v,a in MENU:
        for text in list(t.verse())+[t.ABC]:
            seq=encode(text,v,a)
            assert decode(seq,v,a)==text
            i=len(seq)//2
            seq[i]=(seq[i]+1)%83
            changed=decode(seq,v,a)
            assert t.first(changed,text)==i and encode(changed,v,a)==seq
        seq=list(range(83))
        assert encode(decode(seq,v,a),v,a)==seq
        # The scheduled card itself can be selected.
        _,stream=t.params(a,v)
        text=stream*4
        assert decode(encode(text,v,a),v,a)==text


def grade(packet,replay=False):
    runs=[]
    readings={}
    for v,a in MENU:
        tag='moving/'+v[-5:]+'/'+a
        panels=[]
        for i,s in enumerate(packet):
            text=decode(s[2:],v,a)
            if replay:
                assert [s[0],66]+encode(text,v,a)==s
                j=len(s)//2
                y=s.copy()
                while True:
                    y[j]=(y[j]+1)%83
                    if y[j] not in (s[j-1],s[j+1]):
                        break
                x=decode(y[2:],v,a)
                assert t.first(text,x)==j-2 and encode(x,v,a)==y[2:]
            panels.append(text)
            for match in t.LETTER.finditer(text):
                runs.append((len(match[0]),tag,i,match.start()))
        readings[tag]=panels
    return max(runs,key=lambda r:r[0]),readings


def main():
    start=time.perf_counter()
    controls()
    packet=t.inputs()
    previous=json.loads((t.OUT/'audit.json').read_text())
    score,readings=grade(packet,True)
    prior=max([previous[v]['best'] for v in ('TULEE','TEKEE')],key=lambda s:s[0])
    target=max(prior[0],score[0])
    out=dict(best=score,target=target,readings=readings)
    for k,ss in readings.items():
        print(k,*ss,sep='\n')
    print(score,target)
    for kind,n in [('N',99),('chart',999)]:
        scores=[]
        for case in range(n):
            new,_=grade(draw(packet,case,kind))
            prior=max(previous[kind]['scores'][case],key=lambda x:x[0])
            scores.append(max([prior,new],key=lambda x:x[0]))
        idx=max(range(n),key=lambda j:scores[j][0])
        p=(1+sum(s[0]>=target for s in scores))/(n+1)
        best=scores[idx]
        print(kind,idx,best,p)
        if best[1].startswith('moving'):
            x=draw(packet,idx,kind)
            win,texts=grade(x,True)
            assert win==best
            panels=texts[best[1]]
            print(*panels,sep='\n')
        else:
            assert idx==previous[kind]['12']['best']
            panels=previous[kind]['12']['readings']
        out[kind]=dict(scores=scores,best=idx,p=p,panels=panels)
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (t.OUT/'moving.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
