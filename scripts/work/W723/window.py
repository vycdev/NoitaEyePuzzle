"""Independent boundary counts, neighbouring sizes and window calibration."""
import json
import subprocess
import time
from collections import Counter
from boundary import GEN,OUT,P,G,S,H,save,terminals
from verify import inputs,regenerate,trial,ph,check_pairs


def main():
    before=time.perf_counter()
    ts=[S]+terminals()[0]
    raw=''.join(f'{t} {t*pow(G,-H,P)%P}\n' for t in ts)
    run=subprocess.check_output([GEN/'window'],input=raw,text=True)
    mid=time.perf_counter()
    b=json.loads((OUT/'boundary.json').read_text())['records']
    counts={(v['terminal'],v['cost']):v for v in b}
    cells={}
    window={}
    spot=[]
    checked=0
    for line in run.splitlines():
        op,*fields=line.split()
        v=list(map(int,fields))
        if op=='counts':
            t,c,*totals=v
            assert totals==[counts[t,c][k] for k in ('accepts','zeros','aborts','last_swap_aborts')]
        elif op=='cell':
            t,c,a,n,nearest,*ds=v
            if a in (74,82):
                assert n==counts[t,c]['reached'+str(a)] and ds==counts[t,c]['hits'+str(a)]
                checked+=1
            if t==S:
                cells[c,a]=dict(n=n,closest=nearest,ds=ds)
        elif op=='spot':
            spot.append(v)
        elif op=='window':
            c,a,*pairs=v
            window[f'{c}/{a}']=dict(zip(pairs[::2],pairs[1::2]))
        else:
            raise ValueError(op)
    assert checked==400 and len(cells)==164 and len(spot)==68
    assert all(window[f'{c}/{a}'].get(e,0)==n for c,a,e,n in spot)
    total=Counter()
    for vals in window.values():
        total.update(vals)
    window['combined']=dict(total)
    descriptive={}
    for k,v in window.items():
        vals=list(v.values())
        n=sum(vals)
        descriptive[k]=dict(positive=len(vals),total=n,peak=max(vals),peak_offset=max(v,key=v.get),
                            median_positive=sorted(vals)[len(vals)//2],mean=n/H,
                            start_weighted=sum(x*x for x in vals)/n)
    print(descriptive,flush=True)
    save('calibration',dict(origin=ts[1],seconds=mid-before,checked=checked,
                            spot=spot,summary=descriptive,nonzero=window))
    decks,data,_=inputs()
    witnesses={}
    complete={}
    totals=Counter()
    for (c,a),item in cells.items():
        for d in item['ds']:
            rows,rec=regenerate(S,c,a,d)
            assert ph.deal(rec['end'],True)==decks
            key=f'{c}/{a}/{d}'
            if rec['first'][0]=='zero':
                assert d-c in item['ds'] and rec['ordered']==witnesses[f'{c}/{a}/{d-c}']['ordered']
                totals['leading']+=1
            rec['final_reader']=rows[-1][0]
            tests={}
            for dk in decks:
                for f in (1,3):
                    name=dk+'-'+str(f)
                    codes,errors=trial(rows,decks[dk],data,f)
                    lengths=[len(x)//2 for x in codes]
                    tests[name]=dict(depths=lengths,first=next(iter(errors.items()),None))
                    totals['packets']+=1
                    totals['full_panels']+=9-len(errors)
                    totals['full_packets']+=not errors
                    totals['max_depth']=max(totals['max_depth'],max(lengths))
                    if not errors:
                        complete[key+'/'+name]=[codes,a,None]
            rec['tests']=tests
            witnesses[key]=rec
    stats=check_pairs(complete)
    for c in (82,83):
        v=[v for v in witnesses.values() if v['cost']==c]
        print(c,len(v),len(set(x['ordered'] for x in v)),len(set(x['unordered'] for x in v)),
              max(x['size'] for x in v),set(x['final_reader'] for x in v),
              sum(x['size']>=27 for x in v))
    print(totals,time.perf_counter()-mid)
    save('sizes',dict(cells={f'{c}/{a}':v for (c,a),v in cells.items()},
                      totals=totals,stats=stats,banks=witnesses,seconds=time.perf_counter()-mid))


if __name__=='__main__':
    main()
