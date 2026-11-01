import importlib,json,sys,time
from runtime import ROOT,entry,clock,dump,write,parse,sha,visits,charge
import catalog,check_c
STREAMS=('group','atlas','physical','inverse','observer','decision','report','parsed','C','witness')
def production(data,receipt):
    receipt.append('PRODUCTION_WHOLE_PARSE');obj=parse(data)
    assert obj['schema']=='864' and obj['kind'] in ('full','empty','cap0')
    assert isinstance(obj['complete'],bool)
    if obj['kind']=='full':assert obj['complete'] is True
    return obj
def witness(data,receipt):
    receipt.append('WITNESS_WHOLE_PARSE');obj=parse(data)
    if obj['kind']=='full':
        i,j=obj['selection'];index=i*168+j
        p=obj['atlas']['point/id'][index];v=obj['atlas']['plane/id'][index]
        assert obj['observer']['selected_counts']==[p[7],v[7]]
        assert obj['decision']['separates']==(p[9]!=v[9])
        return {'selection':[i,j],'point':p,'plane':v,'minimum_words':obj['decision']['minimum_words']}
    assert obj['atlas']=={} and obj['physical']==[] and obj['selection'] is None
    return {'boundary':obj['kind'],'complete':obj['complete']}
def consumer(data,mode,receipt):
    parsed=production(data,receipt)
    c=check_c.consume(data,mode,receipt)
    w=witness(data,receipt)
    return parsed,c,w

def run(route_name,mode,target):
    clock(target);out=ROOT/'generated'/target;assert not out.exists(),'absent storage required';out.mkdir()
    receipts=[];done=False
    try:
        charge('prepare',target);route=importlib.import_module('route_'+route_name)
        charge('atlas',target);charge('physical',target);obj=catalog.build(route,mode)
        charge('report',target);data=dump(obj)
        assert len(data)<=10000000 and visits(obj)<=1600000,'frozen report guards'
        write(out/'group.json',{'ranks':obj['ranks'],'group':obj['group'],'single':obj['single']})
        write(out/'atlas.json',obj['atlas']);write(out/'physical.json',obj['physical'])
        write(out/'inverse.json',[[p['tag'],p['rep'],p['A'],p['name'],p['data']['decoded'],p['data']['inverse_final'],p['data']['replay']] for p in obj['physical']])
        write(out/'observer.json',obj['observer']);write(out/'decision.json',obj['decision'])
        (out/'report.json').write_bytes(data)
        charge('parser',target);parsed=production((out/'report.json').read_bytes(),receipts)
        write(out/'parsed.json',parsed)
        charge('C',target);c=check_c.consume((out/'report.json').read_bytes(),mode,receipts);write(out/'C.json',c)
        charge('witness',target);w=witness((out/'report.json').read_bytes(),receipts);write(out/'witness.json',w)
        charge('seal',target);seal={}
        for stream in STREAMS:
            raw=(out/(stream+'.json')).read_bytes();seal[stream]={'bytes':len(raw),'sha256':sha(raw)}
        write(out/'SEAL.json',seal);done=True
        write(ROOT/(target.upper()+'_RECEIPT.json'),{'utc':__import__('runtime').now(),'route':route_name,'mode':mode,'complete':True,
            'receipts':receipts,'summary':obj['observer'],'witness':w,'stream_bytes':sum(s['bytes'] for s in seal.values()),'C':c})
    finally:
        write(out/'CALLS.json',{'complete':done,'receipts':receipts,'failed_stage_charged_in_full':not done})
        clock(target,True)

def main(args):
    entry()
    if args==['probe']:time.sleep(20);return
    assert len(args)==3
    run(*args)
if __name__=='__main__':main(sys.argv[1:])
