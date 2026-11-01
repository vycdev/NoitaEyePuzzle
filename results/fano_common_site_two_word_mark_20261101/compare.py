from runtime import ROOT,clock,parse,sha,write
from worker import STREAMS

def main(a,b):
    clock('compare_'+a+'_'+b);left=ROOT/'generated'/a;right=ROOT/'generated'/b
    sa=parse((left/'SEAL.json').read_bytes());sb=parse((right/'SEAL.json').read_bytes());rows=[]
    for key in STREAMS:
        x=(left/(key+'.json')).read_bytes();y=(right/(key+'.json')).read_bytes()
        assert sha(x)==sa[key]['sha256'] and sha(y)==sb[key]['sha256']
        assert x==y and parse(x)==parse(y)
        rows.append({'stream':key,'bytes':len(x),'whole_bytes':True,'whole_semantics':True})
    write(ROOT/('COMPARE_'+a+'_'+b+'.json'),{'status':'PASS','streams':rows,'bytes_per_side':sum(r['bytes'] for r in rows)})
    clock('compare_'+a+'_'+b,True)
if __name__=='__main__':
    import sys
    main(*sys.argv[1:])
