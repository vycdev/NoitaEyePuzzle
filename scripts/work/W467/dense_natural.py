"""Audit whether the word-final margins themselves allow natural homophones."""
from natural import *
from verify import check_fit,load
from natural_check import check_hall,admissible_positions
from itertools import product

def final_charts(rows,rec):
    caps=[Counter(c for c,edge in row if edge) for row in rows]
    demands=[Counter(x for i,x,j in p['sites']['plant']) for p in rec['plans']]
    choices=sorted(set().union(*caps))
    possible=[[c for c in choices if all(k[c]>=d[x] for k,d in zip(caps,demands))] for x in m.B]
    counts=0
    for triple in product(*possible):
        if all(all(sum(d[x] for x,y in zip(m.B,triple) if y==c)<=k[c] for c in set(triple))
               for k,d in zip(caps,demands)):counts+=1
    # Independent route, fill one label at a time and remove its demands.
    def place(level,remaining):
        if level==3:return 1
        total=0
        for c in choices:
            tail=[r.copy() for r in remaining]
            for i,d in enumerate(demands):
                tail[i][c]-=d[m.B[level]]
                if tail[i][c]<0:break
            else:total+=place(level+1,tail)
        return total
    assert counts==place(0,caps)
    return counts

def generate_controls():
    start=time.monotonic()
    key=load(G/'dense_key.json')
    old=dict(zip(map(tuple,key['index']),load(G/'dense.json')))
    stats={}
    witnesses={}
    tickets=[]
    for book in ['EN','FI','GR']:
        w,_=m.load_words(book) if book!='GR' else (sources(book)[0],None)
        for tag,rec in key['records'].items():
            if tag[:2]!=book:continue
            summary=stats.setdefault(book+'.'+tag.split('.')[1],Counter())
            envs=[w[r][lo:hi] for r,lo,hi in rec['roots']]
            rows=split(envs)
            finals=final_charts(rows,rec)
            tapes,info=alias(rows,chart(rows),rec,('density',tag))
            witnesses[tag]=dict(info,finals=finals)
            summary['possible_final']+=finals>0
            summary['constructed']+=tapes is not None
            if tapes is None:
                if 'hall' in info:
                    check_hall(info,[admissible_positions(e,n) for e,n in zip(envs,m.LENGTHS)],
                               rec['names'],old[tag,'reset','clean','plant'])
                    summary['hall']+=1
                else:summary['other_failure']+=1
                continue
            assert finals>0
            decoder={z:c for c,v in info['banks'].items() for z in v}
            decoder.update({label:info['assignment'][x] for x,label in rec['names'].items()})
            for mode,t in tapes.items():
                for body,env,n,plant in zip(t,envs,m.LENGTHS,old[tag,mode,'clean','plant']):
                    assert ''.join(decoder[z] for z in body[1:])==''.join(env)[:n-1]
                    assert all(body.count(z)==plant.count(z) for z in rec['names'].values())
                tickets.append(((tag,mode),t))
    rng('density','natural_tickets').shuffle(tickets)
    dump(G/'dense_natural.json',[t for label,t in tickets])
    dump(G/'dense_natural_key.json',[label for label,t in tickets])
    dump(R/'dense_charts.json',dict(stats=stats,certificates=witnesses,seconds=time.monotonic()-start))
    print(stats,len(tickets),flush=True)

def score_controls():
    start=time.monotonic()
    flat=load(G/'dense_natural.json')
    previous=None
    for binary in ['check','fit']:
        rows=[]
        with subprocess.Popen([G/binary],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            for t in flat:
                x=send(proc,[t[i][24:] for i in TRAIN])
                assert len(x)==21
                if x[0]>100000000:rows.append([x[0],None]);continue
                fit=hold([t[i][24:] for i in TEST],x[1:11])
                check_fit(t,json.loads(json.dumps(fit)))
                rows.append([x[0],fit])
            proc.stdin.close()
            assert proc.wait()==0
        if previous is not None:assert previous==rows
        previous=rows
    dump(G/'dense_natural_fits.json',rows)
    dump(R/'dense_natural_seal.json',dict(input=m.digest(G/'dense_natural.json'),out=m.digest(G/'dense_natural_fits.json'),
                                        seconds=time.monotonic()-start))
    summary={}
    for (tag,mode),(_,fit) in zip(load(G/'dense_natural_key.json'),rows):
        group=summary.setdefault('.'.join([tag[:2],tag.split('.')[1],mode]),Counter())
        group['tickets']+=1
        if fit:group['calls']+=fit['call']
        else:group['caps']+=1
    dump(R/'dense_natural.json',summary)
    print(summary)
if __name__=='__main__':
    generate_controls()
    score_controls()
