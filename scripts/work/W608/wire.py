"""Enumerate legal first-block single wire mutations in the development sweep."""
from collections import Counter,defaultdict
from draws import *
import time

def inspect(c):
    size=26 if c['language']=='EN' else 29
    answer=[]
    for w in range(5,13):
        groups=defaultdict(Counter)
        largest={}
        excluded=Counter()
        for a in range(1,9):
            key=[w,a,c['key'][2]]
            wire=emit(c['plain'],key)
            if not samples.full(wire):
                excluded['unsupported']+=1
                continue
            counts=Counter(sum(wire,[]))
            for panel,(b,row) in enumerate(zip(wire,c['plain'])):
                orig=row[1:]
                z=running.mix(orig,(w,a))
                # After the first affected block(s) only the shift difference
                # modulo w matters. Cache error totals from that point onward.
                cache={}
                def rest(offset,delta):
                    d=delta%w
                    if (offset,d) not in cache:
                        loss=0
                        for i in range(offset,len(orig),w):
                            part=orig[i:i+w]
                            cut=-delta%len(part)
                            alt=part[cut:]+part[:cut]
                            loss+=sum(x!=y for x,y in zip(part,alt))
                            delta=sum(j*(x-y) for j,(x,y) in enumerate(zip(alt,part),1))
                            if not delta:break
                        cache[offset,d]=loss
                    return cache[offset,d]
                for t in range(1,w+1):
                    for y in range(83):
                        if y==b[t]:continue
                        if y in (b[t-1],b[t+1]):
                            excluded['double']+=1
                            continue
                        if counts[b[t]]<2:
                            excluded['support']+=1
                            continue
                        first=(y-(y>b[t-1])-17*t)%82
                        second=(b[t+1]-(b[t+1]>y)-17*(t+1))%82
                        dx=first-z[t-1]
                        dy=second-z[t]
                        assert dx!=0 and dy%82 in (0,1,81)
                        name=('boundary' if t==w else 'interior')+str(1+bool(dy))
                        d=((t-1+a)%w+1)*dx
                        wrong=1
                        if dy and t==w:
                            r=orig[w:2*w]
                            cut=-d%w
                            v=r[cut:]+r[:cut]
                            at=(a+sum(j*x for j,x in enumerate(orig[:w],1))+d)%w
                            assert v[at]==z[t]
                            v[at]=second
                            wrong+=sum(x!=y for x,y in zip(r,v))
                            d=sum(j*(x-y) for j,(x,y) in enumerate(zip(v,r),1))
                            wrong+=rest(2*w,d)
                        else:
                            d+=((t+a)%w+1)*dy
                            wrong+=bool(dy)
                            wrong+=rest(w,d)
                        bad=max(first,second)>=size
                        g=groups[name]
                        g['legal']+=1
                        g['nonletter']+=bad
                        g['within20']+=wrong<=20
                        g['alphabetic_within20']+=not bad and wrong<=20
                        g['total']+=wrong
                        if wrong>g['max']:
                            g['max']=wrong
                            largest[name]=[a,panel,t,y,wrong]
                        if y==(b[t]+1)%83:
                            trial=[s[:] for s in wire]
                            trial[panel][t]=y
                            test=running.restore(running.ranks([trial[panel]])[0],(w,a))
                            assert sum(x!=v for x,v in zip(test,orig))==wrong
                            g['checks']+=1
        assert sum(g['legal'] for g in groups.values())+excluded['double']+excluded['support']==(8-excluded['unsupported'])*9*w*82
        for name,(a,panel,t,y,wrong) in largest.items():
            k=[w,a,c['key'][2]]
            trial=emit(c['plain'],k)
            trial[panel][t]=y
            packet_shape(trial)
            text=audit.invert(trial,k)
            assert emit(text,k)==trial==audit.forward(text,k)
            assert hamming(text,c['plain'])==wrong
        answer.append(dict(w=w,excluded=excluded,groups=groups,largest=largest))
    return answer

if __name__=='__main__':
    start=time.process_time()
    results=[inspect(c) for c in generate(samples.load_books(),'development',False)]
    write(OUT/'wire.json',dict(records=results,cpu=time.process_time()-start))
